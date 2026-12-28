# Embedded diagnosis for `fix-review` repairs

> **TL;DR:** `fix-review` keeps its review loop and fresh-fixer isolation but repairs selected findings through `diagnosing-bugs`. Add a generic `Embedded repair` contract to `diagnosing-bugs` for caller-owned, unattended repair with structured results; standalone behavior and `field-test-and-fix` stay unchanged.
> **Door:** Two-way - skill prose and composition change only; revertable with no schema or data migration.
> **Task:** `fix-review-diagnosing-bugs` on `feat/fix-review-diagnosing-bugs`

## Goals

- G1: Repair validated `fix-review` findings through `diagnosing-bugs` while preserving fresh-fixer isolation, selection, policy, Source of Truth holds, proof records, conditional simplification, cold whole-branch re-review, validation and the round budget.
- G2: Add one generic `Embedded repair` section to `diagnosing-bugs` for caller-owned, unattended repair with structured results; keep standalone diagnosis behavior and `field-test-and-fix` behavior unchanged.
- G3: Preserve `fix-review` static and no-loop repair evidence while preventing fabricated red evidence, repairs of unreproduced runtime defects and test or guard weakening.
- G4: Record the decision in a trimmed ADR 0006 and update README, distribution tests and `fix-review` workflow evaluations to match.

## Behavior, States & Edge Cases

| State / Case | Trigger / Condition | Expected Behavior |
|---|---|---|
| Embedded caller mode | Another skill calls `diagnosing-bugs` | `Embedded repair` takes precedence over standalone checkout, argument/slug setup, user questions and hypothesis checkpoints, HITL scripts, loop stop gates, commit messages, redaction and Phase 7. |
| Caller gates | Brief supplies reproduction, protection and stop rules | Those gates govern the repair; the brief supplies checkout, branch, expected HEAD, item/cluster, scope, rules, holds, decisions, proof rules, git-excluded `patch_dir` and redaction format. |
| Checkout and autonomy | Worker runs in embedded mode | Work in the supplied checkout, branch and HEAD; leave `worktree`, branch/checkout changes, commits, pushes, merges and history edits to the caller; edit only authorized paths; work unattended and return `blocked` with `blocked_reason` and `proposed_remedy` when human-only reproduction, redaction or a missing prerequisite prevents progress. |
| Runnable defect | Trigger can be reproduced by a command, test, script or harness | Short path by default; full investigation only when uncertain, intermittent, performance-related or contradicted. Reproduce with a tight loop and state the hypothesis. A missing test seam still uses a runtime loop (curl, CLI, script or harness) and Phase 5's missing-seam rule. Return `not reproduced` unrepaired, or `blocked` for a missing prerequisite. |
| Authorized static proof | Brief explicitly authorizes static proof for an item with no executable runtime loop | Record why no runtime loop exists, use the brief's proof rule and return `reproduction: not applicable`. Record red only from observed output; prove forced mutations against a pristine copy and clean them before returning. |
| Clean exit | Worker returns verified, unreproduced or blocked | Leave verified changes uncommitted; remove all `[DEBUG-...]` logs, probes, temporary mutations and throwaway files. On non-repair, save only own edits (including new files) as a patch in `patch_dir`, undo those edits and remove only files created, confirming clean expected HEAD or reporting a mismatch immediately. |
| Standalone diagnosis | User invokes `diagnosing-bugs` | Existing behavior applies: `worktree` selection, task-slug handling, short/full path, user checkpoints, HITL script and Phase 7 cleanup line. |
| Source of Truth docs | Remedy edits Source of Truth documents (specs, glossary, plans, design files or plan/spec files in `sources`), resolves a behavior-versus-document conflict or fixes a standalone doc mismatch | Hold for human direction: Normal presents them as `ask` items and repairs after explicit direction for the exact remedy; `--yolo` records and reports holds while continuing safe unrelated work. A README or user-doc edit proceeds only in a selected fix anchored in frozen goal/check IDs or user-confirmed intent in `sources`, with the anchor and exact paths in the fixer brief. Selection and briefs enforce holds; validated `round-*.json` `action` and `policy` stay unchanged. |
| Fresh fixer handshake | `fix-review` has selected items | Use one fresh fixer per round, keeping its session across items where the host supports resuming and otherwise dispatching fresh fixers for remaining items. Brief one selected defect or same-cause cluster at a time with current expected HEAD, selected items, frozen intent, rules, holds, human instructions, violated invariant, authorized paths, proof rules and `patch_dir`, keeping reviewer reasoning out. Tell the fixer to call the Skill tool with "diagnosing-bugs" for that item using `Embedded repair`. |
| Main verification and commits | Worker returns an item | Only the main session commits. Start each item from clean expected HEAD; after a main-session commit, give the next item the new expected HEAD. Check branch, HEAD, authorized paths, tests and probe/mutation cleanup; commit verified repair files per item/cluster with a Conventional Commit naming the confirmed cause or static repair summary. Keep finding IDs, returned fields, pre-fix evidence and proof in scratch, away from cold review. On `not reproduced`/`blocked`, confirm clean expected HEAD, record unverified, blocked or hold, and continue safe unrelated items. Stop on unexpected branch, HEAD, scope or policy change, or dirty state. |
| Simplification and review | Round completes with repair commits | Call `simplify-code` once per run on the first round with repair commits unless `--no-simplify` was passed, scoped to the repair-only `<reviewed-head>..<repair-head>` range. Keep cold whole-branch review for every changed head, validation and the one/two-round budget. |

## Design & Key Decisions

| Area / Decision | Choice | Why (trade-off or rejected alternative) |
|---|---|---|
| Contract location | Concise `Embedded repair` section in `diagnosing-bugs/SKILL.md` | Skill loading already loads it; a separate reference adds a required read and duplicated rules drift. |
| Invocation wording | Tell the fixer to call the Skill tool with "diagnosing-bugs" per item/cluster; keep repository wording | Matches every other skill and existing test assertions; removes actor ambiguity. |
| Worker model | One fresh fixer per round, resumed across items where supported, with main-session commits and updated HEAD between items | Preserves reviewer/fixer isolation and a clean-state commit boundary; avoids per-defect coordinator complexity. |
| Static repairs | Static fallback lives in `Embedded repair` and works only when the brief explicitly authorizes an item with no runtime loop | Preserves static test-integrity and non-runtime repairs without fabricating red loops; Source of Truth policy stays in `fix-review` selection. |
| Unverified edits | Worker saves only its own edits to `patch_dir`, restores clean expected HEAD, and returns `patch_path` | Keeps evidence without dirtying the next item or the main-session verification/simplify checkpoints. |
| Documentation and tests | Trimmed ADR 0006, ADR 0004 pointer, README rows, contract-level distribution test, four fix-review workflow cases | Documents the composition decision and protection rule without duplicating operational prose or claiming model adherence. |

## Build Sequence

1. Add `Embedded repair` to `diagnosing-bugs/SKILL.md` and update `SOURCE.md`; keep standalone rules and `worktree` invocation unchanged.
2. Update `fix-review/SKILL.md` to delegate repair to the fresh fixer's embedded `diagnosing-bugs` call, keep main-session commits and clean HEAD between items, protect Source of Truth decisions, and preserve selection, policy, simplify, recheck, cold review and round budget.
3. Trim ADR 0006 and ADR 0004 pointer; update README rows and `tests/README.md` cases 24-27; replace prose assertions in `tests/test_distribution.py` with contract checks and add `diagnosing-bugs` to `fix-review` callers; align the shortened Source of Truth wording in `field-test-and-fix`.
4. Run the unit suite and simplify pass on the implementation diff; confirm `field-test-and-fix` behavior and unrelated skills are unchanged.

## Test Seams

- **Skill distribution checks (`tests/test_distribution.py`):** checks `Embedded repair` heading, reproduction values, shared return fields including `patch_dir`/`patch_path`, Phase 7 and HITL markers, wrapper-neutral absence of `intent-review`/`--yolo`/`handoff`, and regex `call the Skill tool with "diagnosing-bugs"` in `fix-review`; existing tests enforce Skill-tool links and flags. It misses semantic model adherence.
- **Workflow evaluation set (`tests/README.md`):** cases 24-27 cover embedded diagnosis, static fallback boundaries, per-cluster clean-tree handshake and Source of Truth protection. They are manual regression evidence and not executed in this change; unit tests do not establish model adherence.
- **Existing handoff and worktree tests:** unchanged; continue to cover `validate.py` and `select_checkout.py`.

## Rules and Scaling Limits

- One writer at a time; only the main session commits; fixer never commits or pushes.
- Embedded `diagnosing-bugs` is wrapper-neutral: caller checkout/rules/gates/redaction govern; no review policy, `--yolo`, `action` or handoff vocabulary; caller owns commits and Phase 7 output.
- Record red only from observed output; forced mutations require pristine-copy proof and cleanup; tests and guards stay intact.
- Proof stays in git-excluded scratch, out of commits and cold review.
- Call `simplify-code` once per run on a clean repair-only range; skip it with `--no-simplify` or no repair commits.
- Keep Source of Truth edits, behavior-versus-document conflicts and standalone doc mismatches held for human direction; README/user-doc edits require an intent anchor and exact paths in the brief; validated handoff JSON stays unchanged.
- Keep v3 handoff schema, `validate.py`, worktree helper, `simplify-code`, `intent-review`, base `field-test` and `field-test-and-fix` behavior/statuses unchanged.

## Checks

- [ ] C1 (G1) Must work: one fresh fixer per round receives one selected defect/same-cause cluster with current expected HEAD and brief fields; it calls the Skill tool with "diagnosing-bugs" using `Embedded repair`, keeps tests/guards intact, edits only authorized paths and leaves commits to the main session. The main session commits verified clusters, updates expected HEAD for the next item, keeps proof in scratch, restores clean HEAD for non-repairs and stops on unexpected changes.
- [ ] C2 (G1, G3) Must work: runnable defects use the short path by default with tight-loop evidence, a regression test at a correct seam or recorded missing seam, and escalation only under stated conditions; a missing seam uses a runtime loop; unreproduced runtime defects stay unrepaired and missing prerequisites return `blocked`.
- [ ] C3 (G2, G3) Must work: `Embedded repair` explicitly overrides standalone checkout, argument/slug, user checkpoint, HITL, commit, redaction and Phase 7 rules; returns exact structured fields including block/patch fields; uses static proof only when the brief authorizes an item with no runtime loop; records red only from observed output; leaves verified edits uncommitted, cleans probes/mutations and restores own non-repair edits; standalone `diagnosing-bugs` keeps its `worktree` behavior.
- [ ] C4 (G1, G4) Must preserve: conditional single `simplify-code` pass, recheck of all repairs with combined fixer and main-session evidence, cold whole-branch review, validation and round budget remain; ADR 0006 + ADR 0004 pointer, README, contract-level tests and workflow cases 24-27 land; `python3 -I -S -B -X utf8 -m unittest discover -s tests` passes.
- [ ] C5 (G4) Must reject or preserve: `field-test-and-fix` behavior, status vocabulary and repair-loop constraints stay unchanged with its Source of Truth wording shortened; no new flags, proof schema or scripts enter this change; cross-model evaluation execution stays explicitly unverified.
- [ ] C6 (G1) Must reject or preserve: Source of Truth document edits, behavior-versus-document conflicts and standalone doc mismatches follow Normal `ask` and `--yolo` hold/report rules; README/user-doc edits proceed only in selected fixes anchored in frozen goal/check IDs or user-confirmed intent in `sources` with exact paths in the brief; validated handoff JSON stays unchanged; workers return new protected remedies unedited as `blocked`.

## Out of Scope

- Changing `fix-review`'s review target, handoff schema, `validate.py`, existing policy, human-decision modes or round budget.
- Changing `field-test-and-fix` behavior or statuses, base `field-test`, `intent-review`, `simplify-code`, worktree helper or unrelated skills.
- Adding `--full` on `fix-review`, a proof schema/validator, or new scripts.
- Running the cross-model workflow evaluation matrix in this implementation.
