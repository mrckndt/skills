# Source

Original local skill incorporating the repo-standards override rules and twelve-smell Fowler baseline from Matt Pocock's `code-review`.

- Repository: https://github.com/mattpocock/skills
- Commit: `1fffdf0c54d934d4cde43044cdf7477ec5284dfd`
- Path: `skills/engineering/code-review`
- License: MIT (see `LICENSE`), Copyright (c) 2026 Matt Pocock
- `agents/openai.yaml` (Codex UI metadata) not copied.

## Intentional deviations

- Reference the shared technical decision principles.
- Use only the standards part of upstream review. `intent-review` checks the change against the spec and shares the read-only maintainability criteria.
- Check all twelve smells, but apply only behavior-preserving improvements with a concrete maintenance benefit. A smell alone never justifies an edit. `--report` keeps the pass read-only.
- Limit automatic cleanup to the caller's implementation or repair diff so consecutive runs do not rework the whole branch. The caller owns commits and final verification.
- Apply the same human-review rules as repairs. Protected changes and feature or component removals require explicit permission.

## Unmodified files

Only the upstream `LICENSE` is copied verbatim. The criteria and smell references adapt the upstream instructions.
