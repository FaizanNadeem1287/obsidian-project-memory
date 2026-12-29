Summary: Root index for this Obsidian knowledge base covering vault layout, Ideas and Projects folders, organization rules, and how coding agents should navigate project memory.

# Knowledge Base Index

This vault stores durable software-project knowledge for AI coding agents and humans.

## Layout

- `Ideas/` — global product, startup, and experiment ideas. See [[Ideas/INDEX]].
- `Projects/` — one folder per software project. See [[Projects/INDEX]].

## Organization rules

- Each project lives in `Projects/[PROJECT-SLUG]/` with `PROJECT.md`, `Docs/`, `Sessions/`, and `Features/`.
- Every new note starts with a `Summary:` line of 300 characters or fewer.
- Agents must use MCPVault for vault reads and writes.
- Agents must ask before creating a missing project knowledge base.
- Do not store secrets, credentials, or private customer data.

## How agents should use this vault

1. Read this index.
2. Open the matching project `PROJECT.md`.
3. Read folder indexes and first-line summaries before loading full notes.
4. Update indexes when notes are added or materially changed.
