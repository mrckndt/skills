# Source

Adapted from Matt Pocock's `improve-codebase-architecture`.

- Repository: https://github.com/mattpocock/skills
- Commit: `c00d7366b32ef2322bdf338c32962d7599c189d9`
- Path: `skills/engineering/improve-codebase-architecture`
- License: MIT (see `LICENSE`), Copyright (c) 2026 Matt Pocock

## Intentional deviations

- Make the skill model-invoked with a trigger-based description, as with all skills in this collection.
- Call `brainstorming` instead of upstream `grilling`.
- Write the report to git-excluded `docs/reviews/` as a self-contained HTML page with inline CSS and SVG, a CSP tag and no scripts or CDN, instead of an OS temp file with Tailwind and Mermaid from CDNs.
- Apply `domain-modeling` and its `worktree` checkout rule before the first glossary or ADR write, and support `GLOSSARY-MAP.md`.
- Require the report before any interview and limit each session to one chosen candidate.
- Add shared technical decision principles, including in delegated exploration briefs, and harness-neutral fresh-context exploration.

## Unmodified files

`LICENSE` is copied from the upstream repository. `SKILL.md` and `HTML-REPORT.md` are adapted.
