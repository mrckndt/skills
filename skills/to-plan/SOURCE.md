# Source

Adapted from Matt Pocock's `to-spec`.

- Repository: https://github.com/mattpocock/skills
- Commit: `26fa27ad68141638ee4bc87a99b37dbca79a13da`
- Path: `skills/engineering/to-spec`
- License: MIT (see `LICENSE`), Copyright (c) 2026 Matt Pocock
- Local rename: this skill is `to-plan` instead of upstream `to-spec`.

## Intentional deviations

- Rename the skill and update `name`, `description` and `argument-hint`; make it model-invoked so agents can autoload it.
- Reference the shared technical decision principles.
- Resolve `worktree` and `codebase-design` through the Skill tool. Select or resume the task checkout before writing, with `worktree` handling the slug, known branch, plan inputs and edited docs. Check inputs in the session and task checkouts, keep plan Markdown and OpenSpec outputs under the task checkout, and address the checkout through the shared Checkout scope and `run_in_checkout.py` with absolute paths, keeping session cwd unchanged. Return a checkout-relative plan path for `implement` and absolute Markdown and HTML chat links.
- Keep one plan in the task checkout instead of publishing an issue. An active OpenSpec change is already the plan; follow native OpenSpec artifacts and scenario IDs, and make optional HTML a read-only self-contained view.
- Use observable goals and linked checks instead of an exhaustive user-story list so implementation and review can track the same outcomes.
- Reuse agreed test seams. When the choice affects coverage and remains unresolved, use `codebase-design` to explain options and record it as an open question rather than restarting the interview.
- Add local Markdown and HTML plan templates and local OpenSpec guidance.

## Unmodified files

Only the upstream `LICENSE` is copied verbatim.
