# Documentation Management

`Docs/` holds relatively stable technical documentation.

Typical subjects:

- Architecture
- Backend architecture
- Frontend architecture
- Database design
- API documentation
- Authentication
- Deployment
- External integrations
- Coding conventions
- Development setup

## Workflow

1. Inspect existing documentation before creating a new document.
2. Update an existing document when the subject already has a home.
3. Avoid duplicate documentation.
4. Keep each document focused on one subject.
5. Add relevant Obsidian wikilinks.
6. Update `Docs/INDEX.md`.
7. Preserve meaningful historical decisions.
8. Ensure documentation matches the current source code.

Do not generate documentation just to fill folders.

## Technical decision records

When the user asks to record a technical decision, update the relevant docs
note or add a focused decision section. Include the decision, rationale,
status, and date. If a later decision supersedes an earlier one, keep the
earlier record and mark it superseded.

## Accuracy

Source code is the source of truth for current implementation. If docs and
code disagree, verify against the code and update the docs. Distinguish
confirmed facts from assumptions. Label unknowns as `Unknown`.
