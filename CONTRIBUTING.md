# Contributing

Thank you for helping improve Obsidian Project Memory.

This repository ships one Agent Skill. Keep changes focused on that skill, its
templates, references, validation, tests, and documentation.

## Ground rules

- Do not add an MCP server. Vault access belongs to [MCPVault](https://github.com/bitbonsai/mcpvault).
- Do not document a filesystem, shell, or Python fallback for Obsidian operations.
- Keep `SKILL.md` concise. Put detailed policy in `references/`.
- Keep file references one level deep from `SKILL.md`.
- New vault note templates must start with a `Summary:` line of 300 characters or fewer.
- Do not add YAML frontmatter to new templates unless a documented vault convention requires it.
- Tests must run without a real Obsidian vault or live MCP server.

## Development

Python 3.10+ is enough for local checks. The validation scripts use the standard library only.

```bash
python skills/obsidian-project-memory/scripts/validate_templates.py
python -m unittest discover -s tests -v
```

## Pull requests

1. Describe the user-facing behavior change.
2. Update references, templates, or tests when the skill rules change.
3. Keep `CHANGELOG.md` current for user-visible changes.
4. Confirm the template validator and unit tests pass.

## Issues

Please include:

- Agent and version
- Whether MCPVault tools were visible
- Whether the MCPVault connection was read-only
- Vault layout details that do not include secrets
- Expected vs actual skill behavior

Do not paste API keys, tokens, passwords, or private customer data into issues.
