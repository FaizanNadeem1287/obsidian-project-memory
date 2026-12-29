#!/usr/bin/env python3
"""Workflow scenarios A-I using a mock MCPVault."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS_DIR))

from mock_mcpvault import MCPVaultReadOnly, MockMCPVault  # noqa: E402
from workflow_harness import (  # noqa: E402
    INIT_QUESTION,
    Conversation,
    ProjectMemoryWorkflow,
    RepoFacts,
    SkillStop,
    normalize_slug,
)

REPO = RepoFacts(
    name="my-saas-platform",
    overview="A verified billing API.",
    purpose="Collect subscription payments.",
    problem="Manual invoicing.",
    users="Small finance teams.",
    stack="Python, PostgreSQL",
    structure="api/, tests/",
    architecture="HTTP API with a worker queue.",
    backend="Python API",
    frontend="Unknown",
    database="PostgreSQL",
    integrations="Unknown",
    commands="pytest",
    testing="pytest",
    deployment="Unknown",
    status="In development",
    constraints="Unknown",
    features=["Billing"],
)


class SkillScenarioTests(unittest.TestCase):
    def test_slug_normalization(self) -> None:
        self.assertEqual(normalize_slug("NextAssist-AI"), "NextAssist-AI")
        self.assertEqual(normalize_slug("my-saas-platform"), "My-SaaS-Platform")

    def test_scenario_a_mcpvault_missing(self) -> None:
        workflow = ProjectMemoryWorkflow(None)
        with self.assertRaises(SkillStop) as raised:
            workflow.discover()
        self.assertEqual(str(raised.exception), "mcpvault-missing")
        self.assertTrue(any("MCPVault is required" in message for message in workflow.conversation.messages))
        self.assertTrue(
            any("bitbonsai/mcpvault#installation" in message for message in workflow.conversation.messages)
        )

    def test_scenario_a_does_not_use_filesystem(self) -> None:
        vault = MockMCPVault(available_tools=set())
        workflow = ProjectMemoryWorkflow(vault)
        with self.assertRaises(SkillStop):
            workflow.discover()
        self.assertEqual(vault.filesystem_attempts, 0)
        self.assertEqual(vault.calls, [])

    def test_scenario_b_missing_project_asks_and_does_not_write(self) -> None:
        vault = MockMCPVault()
        workflow = ProjectMemoryWorkflow(vault)
        result = workflow.ensure_project_memory(REPO)
        self.assertEqual(result, "awaiting-approval")
        self.assertEqual(workflow.conversation.messages, [INIT_QUESTION])
        self.assertEqual(vault.notes, {})
        write_calls = [name for name, _ in vault.calls if name == "write_note"]
        self.assertEqual(write_calls, [])

    def test_scenario_c_user_declines(self) -> None:
        vault = MockMCPVault()
        conversation = Conversation()
        workflow = ProjectMemoryWorkflow(vault, conversation)
        first = workflow.ensure_project_memory(REPO, user_reply="no")
        second = workflow.ensure_project_memory(REPO, user_reply="no")
        self.assertEqual(first, "declined")
        self.assertEqual(second, "declined")
        self.assertEqual(vault.notes, {})
        self.assertEqual(conversation.messages.count(INIT_QUESTION), 1)

    def test_scenario_d_user_approves_initialization(self) -> None:
        vault = MockMCPVault()
        workflow = ProjectMemoryWorkflow(vault)
        result = workflow.ensure_project_memory(REPO, user_reply="yes")
        self.assertEqual(result, "initialized")
        slug = "My-SaaS-Platform"
        self.assertIn("00-INDEX.md", vault.notes)
        self.assertIn("Ideas/INDEX.md", vault.notes)
        self.assertIn("Projects/INDEX.md", vault.notes)
        self.assertIn(f"Projects/{slug}/PROJECT.md", vault.notes)
        self.assertIn(f"Projects/{slug}/Docs/INDEX.md", vault.notes)
        self.assertIn(f"Projects/{slug}/Sessions/INDEX.md", vault.notes)
        self.assertIn(f"Projects/{slug}/Features/INDEX.md", vault.notes)
        project = vault.notes[f"Projects/{slug}/PROJECT.md"]
        self.assertTrue(project.startswith("Summary:"))
        self.assertIn("A verified billing API.", project)
        self.assertIn("Unknown", project)
        self.assertNotIn("[Project Name]", project)
        listing = vault.list_directory(f"Projects/{slug}")
        self.assertIn("PROJECT.md", listing["files"])

    def test_scenario_d_explicit_init_skips_question(self) -> None:
        vault = MockMCPVault()
        workflow = ProjectMemoryWorkflow(vault)
        result = workflow.ensure_project_memory(REPO, explicit_init=True)
        self.assertEqual(result, "initialized")
        self.assertFalse(workflow.conversation.asked_init)

    def test_scenario_e_existing_memory_reads_without_duplicates(self) -> None:
        vault = MockMCPVault()
        workflow = ProjectMemoryWorkflow(vault)
        workflow.ensure_project_memory(REPO, user_reply="yes")
        before = dict(vault.notes)
        loaded = workflow.retrieve_relevant("My-SaaS-Platform", "Billing")
        self.assertIn("Projects/My-SaaS-Platform/PROJECT.md", loaded)
        self.assertTrue(any(path.endswith("Features/Billing.md") for path in loaded))
        result = workflow.ensure_project_memory(REPO, user_reply="yes")
        self.assertEqual(result, "existing")
        self.assertEqual(set(vault.notes), set(before))
        summary_reads = [
            args
            for name, args in vault.calls
            if name == "read_note_lines" and args.get("startLine") == 1
        ]
        self.assertTrue(summary_reads)

    def test_scenario_f_session_completion_preserves_history(self) -> None:
        vault = MockMCPVault()
        workflow = ProjectMemoryWorkflow(vault)
        workflow.ensure_project_memory(REPO, user_reply="yes")
        first = workflow.save_session(
            "My-SaaS-Platform",
            "2026-12-29",
            "Cursor",
            "Billing",
            {
                "project": "my-saas-platform",
                "objective": "Add invoice listing",
                "feature": "Billing",
                "status": "Completed",
                "context": "Need a list endpoint.",
                "work": "Added GET /invoices.",
                "decisions": "Keep pagination cursor-based.",
                "files": "api/invoices.py",
                "problems": "None",
                "solutions": "None",
                "pending": "None",
                "next": "Add invoice filters.",
            },
        )
        second = workflow.save_session(
            "My-SaaS-Platform",
            "2026-12-30",
            "Cursor",
            "Billing-Filters",
            {
                "project": "my-saas-platform",
                "objective": "Add invoice filters",
                "work": "Added status filter.",
            },
        )
        self.assertIn(first, vault.notes)
        self.assertIn(second, vault.notes)
        self.assertIn("Added GET /invoices.", vault.notes[first])
        index = vault.notes["Projects/My-SaaS-Platform/Sessions/INDEX.md"]
        self.assertIn("2026-12-29-Cursor-Billing", index)
        self.assertIn("2026-12-30-Cursor-Billing-Filters", index)

    def test_scenario_g_feature_update(self) -> None:
        vault = MockMCPVault()
        workflow = ProjectMemoryWorkflow(vault)
        workflow.ensure_project_memory(REPO, user_reply="yes")
        session_path = workflow.save_session(
            "My-SaaS-Platform",
            "2026-12-29",
            "Cursor",
            "Billing",
            {"project": "my-saas-platform", "work": "Implemented invoice listing."},
        )
        session_link = session_path.rsplit("/", 1)[-1].removesuffix(".md")
        workflow.update_feature(
            "My-SaaS-Platform",
            "Billing",
            "Implemented",
            session_link,
            "GET /invoices exists in api/invoices.py.",
        )
        feature = vault.notes["Projects/My-SaaS-Platform/Features/Billing.md"]
        self.assertIn("Status: Implemented", feature)
        self.assertIn(session_link, feature)
        self.assertIn("GET /invoices exists", feature)
        index = vault.notes["Projects/My-SaaS-Platform/Features/INDEX.md"]
        self.assertIn("Billing", index)

    def test_scenario_h_initialized_notes_follow_summary_rule(self) -> None:
        vault = MockMCPVault()
        workflow = ProjectMemoryWorkflow(vault)
        workflow.ensure_project_memory(REPO, user_reply="yes")
        for path, content in vault.notes.items():
            first = content.splitlines()[0]
            self.assertTrue(first.startswith("Summary:"), path)
            self.assertLessEqual(len(first), 300, path)
            self.assertFalse(content.startswith("---"), path)

    def test_scenario_i_secret_handling(self) -> None:
        vault = MockMCPVault()
        workflow = ProjectMemoryWorkflow(vault)
        workflow.ensure_project_memory(REPO, user_reply="yes")
        with self.assertRaises(SkillStop) as raised:
            workflow.save_session(
                "My-SaaS-Platform",
                "2026-12-29",
                "Cursor",
                "Secrets",
                {
                    "project": "my-saas-platform",
                    "work": "Stored api_key=sk-live-1234567890 in the note.",
                },
            )
        self.assertEqual(str(raised.exception), "secret-blocked")
        self.assertFalse(
            any("sk-live-1234567890" in content for content in vault.notes.values())
        )

    def test_read_only_mode_blocks_writes(self) -> None:
        vault = MockMCPVault(read_only=True)
        workflow = ProjectMemoryWorkflow(vault)
        workflow.discover()
        with self.assertRaises(MCPVaultReadOnly):
            workflow.ensure_project_memory(REPO, user_reply="yes")
        self.assertEqual(vault.notes, {})


if __name__ == "__main__":
    unittest.main()
