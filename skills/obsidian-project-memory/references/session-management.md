# Session Management

`Sessions/` is a chronological record of meaningful AI-assisted development
work.

## File names

```text
YYYY-MM-DD-AGENT-TOPIC.md
```

Examples:

- `2026-12-29-Claude-Code-Authentication.md`
- `2026-12-29-Cursor-Frontend-Redesign.md`
- `2026-12-30-Gemini-Database-Optimization.md`

Use the agent name that actually performed the work. If a session note for the
same date, agent, and topic already exists, update that note instead of
creating a duplicate. Preserve earlier sessions; do not overwrite historical
records with a later session.

## Session document sections

Use [the session template](../assets/templates/session.md).

Required sections:

- Session Overview: date, agent, project, objective, related feature, status
- Context
- Work Completed
- Technical Decisions
- Files Modified
- Problems Encountered
- Solutions
- Pending Work
- Next Steps
- Related Notes

Link related documentation and features with wikilinks.

## Rules

- Preserve meaningful engineering context.
- Do not save every small interaction.
- Never fabricate implementation results.
- Never claim something was tested unless it was actually tested.
- Never save private credentials or secrets.
- Do not store the entire conversation by default.
- Summarize requirements, discussions, decisions, and outcomes.
- Preserve historical records rather than overwriting previous sessions.
- Avoid duplicate session notes.
- Update `Sessions/INDEX.md` whenever a new session is added.

At the end of a meaningful development task, summarize and save the session.
For small unrelated tasks, do not create a session document.

If the MCPVault connection is read-only, do not attempt to save the session.
Tell the user that the summary could not be written.
