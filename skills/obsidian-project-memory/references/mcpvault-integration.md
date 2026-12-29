# MCPVault Integration

MCPVault is the only allowed interface to the Obsidian vault.

- Repository: https://github.com/bitbonsai/mcpvault
- Package: `@bitbonsai/mcpvault`
- Installation: https://github.com/bitbonsai/mcpvault#installation

This skill does not install, start, or configure MCPVault.

## Requirements

- Node.js 22.12.0 or newer for the documented local MCPVault installation
- An existing Obsidian vault
- An MCP-compatible agent
- MCPVault configured for the intended vault
- Read/write tool access when the task needs to create or update notes

## Discover tools before calling them

Always inspect the tools and schemas exposed by the current agent.

- The MCP server may be registered under any namespace.
- Tool names may be prefixed or otherwise namespaced.
- Match operations by capability and input schema, not by a hardcoded server
  label.

Core operations:

| Capability | Typical tool |
| --- | --- |
| List folders | `list_directory` |
| Search notes | `search_notes` |
| Read a note | `read_note` |
| Read a line range | `read_note_lines` |
| Read headings | `get_note_outline` |
| Read several notes | `read_multiple_notes` |
| Create or replace a note | `write_note` |
| Replace an exact string | `patch_note` |
| Read frontmatter | `get_frontmatter` |
| Update frontmatter | `update_frontmatter` |
| Note metadata | `get_notes_info` |
| Vault stats | `get_vault_stats` |
| Resolve a wikilink | `wiki_link` |
| Tags | `manage_tags`, `list_all_tags` |
| Move a note | `move_note` |
| Move a file | `move_file` |
| Delete a note | `delete_note` |

Use the schema that the live tool actually exposes.

## Availability checks

Before any Obsidian operation:

1. Check whether MCPVault tools are available.
2. Verify that read operations are available.
3. Verify that write operations are available before creating or updating notes.
4. Determine whether the server is operating in read-only mode.

Read-only signals include `--read-only` configuration, missing `write_note` /
`patch_note` / `update_frontmatter`, or write calls that fail because mutation
tools are disabled.

## Missing MCPVault

If MCPVault is unavailable:

- Do not read or write vault files through the operating system.
- Do not substitute Python, shell commands, direct file operations, or another
  MCP server.
- Explain that MCPVault is required.
- Provide https://github.com/bitbonsai/mcpvault#installation and the relevant
  client configuration guidance.
- Stop Obsidian operations until the dependency is available.

## Paths and confirmation

- All vault paths are relative to the configured vault root.
- Use forward-slash vault-relative paths such as `Projects/My-App/PROJECT.md`.
- `write_note` can create parent folders. After creating notes, verify the
  directory with `list_directory`.
- `delete_note` requires `confirmPath` to match `path` exactly.
- `move_file` requires matching `confirmOldPath` and `confirmNewPath`.
- `patch_note` fails when `oldString` matches more than once unless
  `replaceAll` is true. Include surrounding context for unique matches.
- Never assume an operation succeeded until the MCP response confirms it.

## Recommended operation policy

- Prefer targeted `patch_note` updates over full rewrites.
- Read an existing note before changing it.
- Do not overwrite a note unless the overwrite is intentional.
- Do not delete, move, or rename existing notes automatically.
- If the user requests deletion or migration, list the affected paths and get
  explicit confirmation first.
- After `move_note`, repair wikilinks explicitly if a move was authorized.
  `move_note` reports `linkedFrom` and does not rewrite other notes.

## Read-only mode

If the connection is read-only:

- Retrieval and review may continue.
- Do not attempt writes.
- Tell the user that MCPVault is connected without write tools and that notes
  cannot be created or updated until write access is enabled.
