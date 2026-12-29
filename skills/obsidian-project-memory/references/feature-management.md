# Feature Management

`Features/` manages substantial feature specifications and implementation
status. Create a separate note for each substantial feature, not for every
minor technical task.

Example file names:

- `Authentication.md`
- `User-Management.md`
- `Subscription-Management.md`
- `Notification-System.md`

## Feature document contents

Use [the feature template](../assets/templates/feature.md):

- Feature overview
- Business requirements
- Functional requirements
- Non-functional requirements
- User flows
- Technical design
- Dependencies
- Implementation status
- Acceptance criteria
- Testing information
- Known issues
- Related sessions
- Related technical documentation

## Status values

Use only:

- Proposed
- Planned
- In Progress
- Implemented
- Tested
- Deprecated

Do not mark a feature Implemented or Tested without evidence from the
repository, a completed implementation, or an actual test run.

## Workflow when working on a feature

1. Retrieve the existing feature document.
2. Understand its requirements.
3. Compare requirements with current implementation.
4. Perform the development task.
5. Update the feature's implementation status.
6. Document important changes.
7. Link the relevant development session.
8. Update `Features/INDEX.md`.

If no feature note exists and the work is a substantial feature, create one
from verified requirements. If the task is minor, keep the change in the
session note instead.
