# Source

- Repository: https://github.com/mattpocock/skills
- Commit: `1fffdf0c54d934d4cde43044cdf7477ec5284dfd`
- Path: `skills/engineering/implement`
- License: MIT (see `LICENSE`), Copyright (c) 2026 Matt Pocock
- `agents/openai.yaml` (Codex UI metadata) not copied.

## Changes

`SKILL.md`:

- Ticket references: fetched with `gh` or `glab` when available (upstream: "from the issue tracker", configured by
  `setup-matt-pocock-skills`, which is not ported); ask if it can't be fetched.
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
