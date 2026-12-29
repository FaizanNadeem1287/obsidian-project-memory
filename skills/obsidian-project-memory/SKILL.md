---
name: obsidian-project-memory
description: >
  Maintains software-project memory in an Obsidian vault through MCPVault:
  project overviews, documentation, development sessions, feature specs, and
  ideas. Use when working on a software project, implementing or debugging a
  feature, recalling prior sessions, recording decisions, or capturing an idea.
  Skip trivial questions and unrelated conversations. Requires MCPVault; does
  not install it.
license: MIT
compatibility: >
  Requires MCPVault (@bitbonsai/mcpvault) connected to an existing Obsidian
  vault and an MCP-compatible agent. Node.js 22.12.0+ for the documented local
  MCPVault install. Installing this skill does not install or configure MCPVault.
metadata:
  author: obsidian-project-memory
  version: "0.1.0"
---

# Obsidian Project Memory

Keep durable software-project knowledge in the connected Obsidian vault. Source
code is the source of truth for implementation. The vault stores reasoning,
requirements, decisions, session history, feature status, and ideas.

MCPVault is mandatory. Read [MCPVault integration](references/mcpvault-integration.md)
before any vault operation. Never access the vault through the filesystem,
shell, Python, or another MCP server.

## When to use this skill

Activate for software-project work: implementing or changing a feature,
debugging, recalling prior sessions, managing documentation, recording
decisions, tracking features, saving or retrieving project knowledge, or
capturing an idea.

Do not start documentation workflows for trivial questions or unrelated
conversations.

Supported intents include: initialize project memory, read project memory, save
a development session, update documentation, record a technical decision,
create or update a feature, save an idea, review project memory, and sync
project knowledge.

## Required first step: MCPVault gate

1. Inspect the live MCP tools and input schemas in the current agent. Do not
   assume the server is named `obsidian` or that tool names are unprefixed.
2. Match MCPVault operations by capability: `read_note`, `write_note`,
   `patch_note`, `list_directory`, `read_multiple_notes`, `search_notes`,
   `get_note_outline`, `read_note_lines`, `get_frontmatter`,
   `update_frontmatter`, `get_notes_info`, `get_vault_stats`, `wiki_link`,
   `manage_tags`, `list_all_tags`, `move_note`, `move_file`, `delete_note`.
3. Confirm read operations are available before reading.
4. Confirm write operations are available before creating or updating notes.
5. If write tools are missing, treat the connection as read-only. Read if
   needed, then stop before any vault mutation.

If MCPVault tools are unavailable:

- Explain that MCPVault is required.
- Link https://github.com/bitbonsai/mcpvault#installation
- State that this skill does not install MCPVault.
- Stop Obsidian operations until MCPVault is available.

## Detect whether project notes exist

Whenever this skill is active in a project:

1. Discover the vault with MCPVault: list the vault root, read `00-INDEX.md` if
   present, read `Projects/INDEX.md` if present, and identify project folders.
2. Identify the current project from repository name, config files, README,
   existing docs, and git context. Normalize a project slug. Check existing
   names and aliases before treating a project as missing.
3. Look for `Projects/PROJECT-SLUG/PROJECT.md` and inspect `Docs/`, `Sessions/`,
   and `Features/`.

If meaningful project notes exist, use the existing knowledge base.

If they do not exist, and the user did not already ask to initialize memory,
ask exactly:

> No Obsidian knowledge base was found for this project. Would you like me to create one using the standard project structure in your connected Obsidian vault?

Wait for the answer.

- Yes: initialize with the templates in `assets/templates/`. Inspect the source
  repository and write only verified facts. Label unknowns as unknown.
- No: create nothing in the vault. Continue the development task without
  Obsidian. Do not ask again in this conversation.

An explicit request to initialize project memory is already authorization.
If the vault lacks the expected root layout, explain the situation and get
approval before creating missing root indexes or reorganizing notes. Never
overwrite existing vault content during initialization.

Follow [vault structure](references/vault-structure.md) and
[project management](references/project-management.md). If `00-INDEX.md`
exists, follow its instructions instead of blindly imposing a new layout.

## Retrieval

Do not read the entire vault.

1. Read the root index.
2. Read `PROJECT.md`.
3. Read relevant folder indexes.
4. Read the first line or summary of candidate documents with `read_note_lines`.
5. Decide which documents relate to the task.
6. Read only those documents in full. Prefer `get_note_outline` plus
   `read_note_lines` for large notes, and `read_multiple_notes` for batches.
7. Use `search_notes` when summaries are insufficient.

## Writing notes

Every newly created Markdown note must start with:

```text
Summary: Specific description of this document, 300 characters or fewer.
```

The summary is line 1. No heading or YAML frontmatter may appear before it.
Do not use generic summaries. Update the summary when purpose or scope changes.
Do not add YAML frontmatter to new notes unless the user's vault conventions
explicitly require it. If an existing note already has frontmatter, do not
strip it to enforce the summary rule. Report the legacy exception or ask
before migrating.

Load the matching template from `assets/templates/` before creating a note.
Use MCPVault `write_note` for new notes, `patch_note` for targeted edits, and
`update_frontmatter` only for existing notes that already use frontmatter.
Verify writes with a subsequent read or `list_directory`. Never assume success
until the MCP response confirms it.

Do not delete, move, or rename notes automatically. Do not overwrite an
existing note until it has been read and the overwrite is intentional.

## Domain workflows

- Projects: [project management](references/project-management.md)
- Sessions: [session management](references/session-management.md)
- Docs: [documentation management](references/documentation-management.md)
- Features: [feature management](references/feature-management.md)
- Ideas: [ideas management](references/ideas-management.md)
- Quality and secrets: [memory quality rules](references/memory-quality-rules.md)

At the end of a meaningful development task, save a session summary and update
the relevant indexes, docs, and feature notes. Skip session notes for small
unrelated tasks.

Save ideas only when the user asks to capture them or clearly authorizes it.
Do not turn an idea into a project or feature automatically.

## Templates

| Note | Template |
| --- | --- |
| Vault root index | [assets/templates/root-index.md](assets/templates/root-index.md) |
| Ideas index | [assets/templates/ideas-index.md](assets/templates/ideas-index.md) |
| Projects index | [assets/templates/projects-index.md](assets/templates/projects-index.md) |
| Project overview | [assets/templates/project.md](assets/templates/project.md) |
| Folder index | [assets/templates/folder-index.md](assets/templates/folder-index.md) |
| Session | [assets/templates/session.md](assets/templates/session.md) |
| Documentation | [assets/templates/documentation.md](assets/templates/documentation.md) |
| Feature | [assets/templates/feature.md](assets/templates/feature.md) |
| Idea | [assets/templates/idea.md](assets/templates/idea.md) |

Replace placeholders such as `[Project Name]`. Do not leave template
placeholders in saved notes. Do not invent facts to fill a section; write
`Unknown` instead.
