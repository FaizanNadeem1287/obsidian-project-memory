# Project Management

## Identify the current project

Use available workspace context:

- Repository name
- Project configuration files such as `package.json`, `pyproject.toml`,
  `Cargo.toml`, `go.mod`, or `pubspec.yaml`
- README
- Existing project documentation
- Git repository information when available

## Project slug rules

Generate one stable folder name per project.

1. Start from the repository or package name.
2. Replace spaces and underscores with hyphens.
3. Split on hyphens.
4. Preserve a token that already contains uppercase letters.
5. Preserve common acronyms in uppercase: `AI`, `API`, `SDK`, `CLI`, `UI`,
   `MCP`, `SaaS`, `JWT`, `SQL`.
6. Title-case remaining tokens.
7. Rejoin with hyphens.
8. Strip characters that are unsafe in vault paths.

Examples:

- `NextAssist-AI` stays `NextAssist-AI`
- `my-saas-platform` becomes `My-SaaS-Platform`
- `obsidian_management_workflow` becomes `Obsidian-Management-Workflow`

Before creating a new folder, compare the slug, display name, and aliases
against `Projects/INDEX.md` and existing `Projects/` directories. Reuse an
existing project when it is clearly the same codebase.

If two projects could match, ask the user which one to use.

## Detect existing memory

Look for:

- `Projects/PROJECT-SLUG/PROJECT.md`
- notes under `Docs/`, `Sessions/`, and `Features/`

Meaningful notes mean more than empty folders. If `PROJECT.md` or other
project-specific notes exist, use that knowledge base.

## Permission to initialize

If no project-specific notes exist and the user did not explicitly ask to
initialize memory, ask:

> No Obsidian knowledge base was found for this project. Would you like me to create one using the standard project structure in your connected Obsidian vault?

Wait. Do not write anything before approval.

If the user declines:

- Do not create the project directory
- Do not create `PROJECT.md`
- Do not create documentation, session summaries, or feature notes
- Continue the development task without Obsidian
- Do not ask the same question again in this conversation

If the user already asked to initialize project memory, that is authorization.

## Initialization

After approval, and only through MCPVault:

1. Ensure root indexes exist, creating them only after any required approval.
2. Create `Projects/PROJECT-SLUG/` with `PROJECT.md`, `Docs/INDEX.md`,
   `Sessions/INDEX.md`, and `Features/INDEX.md`.
3. Inspect the source repository.
4. Populate `PROJECT.md` with verified information only.
5. Document existing substantial features only when they are evident in the
   repository.
6. Update `Projects/INDEX.md`.
7. Verify created files with MCPVault reads and directory listings.

Never overwrite existing vault content during initialization.

## `PROJECT.md` contents

Include:

- Project overview
- Project purpose
- Problem being solved
- Target users
- Technology stack
- Repository structure
- Architecture overview
- Backend and frontend information
- Database architecture
- External integrations
- Development commands
- Testing instructions
- Deployment overview
- Current project status
- Important constraints
- Related notes

Only document verified information. If something is unknown, label it
`Unknown`. Do not guess architecture or implementation details.

Update `PROJECT.md` when important project-level information changes.
