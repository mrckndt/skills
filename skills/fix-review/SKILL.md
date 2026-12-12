---
name: fix-review
description: "Run a bounded review-fix-simplify loop using intent-review --handoff. Default fixes action: fix findings and pauses on action: ask; --yolo fixes both unattended on the local feature branch."
argument-hint: "[--yolo] [--max-rounds <n>] [handoff path]"
disable-model-invocation: true
---

# Fix Review

Input: `$ARGUMENTS`

Run a bounded review-and-fix loop orchestrated by the main agent, with fresh read-only reviewer and fixer subagents, followed by one forward-only `simplify-code` pass.

## Modes & Arguments

- **Default (no flag):** follows the `no-mistakes` action model. Auto-fixes all `new` `action: fix` findings (any severity) plus open stated-intent gaps (`partial`/`not_met` goals with `trust: "stated"`, `unproven`/`failed` checks). Pauses and asks you on `action: ask` findings, `partial`/`not_met` `inferred` goals, `harmful` unrequested changes whose remedy is removal, and any Critical/High `pre-existing` `ask`. Skips `action: ignore` and other `pre-existing` findings.
- **`--yolo`:** hands-off local mode. Attempts both `action: fix` and `action: ask` `new` findings (plus open intent items) without pausing, and lists every `ask` judgment call it made on the final card for your diff review.
- **`--max-rounds <n>`:** default `1`, hard cap `2`.
- **`[handoff path]`:** optional existing `intent-review --handoff` JSON file to skip the initial review.

## State (git-excluded scratch area)

Store loop artifacts under `scratch/fix-review/<slug>/` when `scratch/` exists, otherwise `tmp/fix-review/<slug>/`. Before the first write, if `git check-ignore -q <dir>/x` fails, append `<dir>/` to `git rev-parse --git-path info/exclude`. Never stage it and never use `docs/reviews/`.

- `round-0.json` - baseline review handoff (or copy of user-supplied handoff).
- `round-<n>.json` - cold post-fix re-review handoff for round `n` (`1..max_rounds`).
- `decisions.md` - short bullet list of settled human answers to `ask` items (created only when you answer an `ask`).

## Process

1. **Preconditions.** Require a clean worktree on a dedicated feature branch. If `HEAD` is on the default branch, stop and ask for a feature branch. Resolve target, `<base>`, `<head>`, changed file paths, slug, and scratch directory.
2. **Baseline review (`round-0.json`).** If a handoff path was passed, read and validate it, and confirm its `base` matches the resolved merge-base and its `head` matches `git rev-parse HEAD` (on mismatch, stop and report the stale handoff, or re-run the baseline review). Otherwise run a cold baseline review subagent following `intent-review review --handoff` (pass `<skill-dir>/../intent-review/SKILL.md`, `references/review.md`, `references/handoff.md`, plus the resolved `<base>`, `<head>`, and changed file paths so it skips initial `git` discovery). Validate stdout as JSON (`python3 -m json.tool` or `jq`) checking `schema_version == 1`, `findings[]`, `drift`, and `coverage.reviewed_paths` (retry once on malformed output; stop without writing on failure). Save `round-0.json`.
3. **Select (round `n`).** From the latest handoff:
   - **Default:**
     - Auto-select `new` findings with `action: fix` (treat missing/unclear `action` as `ask`) plus `partial`/`not_met` `stated` goals and `unproven`/`failed` plan checks.
     - Collect open `ask` items (`new` `action: ask` findings, `partial`/`not_met` `inferred` goals, `harmful` unrequested changes whose remedy is removal, and Critical/High `pre-existing` `ask`).
     - If any `ask` items are open, present them *before* fixing and ask how to resolve each (fix with instructions, accept as intentional, or skip). Append settled answers to `decisions.md`, and add user-approved fixes to this round's selected items so they run in the same fixer round.
   - **`--yolo`:** select `new` findings with `action: fix` or `action: ask`, plus all open intent items.
   - If nothing is selected to fix, go to step 6 if all Default-mode `ask` items were settled or explicitly skipped (or in `--yolo`); otherwise skip step 6 and print the card parked on `ask`.
4. **Fix (fresh fixer subagent).** Give the fixer ONLY the selected findings/intent items, the resolved `<branch>`, `<base>..<head>`, and changed file paths, the intent (`goals`, `out_of_scope`, `checks`), and any relevant user instructions from `decisions.md` (not the reviewer's full reasoning).
   ```text
   Role: fixer. Fix the selected findings on the current branch. Never push, merge, or rewrite history.
   Mode: <default | yolo>
   Target: <branch>, <base>..<head>; changed files: <paths>
   Selected items: <findings and open intent items>
   Intent: <goals, trust, out_of_scope, checks>
   Human instructions: <relevant entries from decisions.md, or NONE>

   Rules:
   - For each finding, state the violated invariant and enumerate every sibling site in the changed area; close the class in one round with the smallest fix or one shared boundary.
   - Removal-first: when an unrequired path, fallback, alias, or branch causes a defect, remove it instead of hardening it.
   - Stay inside intent and out_of_scope. Never delete tests, weaken assertions, or remove guards unless a stated goal or human instruction requires it.
   - Run focused verification for the changed area (do not run the full repository suite).
   - Commit only this round's fix changes on the current branch with a clear message. Never stage scratch/ or tmp/. Report fixed items, changed files, test commands/results, and anything blocked.
   ```
5. **Cold re-review (`round-<n>.json`).** Spawn a fresh read-only reviewer subagent (passing `<skill-dir>/../intent-review/SKILL.md`, `references/review.md`, and `references/handoff.md`). Pass the resolved `<base>`, `<prev-head>`, `<head>`, all changed branch paths, and this round's edited paths explicitly so it skips initial `git` discovery. It must never read `scratch/fix-review/`, `tmp/fix-review/`, prior handoffs, or `docs/reviews/`.
   ```text
   Role: independent reviewer. Read-only: change no files, git state, or branches.
   Target: <target, base..head>; changed files: <all branch paths>
   Scope: the branch diff (<base>..<head>), with deep coverage of the fix diff (<prev-head>..<head>), these edited files, and their sibling sites: <edited paths>
   Intent: <sources, goals with trust, out_of_scope, checks>
   Settled decisions (do not re-raise): <decisions.md bullets, or NONE>

   Rules:
   - Do not read scratch/fix-review/, tmp/fix-review/, docs/reviews/, or any prior handoff.
   - Follow intent-review review --handoff and emit one valid JSON object on stdout (progress on stderr).
   - List every changed file you actually read in coverage.reviewed_paths.
   - Revert-over-patch: if a defect lives in over-engineered code a prior fix round introduced beyond what the issue needed, emit one action: ask finding recommending reverting that fix to the minimal fix instead of piling another patch on top.
   ```
   Validate the JSON and save `round-<n>.json`.
   - **Positive coverage check:** confirm every file edited in step 4 appears in `coverage.reviewed_paths`, or no longer exists at `HEAD` and its finding is no longer reported (so a valid file deletion clears). Silence without coverage never clears a fix; if any still-existing edited file is uncovered, keep those fixes unverified (re-check if rounds remain, otherwise warn and park).
   - **Stop / continue:**
     - Stop the defect loop when no blocking or open `ask` items remain, when a fix made no changes (after one retry while rounds remain), when the same findings repeat without progress, or when `n == max_rounds`.
     - If stopping with open `ask` items remaining in Default mode (for example at `n == max_rounds`), skip step 6 and print the card parked on `ask` unless the user settles or explicitly skips all remaining `ask` items with no further fixes needed.
     - Otherwise continue to round `n + 1` at step 3.
6. **Simplify pass (forward-only, once).** Run `<skill-dir>/../simplify-code/SKILL.md` once on `<base>..HEAD` (in a fresh subagent or directly) only after the defect loop finishes cleanly with all Default-mode `ask` items settled or explicitly skipped (or at the end of `--yolo`). Do not loop back into defect review afterward. Commit any cleanup separately. In `--yolo`, apply refactor-only cleanups directly and list any feature/component removal candidates as notes on the card instead of deleting them.
7. **Print the card.** Output one compact summary card (never dump raw JSON):
   ```text
   Fix Review (<default | yolo>) - <rounds>/<max_rounds> rounds - <status: Clean | Parked on ask | Budget exhausted | Uncovered fix>
   Fixed: <count> findings, <count> intent items
   Remaining: <count> open, <count> ask (<short list of ask decisions waiting, or judgment calls made in --yolo>)
   Simplify: <applied count> applied, <asked/noted count> noted
   Tests: <focused commands & results>
   Artifacts: <scratch dir>
   ```

## Safety

- Dedicated feature branch only; never commit on the default branch.
- Never push, open a PR, merge, rewrite history, or touch remotes.
- Never auto-approve a finding, lower its severity, or silently drop it. A clean round is not a merge approval.
- Never stage or commit files under `scratch/fix-review/` or `tmp/fix-review/`.
