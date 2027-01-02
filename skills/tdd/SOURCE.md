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
- Add `defaults.md` with test, comment and stale-document defaults for builders and fixers, adapted from Infinitary (https://github.com/infinitary-labs/infinitary-apps at `3cf95ba1d2099cdc22649c752d497d16dbd1cba9`, MIT (see `LICENSE-infinitary`), Copyright (c) 2026 Infinitary Labs, Inc.); project rules win:
  - Tests: see it fail, ten timing runs with no retries and a changed test is never a flake from `resources/runbooks/testing/crew.md`; the tests-that-cannot-fail, bug-report-first and intermittent-failure wording from `docs/delivery-rigor.md` ("The default rule on tests"). The project matrix option is this repo's.
  - Decision-only comments: `resources/runbooks/care/review.md`.
  - Stale-document updates: `resources/runbooks/care/default.json`.

## Unmodified files

`tests.md`, `mocking.md` and `LICENSE` are copied verbatim. `LICENSE-infinitary` is copied verbatim from the Infinitary repository.
