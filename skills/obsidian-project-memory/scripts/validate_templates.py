#!/usr/bin/env python3
"""Validate Obsidian Project Memory note templates.

Checks that every required template exists, starts with a Summary line of at
most 300 characters, has no YAML frontmatter before that summary, and contains
the expected placeholders.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MAX_SUMMARY_CHARS = 300
SUMMARY_PREFIX = "Summary:"

REQUIRED_TEMPLATES = {
    "root-index.md": ("[PROJECT-SLUG]",),
    "ideas-index.md": ("Ideas",),
    "projects-index.md": ("[Project Name]", "[PROJECT-SLUG]"),
    "project.md": ("[Project Name]",),
    "folder-index.md": ("[Folder Name]", "[Project Name]"),
    "session.md": ("[Project Name]", "[Date]", "[Agent]", "[Topic]"),
    "documentation.md": ("[Project Name]", "[Subject]", "[Document Title]"),
    "feature.md": ("[Project Name]", "[Feature Name]"),
    "idea.md": ("[Idea Name]",),
}

GENERIC_SUMMARIES = {
    "summary: this document contains information.",
    "summary: this is a document.",
    "summary: template.",
    "summary: notes.",
}


def default_templates_dir() -> Path:
    return Path(__file__).resolve().parent.parent / "assets" / "templates"


def first_content_line(text: str) -> str:
    for line in text.splitlines():
        if line.strip():
            return line.rstrip("\n")
    return ""


def summary_errors(path: Path, text: str, expected_placeholders: tuple[str, ...]) -> list[str]:
    errors: list[str] = []
    if text.startswith("---"):
        errors.append(f"{path.name}: YAML frontmatter appears before the summary")

    lines = text.splitlines()
    if not lines:
        errors.append(f"{path.name}: file is empty")
        return errors

    first_line = lines[0]
    if first_line != first_line.lstrip():
        errors.append(f"{path.name}: first line must not be indented")
    if not first_line.startswith(SUMMARY_PREFIX):
        errors.append(
            f"{path.name}: first line must start with '{SUMMARY_PREFIX}' "
            f"(found {first_content_line(text)!r})"
        )
        return errors

    summary_body = first_line[len(SUMMARY_PREFIX) :].strip()
    if not summary_body:
        errors.append(f"{path.name}: summary text is empty")
    if len(first_line) > MAX_SUMMARY_CHARS:
        errors.append(
            f"{path.name}: summary line is {len(first_line)} characters; "
            f"maximum is {MAX_SUMMARY_CHARS}"
        )
    if first_line.lower() in GENERIC_SUMMARIES:
        errors.append(f"{path.name}: summary is too generic")
    if first_line.startswith("#"):
        errors.append(f"{path.name}: heading appears before the summary")

    for placeholder in expected_placeholders:
        if placeholder not in text:
            errors.append(f"{path.name}: missing placeholder {placeholder}")

    return errors


def validate_templates(templates_dir: Path) -> list[str]:
    errors: list[str] = []
    if not templates_dir.is_dir():
        return [f"templates directory not found: {templates_dir}"]

    for name, placeholders in REQUIRED_TEMPLATES.items():
        path = templates_dir / name
        if not path.is_file():
            errors.append(f"missing template: {name}")
            continue
        text = path.read_text(encoding="utf-8")
        errors.extend(summary_errors(path, text, placeholders))

    extra = sorted(
        p.name
        for p in templates_dir.glob("*.md")
        if p.name not in REQUIRED_TEMPLATES
    )
    for name in extra:
        path = templates_dir / name
        errors.extend(summary_errors(path, path.read_text(encoding="utf-8"), ()))

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--templates-dir",
        type=Path,
        default=default_templates_dir(),
        help="Directory containing Markdown templates",
    )
    args = parser.parse_args(argv)
    errors = validate_templates(args.templates_dir)
    if errors:
        print("Template validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"OK: {len(REQUIRED_TEMPLATES)} templates validated in {args.templates_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
