# Memory Quality Rules

The knowledge base should preserve useful knowledge, not become a dumping
ground.

## Source of truth

- Source code is the source of truth for current implementation.
- Obsidian preserves reasoning, decisions, requirements, and historical
  context.
- Verify documentation against source code.
- Distinguish confirmed facts from assumptions.
- Preserve superseded decisions with a clear historical status.

## Note quality

- Avoid duplicate notes.
- Keep documents concise but complete.
- Update existing documents instead of creating unnecessary copies.
- Keep each document focused on one subject.
- Use specific first-line summaries.
- Maintain indexes and wikilinks.

## Summary rule

Every newly created Markdown note starts with `Summary:` on line 1.

1. The summary must not exceed 300 characters.
2. The summary must accurately describe the document.
3. No YAML frontmatter or heading may appear before the summary in new notes.
4. Do not use generic summaries such as "This document contains information."
5. Update the summary when the document's purpose or scope changes.
6. Apply the rule to indexes, project files, documentation, features, sessions,
   and idea notes.
7. Use the first line of each document for initial relevance checking.

If an existing document already contains YAML frontmatter, do not damage its
metadata to enforce the summary rule. Report the legacy formatting exception
or request approval for migration.

## Security

Never store:

- API keys
- Passwords
- Tokens
- Private credentials
- Connection strings that contain secrets
- Sensitive customer data
- Private chain-of-thought or internal reasoning

If source material contains a secret, omit it from the vault note and mention
only that a secret exists in the original location if that fact is needed.

## Destructive changes

Do not delete information without authorization. Prefer status updates and
historical notes over silent removal.
