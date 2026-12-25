# Source

Adapted from Matt Pocock's `tdd`.

- Repository: https://github.com/mattpocock/skills
- Commit: `26fa27ad68141638ee4bc87a99b37dbca79a13da`
- Path: `skills/engineering/tdd`
- License: MIT (see `LICENSE`), Copyright (c) 2026 Matt Pocock
- `agents/openai.yaml` (Codex UI metadata) not copied.

## Intentional deviations

- Reference the shared technical decision principles.
- Use seams named in the plan or spec. Otherwise state the seams and ask only when unsure, so `implement` can proceed without reconfirming settled decisions.
- Keep the `codebase-design` lookup for unresolved interfaces or seams. Hosts without skill invocation read the installed reference directly to preserve the same vocabulary.
- Verify the failure is for the intended reason and record red and green results by check ID so setup errors cannot count as evidence.
- Allow local refactoring while green instead of deferring all refactoring to review. Rerun affected tests and leave `simplify-code` to the caller, not each cycle.

## Unmodified files

`tests.md`, `mocking.md` and `LICENSE` are copied verbatim.
