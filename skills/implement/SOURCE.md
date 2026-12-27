# Source

Adapted from Matt Pocock's `implement`.

- Repository: https://github.com/mattpocock/skills
- Commit: `1fffdf0c54d934d4cde43044cdf7477ec5284dfd`
- Path: `skills/engineering/implement`
- License: MIT (see `LICENSE`), Copyright (c) 2026 Matt Pocock

## Intentional deviations

- Reference the shared technical decision principles, including in delegated work.
- Make the skill model-invoked with a trigger-based description so agents can autoload it. Resolve `worktree`, `tdd` and `simplify-code` through the Skill tool.
- Resume the planning checkout and use supplied requests, plans, specs or tickets without requiring upstream's tracker setup.
- Follow OpenSpec's apply state, context and tasks when available. Track task completion separately from evidence that scenarios pass.
- Default to TDD at named or stated seams. Record evidence per check so a passing suite cannot hide an untested requirement.
- Replace the automatic `code-review` call with one `simplify-code` pass on this run's changes before final verification (`--no-simplify` skips it). Review and repair remain independent.
- Commit only permitted work on a feature branch. Keep planning artifacts separate and leave unrelated changes untouched.

## Unmodified files

Only the upstream `LICENSE` is copied verbatim.
