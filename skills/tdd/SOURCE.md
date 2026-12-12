# Source

- Repository: https://github.com/mattpocock/skills
- Commit: `26fa27ad68141638ee4bc87a99b37dbca79a13da`
- Path: `skills/engineering/tdd`
- License: MIT (see `LICENSE`), Copyright (c) 2026 Matt Pocock
- `agents/openai.yaml` (Codex UI metadata) not copied.

## Changes

`SKILL.md`, section "Seams: where tests go" only:

- Heading "Test only at pre-agreed seams." became "Test only at agreed seams." (seams may come from the plan).
- "Test only at pre-agreed seams ... confirm them with the user. No test is written at an unconfirmed seam." became:
  use seams named in the plan or spec (e.g. a "Test seams" section in the plan or OpenSpec `design.md`); otherwise
  pick and state them, confirm with the user only when unsure. "No test is written at an unstated seam."
- "Ask: ... Give each proposed seam a one-line note ..." became "Give each seam you state a one-line note ...
  When unsure, ask: ...".

Reason: run unattended from `implement` with a plan or OpenSpec change. `tests.md` and `mocking.md` are verbatim.

`SKILL.md`, section "Rules of the loop":

- Pointed the post-loop refactoring note to `simplify-code` instead of `code-review` (which was folded into `simplify-code`).
