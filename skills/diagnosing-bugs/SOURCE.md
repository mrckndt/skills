# Source

Adapted from Matt Pocock's `diagnosing-bugs`.

- Repository: https://github.com/mattpocock/skills
- Commit: `688f28b1fffc493a91d0d92f4a41ec1a8a853194`
- Path: `skills/engineering/diagnosing-bugs`
- License: MIT (see `LICENSE`), Copyright (c) 2026 Matt Pocock

## Intentional deviations

- Reference the shared technical decision principles.
- Parse `$ARGUMENTS` and add `argument-hint`. `--full` skips the default short path.
- Default to a short path for obvious causes: build a focused check that goes red on the exact symptom and confirms the cause, add a failing regression test at a correct seam (or record the missing seam per Phase 5), apply the smallest fix and confirm green. Escalate to the full investigation for uncertain, intermittent or performance issues, missed or contradicted symptoms, or a still-red first fix (restoring the original failing baseline first).
- Standalone checkout selection: select or resume the task checkout through the `worktree` skill before the first write. Reuse a matching checkout or existing branch before creating a new one. Address the checkout through the shared Checkout scope and `run_in_checkout.py` with absolute paths, keeping session cwd unchanged.
- Add `Embedded repair` for calls from another skill: it uses the caller's checkout through the Checkout scope brief line and `run_in_checkout.py`, plus the caller's rules, gates and redaction, works unattended with `blocked` returns, allows brief-authorized static proof only when no runtime loop exists, leaves verified edits uncommitted, and returns structured fields in place of the Phase 7 line. Embedded calls replace the standalone rules with this section; standalone runs keep the rules below.
- Add Phase 7: end standalone responses with one `simplify-code` recommendation line (`Recommended`, `Optional` or `Not needed`) for the repair diff, with a one-sentence reason and the marker `(ignore if model-invoked by another skill)`.

## Unmodified files

`scripts/hitl-loop.template.sh` and `LICENSE` are unchanged from the local import (`3d7fc0e`).
