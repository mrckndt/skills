# Source

- Repository: https://github.com/mattpocock/skills
- Commit: `1fffdf0c54d934d4cde43044cdf7477ec5284dfd`
- Path: `skills/engineering/code-review`
- License: MIT (see `LICENSE`), Copyright (c) 2026 Matt Pocock
- `agents/openai.yaml` (Codex UI metadata) not copied.

## Changes

`SKILL.md`:

- Removed the line "The issue tracker should have been provided to you. If not, tell the user to run
  `/setup-matt-pocock-skills`." (setup skill not ported).
- Spec source 1: issue references fetched with `gh` or `glab` when available, otherwise skipped (upstream: "via the
  workflow in the tracker doc").
- Spec sources: a spec passed by the user or a calling skill (path, plan, OpenSpec change folder, or text) now comes
  first, before the numbered search; the former item 2 ("A path the user passed as an argument") was folded into it,
  so later items are renumbered. Reason: `implement` passes the spec or plan and must not be overridden by issue refs.
- Spec file search: also looks for a matching OpenSpec change folder `openspec/changes/<id>/`.
