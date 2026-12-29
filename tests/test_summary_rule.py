#!/usr/bin/env python3
"""Summary-rule tests for templates and generated notes."""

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


class SummaryRuleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.validator = load_validator()

    def test_every_template_starts_with_summary(self) -> None:
        for path in sorted(TEMPLATES_DIR.glob("*.md")):
            first_line = path.read_text(encoding="utf-8").splitlines()[0]
            self.assertTrue(
                first_line.startswith("Summary:"),
                f"{path.name} first line is {first_line!r}",
            )

    def test_every_template_summary_is_within_limit(self) -> None:
        for path in sorted(TEMPLATES_DIR.glob("*.md")):
            first_line = path.read_text(encoding="utf-8").splitlines()[0]
            self.assertLessEqual(len(first_line), 300, path.name)

    def test_no_yaml_before_summary(self) -> None:
        for path in sorted(TEMPLATES_DIR.glob("*.md")):
            text = path.read_text(encoding="utf-8")
            self.assertFalse(text.startswith("---"), path.name)
            self.assertFalse(text.splitlines()[0].startswith("#"), path.name)

    def test_validator_rejects_long_summary(self) -> None:
        long_line = "Summary: " + ("x" * 300)
        errors = self.validator.summary_errors(
            Path("too-long.md"),
            long_line + "\n\n# Title\n",
            (),
        )
        self.assertTrue(any("maximum is 300" in error for error in errors))

    def test_validator_rejects_frontmatter_before_summary(self) -> None:
        text = "---\ntitle: Example\n---\nSummary: A specific summary of this note.\n"
        errors = self.validator.summary_errors(Path("legacy.md"), text, ())
        self.assertTrue(any("YAML frontmatter" in error for error in errors))

    def test_validator_rejects_heading_first(self) -> None:
        text = "# Title\n\nSummary: Too late.\n"
        errors = self.validator.summary_errors(Path("heading.md"), text, ())
        self.assertTrue(any("first line must start with" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
