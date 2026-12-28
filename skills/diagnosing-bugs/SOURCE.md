# Source

Adapted from Matt Pocock's `diagnosing-bugs`.

- Repository: https://github.com/mattpocock/skills
- Commit: `688f28b1fffc493a91d0d92f4a41ec1a8a853194`
- Path: `skills/engineering/diagnosing-bugs`
- License: MIT (see `LICENSE`), Copyright (c) 2026 Matt Pocock

## Intentional deviations

- Reference the shared technical decision principles.
- Default to a short path for obvious causes: reproduce the symptom and confirm it with a focused check, then add a failing regression test, apply the smallest fix and rerun both checks. Keep the full investigation for uncertain, intermittent or performance issues and for contradictory results; `--full` skips the short path.
- Standalone checkout selection: select or resume the task checkout through the `worktree` skill before the first write. Reuse a matching checkout or existing branch before creating a new one.
- Add `Embedded repair` for calls from another skill: it follows caller checkout, rules, gates and redaction, works unattended with `blocked` returns, allows brief-authorized static proof only when no runtime loop exists, leaves verified edits uncommitted, and returns structured fields in place of the Phase 7 line. Standalone behavior is unchanged.
- End the final response with one `simplify-code` recommendation line (`Recommended`, `Optional` or `Not needed`) for the repair diff, with a one-sentence reason and the marker `(ignore if model-invoked by another skill)`, so user-invoked runs get the advice and model-invoked callers can ignore it.

## Unmodified files

`scripts/hitl-loop.template.sh` and `LICENSE` are unchanged from the local import (`3d7fc0e`).
