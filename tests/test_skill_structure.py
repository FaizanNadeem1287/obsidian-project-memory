#!/usr/bin/env python3
"""Static checks for skill metadata, MCPVault policy, and required files."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_ROOT = REPO_ROOT / "skills" / "obsidian-project-memory"
SKILL_MD = SKILL_ROOT / "SKILL.md"

REQUIRED_REFERENCES = [
    "vault-structure.md",
    "mcpvault-integration.md",
    "project-management.md",
    "session-management.md",
    "documentation-management.md",
    "feature-management.md",
    "ideas-management.md",
    "memory-quality-rules.md",
]


def parse_frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        raise AssertionError("SKILL.md must start with YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise AssertionError("SKILL.md frontmatter is not closed")
    block = text[4:end]
    data: dict[str, str] = {}
    current_key = None
    folded: list[str] = []
    for raw_line in block.splitlines():
        if current_key and (raw_line.startswith("  ") or raw_line.startswith("\t")):
            folded.append(raw_line.strip())
            continue
        if current_key:
            data[current_key] = " ".join(folded).strip()
            current_key = None
            folded = []
        if ":" not in raw_line:
            continue
        key, value = raw_line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if value in {">", "|"}:
            current_key = key
            folded = []
        else:
            data[key] = value.strip('"')
    if current_key:
        data[current_key] = " ".join(folded).strip()
    return data


class SkillStructureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.text = SKILL_MD.read_text(encoding="utf-8")
        cls.frontmatter = parse_frontmatter(cls.text)

    def test_skill_name_matches_directory(self) -> None:
        self.assertEqual(self.frontmatter["name"], "obsidian-project-memory")
        self.assertEqual(SKILL_ROOT.name, self.frontmatter["name"])
        self.assertRegex(self.frontmatter["name"], r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

    def test_description_covers_activation_and_skip_cases(self) -> None:
        description = self.frontmatter["description"]
        self.assertGreaterEqual(len(description), 1)
        self.assertLessEqual(len(description), 1024)
        self.assertIn("MCPVault", description)
        self.assertIn("Skip trivial questions", description)

    def test_compatibility_requires_mcpvault_and_disclaims_install(self) -> None:
        compatibility = self.frontmatter["compatibility"]
        self.assertLessEqual(len(compatibility), 500)
        self.assertIn("MCPVault", compatibility)
        self.assertIn("does not install", compatibility)

    def test_skill_md_stays_concise(self) -> None:
        self.assertLessEqual(len(self.text.splitlines()), 500)

    def test_required_references_exist(self) -> None:
        for name in REQUIRED_REFERENCES:
            path = SKILL_ROOT / "references" / name
            self.assertTrue(path.is_file(), name)
            self.assertIn(f"references/{name}", self.text)

    def test_mcpvault_gate_forbids_filesystem_bypass(self) -> None:
        combined = self.text + "\n".join(
            (SKILL_ROOT / "references" / name).read_text(encoding="utf-8")
            for name in REQUIRED_REFERENCES
        )
        self.assertIn("MCPVault is mandatory", combined)
        self.assertIn("https://github.com/bitbonsai/mcpvault#installation", combined)
        self.assertRegex(
            combined,
            re.compile(r"filesystem|operating system", re.I),
        )
        collapsed = " ".join(self.text.split())
        self.assertIn("Do not assume the server is named `obsidian`", collapsed)
        self.assertIn("read-only", combined.lower())

    def test_permission_question_is_exact(self) -> None:
        self.assertIn(
            "No Obsidian knowledge base was found for this project. Would you like me to create one using the standard project structure in your connected Obsidian vault?",
            self.text,
        )

    def test_skill_does_not_claim_to_install_mcpvault(self) -> None:
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("does not install", readme.lower())
        self.assertNotIn("installing this skill automatically installs MCPVault", readme.lower())


if __name__ == "__main__":
    unittest.main()
