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
- Removed spec source 1 ("Issue references in the commit messages ..., fetched via the workflow in the tracker doc").
  Upstream's tracker doc is the `docs/agents/issue-tracker.md` written by `setup-matt-pocock-skills` (GitHub, GitLab,
  local `.scratch/` markdown, or a freeform workflow), which is not ported.
- Spec sources: a spec passed by the user or a calling skill (path, plan, OpenSpec change folder, or text) now comes
  first, before the numbered search; the former item 2 ("A path the user passed as an argument") was folded into it,
  so later items are renumbered (with source 1 also removed, upstream items 3 and 4 are now 1 and 2). Reason:
  `implement` passes the spec or plan, and a spec found by searching must not override it.
- Spec file search: also looks for a matching OpenSpec change folder `openspec/changes/<id>/`.
