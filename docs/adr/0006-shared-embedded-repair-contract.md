# `diagnosing-bugs` owns the embedded repair method

Updates the standalone worktree selection in [0004](0004-reviewable-workflows.md) for calls from another skill. Retains [0005](0005-field-test-and-fix.md): field testing's reproduction gates, self-contained protection rules, status vocabulary and fresh-context verification.

## Decision

`diagnosing-bugs` has one wrapper-neutral `Embedded repair` section that both `fix-review` and `field-test-and-fix` invoke through the Skill tool. It uses the caller's checkout, branch, expected HEAD, authorized scope, rules, holds and decisions in place; never calls `worktree`, asks the user, runs HITL loops, authors commits or prints the standalone cleanup line; cleans probes and restores unverified edits from a scratch patch; and returns structured evidence and reproduction fields. Caller reproduction and protection gates always override it.

A caller brief may explicitly authorize static proof only when an item has no executable runtime loop (`not applicable`). `field-test-and-fix` never authorizes that fallback; `fix-review` uses it for eligible non-runtime repairs with `fix-review`'s existing proof forms. A missing test seam alone is never static fallback.

In `fix-review`, one fresh fixer per round remains isolated from reviewer reasoning and calls `diagnosing-bugs` one selected defect or same-cause cluster at a time without committing. The main session checks branch, HEAD, scope, tests and cleanup between clusters and commits verified repair files, then keeps the single `simplify-code` pass, recheck of all repairs, cold whole-branch review, validation and round budget. Source of Truth and standalone doc-mismatch remedies follow `fix-review`'s Normal ask and `--yolo` hold rules; README/user-doc edits in a fixer brief require an intent anchor and exact authorization.

## Considered Options

- **Put the shared contract in a separate reference file.** Rejected: every embedded call would need an extra reference read that weaker models can skip, while `SKILL.md` already loads.
- **Run dependent repairs in `fix-review`'s main session like `field-test-and-fix`.** Rejected: `fix-review` requires fresh reviewer/fixer isolation.
- **Require reproduction for every `fix-review` repair.** Rejected: it would drop valid static docs and test-integrity repairs that have independent source or counterexample proof.
