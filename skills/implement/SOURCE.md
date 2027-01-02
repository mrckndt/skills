# Source

Adapted from Matt Pocock's `implement`.

- Repository: https://github.com/mattpocock/skills
- Commit: `558baad362af1352fb24c7998d758ba15ed8d581`
- Path: `skills/engineering/implement`
- License: MIT (see `LICENSE`), Copyright (c) 2026 Matt Pocock

## Intentional deviations

- Reference the shared technical decision principles, including in delegated work.
- Make the skill model-invoked with a trigger-based description and argument hint so agents can autoload it. Resolve `worktree`, `tdd` and `simplify-code` through the Skill tool.
- Select or resume the task checkout, passing a known branch and plan or input paths resolved by `worktree`, and use supplied requests, plans, specs or tickets without requiring upstream's tracker setup. Use the shared Checkout scope; commit the task plan and other planning docs with the work, and report the checkout path, branch, full HEAD commit and verification result.
- Follow OpenSpec's apply state, context and tasks when available (in local `references/openspec-inputs.md`). Track task completion separately from evidence that scenarios pass.
- Call `tdd` before changing behaviour at named or stated seams.
- Replace the automatic `code-review` call with one `simplify-code` pass on this run's changes before final verification (`--no-simplify` skips it). Review and repair remain independent.
- Extend Step 5 to account for stated requirements, plan goals/checks and OpenSpec scenarios with observed evidence or explicit gap reasons, stopping before commit on failing required checks or regressions while permitting legitimate partial commits.
- Follow the shared `tdd` test and comment defaults, and after the commit write a compact builder evidence record (the `intent-review-fix` evidence v1 format) to a confirmed git-ignored folder, reporting its path or the omission.

## Unmodified files

Only the upstream `LICENSE` is copied verbatim.
