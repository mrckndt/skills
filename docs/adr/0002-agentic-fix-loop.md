# Machine handoff, one-round fixer, orchestrator-owned loop

`intent-review` stays the read-only review brain, but review findings now leave it as a versioned JSON handoff instead of only as prose. A separate short `fix-review` skill runs one bounded fix round and the main agent orchestrates the loop, with the round ledger in the repository's scratch area; `simplify-code` is a separate, non-blocking cleanup pass. We chose this over a second review skill or a loop inside `intent-review` because the hard part is the intent and verification methodology, and duplicating it would let the two copies drift.

## Considered Options

- **A second review skill sharing the methodology.** Rejected: two copies of the review playbook would drift, and the reviewer must stay independent and read-only.
- **A loop inside `intent-review`.** Rejected: the review must not own fixes, state or convergence rules.
- **A human report only, with no handoff.** Rejected: an agent would have to re-parse prose and could not track fixed, open and new findings across rounds.
- **A single heavy loop skill.** Rejected: excessive procedure and heavy verification pipelines cause efficiency regressions, and the repo's ported skills are deliberately short.

## Consequences

- The human report keeps its existing caps; the handoff carries every verified finding.
- The main agent is the orchestrator. The reviewer never reads the ledger or a prior handoff.
- `fix-review` has a balanced default and an unattended `--auto`/`--yolo` mode, capped at three rounds.
- A finding clears only on positive coverage or an explicit human decision; silence does not clear it.
