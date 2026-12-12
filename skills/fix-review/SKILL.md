---
name: fix-review
description: "Run one bounded review-and-fix round from an intent-review handoff. Balanced mode fixes mechanical findings and pauses on intent-sensitive ones; --auto or --yolo attempts them unattended without merging. Use when the user wants to fix review findings, continue a review loop, or run an unattended fix round."
argument-hint: "[--auto | --yolo] [--max-rounds <n>] [handoff path]"
disable-model-invocation: true
---

# Fix Review

Input: `$ARGUMENTS`

Read [references/loop.md](references/loop.md) before starting. It owns the ledger, status transitions, reviewer and fixer prompts, stop conditions and the round card.

## Parse

- `--auto` or `--yolo`: unattended mode. They are aliases.
- `--max-rounds <n>`: default 2, hard cap 3.
- A path to an existing handoff JSON. Without it, run the review first.

Balanced is the default. It fixes mechanical findings and pauses on `ask`. Unattended attempts `ask` when the remedy is local and reversible, and leaves the rest as notes.

## Process

1. **Resolve.** Get the repo root, target and slug. Use `scratch/fix-review/<slug>/` when `scratch/` exists, otherwise `tmp/fix-review/<slug>/`. Add that directory to the target repo's local git exclude (`git rev-parse --git-path info/exclude`) before the first write. Never use `docs/reviews/`.
2. **Review and validate.** If no handoff is supplied, spawn a fresh subagent that follows `intent-review review --handoff` for the target. Give it `../intent-review/SKILL.md`, `../intent-review/references/review.md` and `../intent-review/references/handoff.md`. It must not read the ledger, a prior handoff or `docs/reviews/`. Parse the handoff with a JSON parser and validate `schema_version`, required finding and unrequested-change fields, and `coverage` arrays before touching the ledger (retry once on malformed subagent output; stop on failure).
3. **Initialize or load the ledger.** On round 1, write the validated handoff and initialize `action: fix` findings as `open`, `action: ask` findings as `needs_human`, and `action: ignore` findings as `ignored`. Initialize a met goal or verified check as `verified`; a partial or unmet goal, unproven or failed check, and harmful unrequested change as `open`; a beneficial or neutral unrequested change as `ignored`. On later rounds, compare by stable ID and update statuses.
4. **Select.** Balanced: open `action: fix` findings across all severities (including Critical and High), plus open partial or unmet goals, harmful unrequested changes and unproven or failed checks; keep `action: ask` findings as `needs_human` and skip `action: ignore`. In unattended mode, also attempt `action: ask` when the remedy is local and reversible.
5. **Fix.** Spawn a fixer subagent with the selected findings and intent items, the intent contract, out-of-scope, footprint and ledger history. Require invariant-complete fixes, removal-first edits, focused verification and no scope expansion. The fixer must not run the full repository suite.
6. **Re-review.** Spawn a fresh reviewer subagent (with `../intent-review/SKILL.md`, `../intent-review/references/review.md` and `../intent-review/references/handoff.md`) on the fix diff plus every file named by a selected finding or intent item and its sibling sites. It must not read the ledger, the prior handoff or `docs/reviews/`. Validate the returned handoff JSON before updating the ledger.
7. **Compare.** Update statuses from `coverage.reviewed_paths` and `coverage.reviewed_symbols`, and from the new handoff. A finding or harmful unrequested change clears only when the new review covers its location and no longer reports it, or the user explicitly approves it. A goal or check clears only when the new handoff marks it met or verified, or the user approves it. Silence without coverage does not clear anything.
8. **Card and stop.** Print the round card. Stop on no open `action: fix` findings, no `needs_human` items and no open intent items; no new fixes; the round cap; the same finding or intent-item set twice; or remaining `needs_human` (`ask`) items in balanced mode.

## Safety

- Start from a clean worktree or a dedicated branch. If HEAD is the default branch, stop and ask for a feature branch; do not commit there.
- Do not commit unrelated changes or the ledger and handoff files.
- Never push, open a PR, merge, rewrite history or touch the remote.
- Never remove a feature, change auth, permissions, data, dependencies or configuration, or act outside `out_of_scope`.
- Never approve a finding, lower its severity or drop it.
- Unattended mode marks every attempted `ask` as `needs_human`.
- If a fix produces no changes, retry while rounds remain, then park.

## Output

One short round card, not the full review and not the ledger. Include round, finding counts, open goal, check and unrequested-change counts, asks, stop state and the next action. Point to the ledger path.

The human report is owned by `intent-review`; this skill never edits it.
