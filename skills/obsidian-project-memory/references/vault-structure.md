# Vault Structure

The MCPVault-configured vault root is the knowledge base. Do not nest an extra
`Developer-Knowledge-Base/` folder unless that is already the vault root name.

## Standard layout

```text
00-INDEX.md
Ideas/
  INDEX.md
  [Idea-Name].md
Projects/
  INDEX.md
  PROJECT-SLUG/
    PROJECT.md
    Docs/
      INDEX.md
    Sessions/
      INDEX.md
    Features/
      INDEX.md
```

Every project is independently manageable and uses its own `Docs/`,
`Sessions/`, and `Features/` folders.

Do not invent extra project categories or unnecessary folders.

## Root responsibilities

### `00-INDEX.md`

Explains the vault, folder structure, organization rules, and how agents should
use it. If this file exists, follow its instructions. Do not ignore a user's
existing root index in favor of a new layout.

### `Ideas/`

Global product ideas, startup ideas, technical experiments, and potential
future projects. Ideas stay here until the user explicitly promotes them.

### `Projects/`

All software project knowledge bases.

## Existing vaults

If the vault is not yet initialized with the expected root structure:

1. Explain what is missing.
2. Ask for approval before creating root indexes or reorganizing notes.
3. Never overwrite existing content during initialization.

If a vault already uses a compatible layout with different index wording,
adapt to the existing notes instead of rewriting them.

## Indexes

Maintain these indexes when notes are added or materially changed:

- `00-INDEX.md`
- `Ideas/INDEX.md`
- `Projects/INDEX.md`
- `Projects/PROJECT-SLUG/Docs/INDEX.md`
- `Projects/PROJECT-SLUG/Sessions/INDEX.md`
- `Projects/PROJECT-SLUG/Features/INDEX.md`

Index entries should include a wikilink and a one-line description.

## Linking

Use native Obsidian wikilinks such as `[[PROJECT]]`, `[[Architecture]]`,
`[[Authentication]]`, and `[[2026-12-29-Cursor-Frontend-Redesign]]`.

When `wiki_link` is available, use it to verify resolution and detect ambiguous
names. Prefer path-qualified links when two notes share a basename.

Avoid broken links and duplicate documents.
