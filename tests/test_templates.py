#!/usr/bin/env python3
"""Template presence and placeholder tests."""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_ROOT = REPO_ROOT / "skills" / "obsidian-project-memory"
TEMPLATES_DIR = SKILL_ROOT / "assets" / "templates"
VALIDATOR_PATH = SKILL_ROOT / "scripts" / "validate_templates.py"


def load_validator():
    spec = importlib.util.spec_from_file_location("validate_templates", VALIDATOR_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class TemplateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.validator = load_validator()

    def test_required_templates_exist(self) -> None:
        for name in self.validator.REQUIRED_TEMPLATES:
            self.assertTrue((TEMPLATES_DIR / name).is_file(), name)

    def test_validator_accepts_skill_templates(self) -> None:
        errors = self.validator.validate_templates(TEMPLATES_DIR)
        self.assertEqual(errors, [])

    def test_templates_do_not_contain_fake_project_data(self) -> None:
        forbidden = ("NextAssist", "Acme Corp", "lorem ipsum", "TODO implement auth")
        for path in TEMPLATES_DIR.glob("*.md"):
            text = path.read_text(encoding="utf-8")
            for snippet in forbidden:
                self.assertNotIn(snippet, text, f"{path.name} contains {snippet!r}")

    def test_templates_use_placeholders(self) -> None:
        project = (TEMPLATES_DIR / "project.md").read_text(encoding="utf-8")
        feature = (TEMPLATES_DIR / "feature.md").read_text(encoding="utf-8")
        session = (TEMPLATES_DIR / "session.md").read_text(encoding="utf-8")
        self.assertIn("[Project Name]", project)
        self.assertIn("[Feature Name]", feature)
        self.assertIn("[Date]", session)


if __name__ == "__main__":
    unittest.main()
