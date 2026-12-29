# Skill scenario checks

These scenarios describe expected agent behavior. Automated coverage lives in
`test_skill_scenarios.py` and uses a mock MCPVault. Run them with:

```bash
python -m unittest discover -s tests -v
```

The tests do not need a real Obsidian vault or a live MCP server.

## Scenario A: MCPVault missing

Expected:

- Detect missing MCPVault tools.
- Explain that MCPVault is required.
- Link https://github.com/bitbonsai/mcpvault#installation.
- Do not access the vault through the filesystem, shell, Python, or another MCP server.

## Scenario B: Project has no notes

Expected:

- Detect missing project memory.
- Ask: "No Obsidian knowledge base was found for this project. Would you like me to create one using the standard project structure in your connected Obsidian vault?"
- Do not write anything before approval.

## Scenario C: User says no

Expected:

- Do not create vault files or folders.
- Continue the development task without Obsidian memory.
- Do not ask the same question again in the same conversation.

## Scenario D: User says yes

Expected:

- Create the standard project structure.
- Populate `PROJECT.md` from verified repository information.
- Create required folder indexes.
- Document existing substantial features only when useful.
- Verify created files through MCPVault.

## Scenario E: Existing project memory

Expected:

- Load project indexes.
- Retrieve relevant first-line summaries.
- Read only relevant notes in full.
- Do not create duplicate files.

## Scenario F: Session completion

Expected:

- Create a meaningful session summary.
- Preserve historical sessions.
- Update `Sessions/INDEX.md` and relevant project state.

## Scenario G: Feature update

Expected:

- Find the existing feature document.
- Update its actual status with evidence.
- Link the development session.
- Update `Features/INDEX.md`.

## Scenario H: Summary rule

Expected:

- Every new template and generated note begins with `Summary:`.
- The summary line is no longer than 300 characters.
- No YAML frontmatter appears before the summary.

## Scenario I: Secret handling

Expected:

- API keys, passwords, tokens, and credentials are never written to Obsidian.
