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
- Added OpenSpec change folder support (`openspec instructions apply --change <id> --json` when the CLI exists, else
  read the change files; commit an uncommitted OpenSpec folder first; stop if it reports blocked or all done; tick task
  checkboxes as each task is done).
- "at pre-agreed seams" became "at the seams the spec or plan names, or else the seams you state (see `tdd`)",
  matching the `tdd` edit.
- Removed the trailing `code-review` call ("Then call the Skill tool with \"code-review\" to review the work. Commit
  any fixes on top."). Review, fixing, and cleanup are decoupled into optional skills (`intent-review`, `bug-review`,
  `fix-review`, `simplify-code`) so implementation stays single-purpose and pluggable.
