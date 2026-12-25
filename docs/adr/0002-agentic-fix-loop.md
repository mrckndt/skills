# Machine handoff, lean fix loop, decoupled build, folded cleanup

> Updated by [0004](0004-reviewable-workflows.md). The v3 handoff and scoped cleanup before final verification replace the original repair sequence.

`intent-review` stays the single read-only review brain (with `disable-model-invocation: true` to keep baseline context load at zero) and gains a compact `--handoff` JSON mode. A single-file `fix-review` skill orchestrates a bounded review-and-fix loop using fresh reviewer and fixer subagents, per-round JSON files plus `decisions.md` in a git-excluded scratch folder, and one forward-only `simplify-code` pass at the end. `implement` is decoupled from review so every SDLC stage stays optional and pluggable, and `code-review` is removed after porting its repo-standards override rules and twelve Fowler smells into `simplify-code`.

## Considered Options

- **A second review skill sharing the methodology.** Rejected: two copies of the review playbook would drift, and the reviewer must stay independent and read-only.
- **A loop inside `intent-review`.** Rejected: the review must not own fixes, state, or convergence rules.
- **A full six-status `ledger.json` state machine in prompt prose.** Rejected: porting daemon-grade SQLite state transitions into markdown bloated the skill (~450 lines) and repeatedly produced state-machine bugs during review. Per-round handoffs, `decisions.md`, and positive `reviewed_paths` coverage keep the guarantees with a fraction of the complexity.
- **Keeping `code-review` alongside `intent-review`, `bug-review`, and `simplify-code`.** Rejected: `code-review`'s Spec axis overlapped `intent-review` while its Standards/smells axis belonged in `simplify-code`. Folding standards + smells into `simplify-code` and decoupling `implement` removes overlap.

## Consequences

- The human report keeps its existing caps; `--handoff` carries every verified finding.
- `fix-review` has two clear modes: **Default** (pure `no-mistakes` action model: auto-fixes `action: fix` and stated-goal/check gaps, pauses on `action: ask`, inferred-goal/check gaps, harmful unrequested changes, and Critical/High pre-existing hazards) and **`--yolo`** (hands-off local mode attempting `new` `fix` and non-removal `ask` findings plus open goal/check gaps, leaving feature/component removals for human review and never pushing or merging), capped at 1 round by default (2 max).
- Cold re-reviews receive settled human decisions (`decisions.md`) and the revert-over-patch rule, and never read `scratch/fix-review/`, `tmp/fix-review/`, prior handoffs, or `docs/reviews/`.
- A fix clears only when the cold re-review covers its edited file in `coverage.reviewed_paths` and no longer reports it.
- `simplify-code` runs automatically once at the end of `fix-review` (forward-only, never re-entering the defect loop) and remains callable standalone.
