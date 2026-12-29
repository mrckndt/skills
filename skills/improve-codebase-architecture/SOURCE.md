# Source

Adapted from Matt Pocock's `improve-codebase-architecture`.

- Repository: https://github.com/mattpocock/skills
- Commit: `558baad362af1352fb24c7998d758ba15ed8d581`
- Path: `skills/engineering/improve-codebase-architecture`
- License: MIT (see `LICENSE`), Copyright (c) 2026 Matt Pocock

## Intentional deviations

- Make the skill model-invoked with a trigger-based description and argument hint, as with all skills in this collection.
- Call `brainstorming` instead of upstream `grilling`.
- Write the report to git-excluded `docs/reviews/` as a self-contained HTML page with inline CSS and SVG, a CSP tag and no scripts or CDN, instead of an OS temp file with Tailwind and Mermaid from CDNs. Upstream's Mermaid `securityLevel` change does not apply because the local report has no Mermaid.
- Apply `domain-modeling` and its `worktree` checkout rule before the first glossary or ADR write, and support `GLOSSARY-MAP.md`. Address the active checkout through the shared Checkout scope and `run_in_checkout.py` with absolute paths, keeping session cwd unchanged; give delegated exploration and later repo-reading subagents `<checkout>` and the Checkout scope brief line.
- Require the report before any interview and limit each session to one chosen candidate.
- Add shared technical decision principles, including in delegated exploration briefs, and harness-neutral fresh-context exploration.
- State the read-only safety boundary: never change code, tracked files, the git index, branches or remotes, and never commit, push or merge; writes are limited to the HTML report, a permitted local git exclude entry, and (through `domain-modeling`) glossary or ADR docs.

## Unmodified files

`LICENSE` is copied from the upstream repository. `SKILL.md` and `HTML-REPORT.md` are adapted.
