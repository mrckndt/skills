# Source

- Repository: https://github.com/mattpocock/skills
- Commit: `1fffdf0c54d934d4cde43044cdf7477ec5284dfd`
- Path: `skills/engineering/implement`
- License: MIT (see `LICENSE`), Copyright (c) 2026 Matt Pocock
- `agents/openai.yaml` (Codex UI metadata) not copied.

## Changes

`SKILL.md`:

- Removed the ticket-reference paragraph ("If the user passes a ticket reference, fetch it (and its spec, if any) from
  the issue tracker ..."). Upstream's issue tracker is the `docs/agents/issue-tracker.md` written by
  `setup-matt-pocock-skills` (GitHub, GitLab, local `.scratch/` markdown, or a freeform workflow), which is not ported.
  Tickets can still be passed as text or a file path, like a spec.
- New paragraph: OpenSpec change folders (`openspec instructions apply --change <id> --json` when the CLI exists,
  else read the change files; stop if it reports blocked or all done; tick task checkboxes as each task is done;
  `/openspec-archive-change` warns about open boxes and asks before archiving).
- New line: note the current commit before starting (after committing an uncommitted OpenSpec change folder, when
  working from one).
- "at pre-agreed seams" became "at the seams the spec or plan names, or else the seams you state (see `tdd`)",
  matching the `tdd` edit.
- `code-review` call: passes the noted commit as fixed point and the spec or plan (path, or text if it exists only in
  the conversation), so it doesn't stop to ask; names the plugin form `skills:code-review` so Claude Code doesn't pick
  a built-in `code-review` skill.
- Deliberate local behavior: applies the review's fixes once before committing ("Commit any fixes on top"). Upstream
  documentation describes no fix action after review. This repo keeps the single fix pass; it is not a loop.
