---
name: fix-review
description: "Run a bounded review-fix-simplify loop using intent-review --handoff. Default fixes action: fix findings and pauses on action: ask; --yolo fixes new fix and non-removal ask findings unattended, leaving feature/component removals for human review."
argument-hint: "[--yolo] [--max-rounds <n>] [handoff path]"
disable-model-invocation: true
---

# Fix Review

Input: `$ARGUMENTS`

Run a bounded review-and-fix loop orchestrated by the main agent, with fresh read-only reviewer and fixer subagents, followed by one forward-only `simplify-code` pass.

## Modes & Arguments

- **Default (no flag):** follows the `no-mistakes` action model. Auto-fixes all `new` `action: fix` findings (any severity) plus open stated-intent gaps (`partial`/`not_met` goals linked to `trust: "stated"`, `unproven`/`failed` checks with `trust: "stated"`). Pauses and asks you on `action: ask` findings, `partial`/`not_met` `inferred` goals, `unproven`/`failed` `inferred` checks, `harmful` unrequested changes (deduped against `ask` findings only when both describe the same underlying change and proposed remedy), and any Critical/High `pre-existing` `ask`. Skips `action: ignore` and other `pre-existing` findings.
- **`--yolo`:** hands-off local mode. Attempts `new` `action: fix` and non-removal `action: ask` findings (plus `partial`/`not_met` goals and `unproven`/`failed` checks) without pausing, excludes unattended component/feature removals (both `harmful` unrequested changes and removal-remedy `ask` findings), and lists every `ask` judgment call and skipped removal candidate on the final card for your diff review.
- **`--max-rounds <n>`:** default `1`, hard cap `2`.
- **`[handoff path]`:** optional existing `intent-review --handoff` JSON file to skip the initial review.

## State (git-excluded scratch area)

Store loop artifacts under `scratch/fix-review/<slug>/` when `scratch/` exists, otherwise `tmp/fix-review/<slug>/`. Before the first write, if `git check-ignore -q <dir>/x` fails, append `<dir>/` to `git rev-parse --git-path info/exclude`. Never stage it and never use `docs/reviews/`.

- `round-0.json` - baseline review handoff (or copy of user-supplied handoff).
- `round-<n>.json` - cold post-fix re-review handoff for round `n` (`1..max_rounds`).
- `decisions.md` - short bullet list of accepted/skipped human exceptions (created only when you accept or skip an `ask`; never store approved fix instructions here).

## Process

1. **Preconditions.** Require a clean worktree on a dedicated feature branch. If `HEAD` is on the default branch, stop and ask for a feature branch. Resolve target, `<base>`, `<head>`, changed file paths, slug, and scratch directory.
   - **Handoff validation (apply to every round - supplied baseline, fresh baseline, and post-fix re-reviews - recomputing `<head>` and current branch paths after each fix):** validate JSON (`python3 -m json.tool` or `jq`) and check `schema_version == 2`, `dirty == false`, `base == resolved merge-base`, `head == git rev-parse HEAD` (full SHAs), unique non-empty `intent.goals[].id` with an exact 1-to-1 `drift.goals[].goal_id` mapping, valid `stated | inferred` `trust` on every goal and check (preserved across rounds), and `coverage.complete == true` with `coverage.reviewed_paths` covering every resolved branch path (plus every fix-round edited path on re-review). Retry once on malformed JSON or broken ID/trust links (stop without writing on failure); on `dirty == true` or `base`/`head` mismatch on a fresh or post-fix round, stop and report (or keep that round's fixes unverified and park); treat partial coverage separately (for a baseline, re-run or stop; for a post-fix round, keep fixes unverified and retry or park).
2. **Baseline review (`round-0.json`).** If a handoff path was passed, run the handoff validation above (on stale/dirty/partial handoff, stop and report it, or re-run the baseline review). Otherwise run a cold baseline review subagent following `intent-review review --handoff` (pass `<skill-dir>/../intent-review/SKILL.md`, `references/review.md`, `references/handoff.md`, plus the resolved `<base>`, `<head>`, changed file paths, and any user request or user-named/confirmed plan path from this session labeled as user-named so stated goals aren't demoted to `inferred`; never label auto-discovered plans as user-named), and run the handoff validation above. Save `round-0.json`.
3. **Select (round `n`).** From the latest handoff (joining `drift.goals[].goal_id` to `intent.goals[].id` for `trust`, and skipping any item marked `settled: true` or already accepted/skipped in `decisions.md`):
   - **Default:**
     - Auto-select `new` findings with `action: fix` (treat missing/unclear `action` as `ask`) plus unsettled `partial`/`not_met` `stated` goals and unsettled `unproven`/`failed` `stated` plan checks.
     - Collect open `ask` items (`new` `action: ask` findings, unsettled `partial`/`not_met` `inferred` goals, unsettled `unproven`/`failed` `inferred` plan checks, unsettled `harmful` unrequested changes that do not duplicate an existing `ask` finding for the same underlying change and proposed remedy, and Critical/High `pre-existing` `ask`).
     - If any `ask` items are open, present them *before* fixing and ask how to resolve each (fix with instructions, accept as intentional, or skip). Append only **accepted or skipped** decisions to `decisions.md` (so approved fixes are always re-verified on re-review), add user-approved fixes with their instructions to this round's selected items, and before dispatch prune any auto-selected finding/goal/check repair that would contradict or undo a settled human decision (keep independent repairs; ask if the conflict is unclear; never count pruned repairs as fixed).
   - **`--yolo`:** select `new` findings with `action: fix` or `action: ask` (excluding findings whose recommended remedy is removing a component or feature), plus unsettled `partial`/`not_met` goals and unsettled `unproven`/`failed` checks; never auto-remove `harmful` unrequested changes or removal-remedy `ask` findings, and list them plus any Critical/High `pre-existing` `ask` items on the card for human review.
   - If nothing is selected to fix, go to step 6 if all Default-mode `ask` items were settled or explicitly skipped (or in `--yolo`); otherwise skip step 6 and print the card parked on `ask`.
4. **Fix (fresh fixer subagent).** Give the fixer ONLY the selected findings/intent items, the resolved `<branch>`, `<base>..<head>`, and changed file paths, the intent (`goals`, `out_of_scope`, `rules_and_limits`, `checks`), and any approved fix instructions from this round plus relevant accepted exceptions from `decisions.md` (not the reviewer's full reasoning).
   ```text
   Role: fixer. Fix the selected findings on the current branch. Never push, merge, or rewrite history.
   Mode: <default | yolo>
   Target: <branch>, <base>..<head>; changed files: <paths>
   Selected items: <findings and open intent items>
   Intent: <goals with id and trust, out_of_scope, rules_and_limits, checks with trust>
   Human instructions: <approved fix instructions for this round and relevant accepted exceptions from decisions.md, or NONE>

   Rules:
   - For each finding, state the violated invariant and enumerate every sibling site in the changed area; close the class in one round with the smallest fix or one shared boundary.
   - Removal-first: when an unrequired fallback, alias, or dead branch causes a defect, remove it instead of hardening it. In yolo mode, never remove a feature or component unattended (list it as blocked for human review instead).
   - Stay inside intent, out_of_scope, and rules_and_limits. Never delete tests, weaken assertions, or remove guards unless a stated goal or human instruction requires it.
   - Run focused verification for the changed area (do not run the full repository suite).
   - Commit only this round's fix changes on the current branch with a clear message. Never stage scratch/ or tmp/, and leave no uncommitted or non-ignored untracked files after committing. Report fixed items, changed files, test commands/results, and anything blocked.
   ```
5. **Cold re-review (`round-<n>.json`).** Recompute `<head>` and current branch paths after step 4, then spawn a fresh read-only reviewer subagent (passing `<skill-dir>/../intent-review/SKILL.md`, `references/review.md`, and `references/handoff.md`). Pass the resolved `<base>`, `<prev-head>`, `<head>`, all current branch paths, and this round's edited paths explicitly so it skips initial `git` discovery (if a revert made `<base>..<head>` empty while `<prev-head>..<head>` is non-empty, note that explicitly so the reviewer inspects the fix diff and judges intent against the final branch state). It must never read `scratch/fix-review/`, `tmp/fix-review/`, prior handoffs, or `docs/reviews/`.
   ```text
   Role: independent reviewer. Read-only: change no files, git state, or branches.
   Target: <target, base..head>; changed files: <all current branch paths>
   Scope: the branch diff (<base>..<head>), with deep coverage of the fix diff (<prev-head>..<head>), these edited files, and their sibling sites: <edited paths>
   Intent: <sources, goals with id and trust, out_of_scope, rules_and_limits, checks with trust>
   Accepted exceptions (do not re-raise): <decisions.md bullets, or NONE>

   Rules:
   - Do not read scratch/fix-review/, tmp/fix-review/, docs/reviews/, or any prior handoff.
   - Follow intent-review review --handoff and emit one valid JSON object on stdout (progress on stderr).
   - List every changed file you read or covered via `--stat`/headers in coverage.reviewed_paths; for every file edited, deleted, or reverted in this fix round (including lockfiles or generated files), inspect the fix diff / relevant changed entries and include its path in coverage.reviewed_paths rather than relying on `--stat` or headers alone.
   - Revert-over-patch: if a defect lives in over-engineered code a prior fix round introduced beyond what the issue needed, emit one action: ask finding recommending reverting that fix to the minimal fix instead of piling another patch on top.
   ```
   Run the handoff validation from step 1 and save `round-<n>.json`.
   - **Positive coverage check:** confirm every file edited, deleted, or reverted in step 4 appears in `coverage.reviewed_paths` and its finding is no longer reported. Silence without coverage never clears a fix; if any fix-round edited path is uncovered, keep those fixes unverified (re-check if rounds remain, otherwise warn and park as `Uncovered fix`, never `Clean`).
   - **Stop / continue:**
     - Stop the defect loop when no blocking or open `ask` items remain, when a fix made no changes (after one retry while rounds remain), when the same findings repeat without progress, or when `n == max_rounds`.
     - If stopping with open `ask` items remaining in Default mode (for example at `n == max_rounds`), skip step 6 and print the card parked on `ask` unless the user settles or explicitly skips all remaining `ask` items with no further fixes needed.
     - Otherwise continue to round `n + 1` at step 3.
6. **Simplify pass (forward-only, once).** Run `<skill-dir>/../simplify-code/SKILL.md` once on `<base>..HEAD` (in a fresh subagent or directly; skip as a no-op if `<base>..HEAD` is empty) only after the defect loop finishes cleanly with all Default-mode `ask` items settled or explicitly skipped (or at the end of `--yolo`). Do not loop back into defect review afterward. Commit any cleanup separately. In `--yolo`, apply refactor-only cleanups directly and list any feature/component removal candidates as notes on the card instead of deleting them.
7. **Print the card.** Output one compact summary card (never dump raw JSON; if any round's `notes` reports `"isolation degraded"`, add a `Notes: isolation degraded` line):
   ```text
   Fix Review (<default | yolo>) - <rounds>/<max_rounds> rounds - <status: Clean | Parked on ask | Budget exhausted | Uncovered fix>
   Fixed: <count> findings, <count> intent items
   Skipped: <count> human-skipped (<short list, or 0>)
   Remaining: <count> open, <count> ask (<short list of ask decisions waiting, or judgment calls, skipped removal candidates & Critical/High pre-existing ask items in --yolo>)
   Simplify: <applied count> applied, <asked/noted count> noted
   Tests: <focused commands & results>
   Artifacts: <scratch dir>
   ```

## Safety

- Dedicated feature branch only; never commit on the default branch.
- Never push, open a PR, merge, rewrite history, or touch remotes.
- Never auto-approve a finding, lower its severity, or silently drop it. A clean round is not a merge approval.
- Never stage or commit files under `scratch/fix-review/` or `tmp/fix-review/`.
