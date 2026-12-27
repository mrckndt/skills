# Source

Adapted from Matt Pocock's `diagnosing-bugs`.

- Repository: https://github.com/mattpocock/skills
- Commit: `688f28b1fffc493a91d0d92f4a41ec1a8a853194`
- Path: `skills/engineering/diagnosing-bugs`
- License: MIT (see `LICENSE`), Copyright (c) 2026 Matt Pocock

## Intentional deviations

- Reference the shared technical decision principles.
- For obvious causes, reproduce the symptom and confirm it with a focused check. Keep the full investigation for uncertain, intermittent or performance issues and for contradictory results.
- Keep 3-5 ranked hypotheses as the default, but allow fewer with an explanation rather than inventing alternatives to meet a quota.
- Diagnose in the selected checkout. A diagnosis request does not authorize a repair: remove probes, report the evidence and remaining uncertainty, then stop. Apply the repair checklist only when a fix was requested. When repairs are requested, select or resume the task checkout through the `worktree` skill before the first write; diagnosis alone creates no checkout.

## Unmodified files

`scripts/hitl-loop.template.sh` and `LICENSE` are unchanged from the local import (`3d7fc0e`).
