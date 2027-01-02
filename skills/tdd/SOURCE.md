# Source

Adapted from Matt Pocock's `tdd`.

- Repository: https://github.com/mattpocock/skills
- Commit: `26fa27ad68141638ee4bc87a99b37dbca79a13da`
- Path: `skills/engineering/tdd`
- License: MIT (see `LICENSE`), Copyright (c) 2026 Matt Pocock

## Intentional deviations

- Reference the shared technical decision principles.
- Use seams named in the plan or spec. Otherwise state the seams and ask only when unsure, so `implement` can proceed without reconfirming settled decisions.
- Point the post-loop refactoring note to the cleanup stage (`simplify-code`) instead of upstream's `code-review`.
- Add `defaults.md` with test, comment and stale-document defaults for builders and fixers, adapted from Infinitary's delivery rules (https://github.com/infinitary-labs/infinitary-apps at `3cf95ba1d2099cdc22649c752d497d16dbd1cba9`, `docs/delivery-rigor.md`, MIT (see `LICENSE-infinitary`), Copyright (c) 2026 Infinitary Labs, Inc.): see it fail, ten timing runs or the project matrix, no retries, a changed test is never a flake, decision-only comments and stale-doc updates; project rules win.

## Unmodified files

`tests.md`, `mocking.md` and `LICENSE` are copied verbatim. `LICENSE-infinitary` is copied verbatim from the Infinitary repository.
