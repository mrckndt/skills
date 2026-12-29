# Source

Adapted from Matt Pocock's `code-review`.

- Repository: https://github.com/mattpocock/skills
- Commit: `1fffdf0c54d934d4cde43044cdf7477ec5284dfd`
- Path: `skills/engineering/code-review`
- License: MIT (see `LICENSE`), Copyright (c) 2026 Matt Pocock

## Intentional deviations

- Reference the shared technical decision principles.
- Make the skill model-invoked with a trigger-based description and argument hint; `implement`, `intent-review-fix` and `field-test-fix` call it through the Skill tool.
- When invoked standalone for edits, resolve the target to a local branch and full commit, select or resume a task checkout through the `worktree` skill before the first edit, require a clean target checkout unless the user accepts existing uncommitted changes there, and verify the expected branch, commit and clean state. Use the caller's checkout when called by another skill and skip checkout selection for `--report`. Address the checkout through the shared Checkout scope and `run_in_checkout.py` with absolute paths, keeping session cwd unchanged.
- Use only the standards portion of upstream review, rewritten as a behavior-preserving cleanup and standards pass. `intent-review` checks the change against the spec and shares the maintainability criteria.
- Move the repo-standards override rules and twelve-smell Fowler baseline into local references, and apply only improvements with a concrete maintenance benefit. A smell alone never justifies an edit. `--report` keeps the pass read-only.
- Limit automatic cleanup to the caller's implementation or repair diff so consecutive runs do not rework the whole branch. The caller owns commits and final verification.
- Resolve standalone targets through the shared `intent-review/references/target.md` reference. Report structural remedies that change an interface or seam, or need edits outside the target, as skipped candidates pointing to `improve-codebase-architecture` or `to-plan`.
- Apply the same human-review rules as repairs. Never pause for approval: list protected changes and feature or component removals under `Needs approval` and continue; keep `Asked` for questions actually put to the user. Explicit permission is still required before removal.
- Add a local output format and safety rules for applied, asked, needs-approval and skipped items.

## Unmodified files

Only the upstream `LICENSE` is copied verbatim. `references/criteria.md` and `references/smells.md` adapt the upstream instructions.
