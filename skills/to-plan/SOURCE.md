# Source

Original local skill incorporating parts of Matt Pocock's `to-spec`: synthesis without a new interview, glossary and ADR guidance, test seam selection and prior art for tests.

- Repository: https://github.com/mattpocock/skills
- Commit: `26fa27ad68141638ee4bc87a99b37dbca79a13da`
- Path: `skills/engineering/to-spec`
- License: MIT (see `LICENSE`), Copyright (c) 2026 Matt Pocock

## Intentional deviations

- Reference the shared technical decision principles.
- Make the skill model-invoked with a trigger-based description so agents can autoload it. Resolve `worktree` and `codebase-design` through the Skill tool.
- Keep one plan in the task checkout instead of publishing an issue. An active OpenSpec change is already the plan; optional HTML is a read-only view.
- Use observable goals and linked checks instead of an exhaustive user-story list so implementation and review can track the same outcomes.
- Reuse agreed test seams. When the choice affects coverage and remains unresolved, record it as an open question rather than restarting the interview.

## Unmodified files

Only the upstream `LICENSE` is copied verbatim. The Markdown and HTML templates and OpenSpec guidance are local.
