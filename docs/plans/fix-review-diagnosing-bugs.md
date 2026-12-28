# Shared embedded repair contract for `fix-review`

> **TL;DR:** `fix-review` keeps its review loop and fresh-fixer isolation but repairs selected findings through `diagnosing-bugs`. Both `fix-review` and `field-test-and-fix` share one wrapper-neutral `Embedded repair` contract in `diagnosing-bugs`; each wrapper keeps its own reproduction, protection and decision gates.
> **Door:** Two-way - skill prose and composition change only; revertable with no schema or data migration.
> **Task:** `fix-review-diagnosing-bugs` on `feat/fix-review-diagnosing-bugs`

## Goals

- G1: Repair validated `fix-review` findings through `diagnosing-bugs` while preserving fresh-fixer isolation, selection, policy, proof records, conditional simplification, cold whole-branch re-review and the round budget.
- G2: Keep one wrapper-neutral `Embedded repair` contract in `diagnosing-bugs` shared by `fix-review` and `field-test-and-fix`, without weakening `field-test-and-fix`'s reproduction gates, protection rules or status vocabulary.
- G3: Preserve eligible `fix-review` static and no-loop repairs with honest evidence while preventing fabricated red loops, repairs of unreproduced runtime defects and test or guard weakening.
- G4: Align Source of Truth and README handling with `fix-review`'s human-decision modes, document the shared contract in ADR 0006 and add automated and workflow checks.

## Behavior, States & Edge Cases

| State / Case | Trigger / Condition | Expected Behavior |
|---|---|---|
| Embedded caller mode | Another skill calls `diagnosing-bugs` | `Embedded repair` overrides standalone-only rules: checkout selection, user questions, HITL loops, loop/minimise stop gates (only for caller-authorized static fallback), hypothesis display, worker commit-message authoring and the Phase 7 cleanup line. |
| Wrapper gates win | Shared embedded behavior meets a wrapper's reproduction, protection or scope rule | Follow the caller's gates. `Embedded repair` is wrapper-neutral: it contains no review policy, handoff, `action` or unattended-flag rules and links to no review files. Caller-supplied redaction format wins over `<REDACTED>`. |
| Worker checkout and scope | Embedded repair runs | Use the caller's checkout, branch, expected HEAD, scope and authorized paths in place. Never call `worktree`, switch or create branches/checkouts, commit, push, merge, rewrite history or edit outside authorized scope. Never use `scripts/hitl-loop.template.sh`. |
| Standalone diagnosis | User invokes `diagnosing-bugs` directly | Existing standalone checkout selection and behavior remain, including `worktree` via the Skill tool and the Phase 7 cleanup line. |
| Per-cluster handshake | `fix-review` has multiple selected items | Main passes one selected defect or same-cause cluster (shared root cause and remedy) per worker call, per-ID proofs always. Continue the same fresh fixer session where supported, else dispatch another fresh fixer for remaining items. One worker at a time. |
| Unverified or blocked cluster edits | Worker returns `not reproduced` or `blocked` with edits | Save only those edits as a git-excluded scratch patch and restore only those exact edits to the clean expected HEAD before returning. If clean expected HEAD cannot be confirmed, report it and main stops the round. Main never discards unrelated work. |
| Verified cluster | Worker returns repair and pre-fix evidence | Worker leaves verified changes uncommitted. Main checks branch, HEAD, changed files, cleanup of probes/mutations and focused tests, then commits verified repair files per cluster in a Conventional Commit naming the confirmed cause or static repair summary, with no finding IDs, proof text or reviewer reasoning. |
| Runnable defect, obvious cause | Trigger can be reproduced by a command, test, script or harness | Short path with a tight pass/fail loop, regression test at a correct seam (or recorded missing seam) and smallest fix; rerun original scenario and clean probes. Return a hypothesis. No test seam alone is static: use a non-test loop and Phase 5's missing-seam rule. |
| Hard, intermittent or performance defect | Cause uncertain, intermittent, performance-related or check contradicts explanation | Use full investigation for that item. No new `--full` flag on `fix-review`; embedded briefs do not pass `--full`. |
| Authorized static fallback | Item has no executable runtime symptom loop AND caller brief explicitly authorizes static proof | Record why no runtime loop exists and supply the caller's proof (before/after reproduction, test at a correct seam where possible, or independently checked source trace/counterexample). Return `reproduction: not applicable`. Never fabricate red. `field-test-and-fix` never authorizes static fallback. |
| Unreproduced or blocked runtime defect | Runnable defect does not reproduce or prerequisite missing | Return `not reproduced` with no repair or `blocked` with `blocked_reason` and `proposed_remedy`; human-only reproduction returns `blocked`. Never return `Unconfirmed` for a blocked attempt in field-test. |

Non-success mapping stays wrapper-specific:

| Wrapper | Mapping |
|---|---|
| `fix-review` | `not reproduced` leaves item unrepaired and unverified for proof reconciliation and cold review. `blocked` leaves item unrepaired: missing prerequisite is reported as blocked, protected remedy discovered mid-repair is held under Normal (`ask`) or `--yolo` (hold/report) rules. Unexpected branch/HEAD/scope change stops the round. |
| `field-test-and-fix` | Existing rules unchanged: verifier-confirmed defect whose diagnosis cannot reproduce or is blocked is `Repair blocked`; unverified failure with actual non-reproduction is `Unconfirmed`; unverified failure with blocked diagnosis keeps prior Failed Case or Unconfirmed status and records prerequisite. `Fixed` still requires fresh-verifier evidence. |

## Design & Key Decisions

| Area / Decision | Choice | Why (trade-off or rejected alternative) |
|---|---|---|
| Contract location | `Embedded repair` section in `diagnosing-bugs/SKILL.md`, placed near the top with explicit precedence over listed standalone rules | Auto-loaded by Skill tool without rewriting every upstream paragraph. A separate reference adds a required read; editing every upstream line bloats the port diff. |
| Shared brief and return fields | Briefs include a git-excluded `patch_dir`. Return exact fields: `reproduction` (`reproduced`, `not reproduced`, `blocked`, or `not applicable` only for caller-authorized static repair), `hypothesis`, `changed_paths`, `tests` (commands and results), `regression_test` (path or missing seam), `evidence` (redacted commands/results or source-trace proof), `cleanup_status`, `residual_risks`; when blocked also `blocked_reason` and `proposed_remedy`, and `patch_path` when edits were saved | Workers return one consistent shape and save unverified patches only inside caller-allowed git-excluded paths. Wrapper-specific statuses and proof reconciliation stay outside the shared section. |
| Worker model | Fresh fixer worker per round (or continued fresh session), main session checks and commits; fixer never commits | Keeps reviewer/fixer independence and gives a clean attribution and clean-checkout point between clusters. |
| Source of Truth and docs in `fix-review` | Treat Source of Truth document edits (specs, glossary, plans, design files and plan/spec files in `sources`), behavior-versus-document conflicts and standalone doc mismatches as protected decisions in selection: Normal presents them as `ask` and repairs only after explicit human direction for the exact remedy; `--yolo` holds and reports. README/user-doc edits are authorized in a fixer brief only for an otherwise-selected fix anchored in frozen goal/check IDs or user-confirmed intent in `sources`, never for redefining intent. Selection restricts scope without editing validated `round-*.json` or `policy`. Workers may receive those exact authorized doc paths in the brief; if they discover a new protected remedy they leave it unedited and return `blocked` for main to apply mode rules. | Matches `policy.md` (Normal asks, unattended skips/reports) and `fix-review` human-decision rules without mutating handoff data. Source of Truth definitions match `field-test-and-fix`; README is a user doc, not a Source of Truth file. |
| Field-test trimming | `repair-loop.md` refers to shared brief/return rules and drops duplicated generic constraints, but keeps cluster independence, reproduction gate/status mapping, case fields, field-test execution/write scope/external-call authorization/redaction/cleanup manifest rules, worker Source of Truth and README prohibition, main-only anchored README edit, cleanup check and Conventional Commit cause message | Prevents cross-wrapper coupling and rule loss. Independent-cluster subagents must call the Skill tool with `diagnosing-bugs` so `Embedded repair` loads. |
| Worker `blocked` scope/checkout | Each wrapper applies its own run policy: `field-test-and-fix` stops and reports unexpected scope or checkout changes; `fix-review` stops the round on unexpected branch, HEAD or scope changes | Shared worker returns facts; orchestrator owns stopping or continuing. |

## Build Sequence

1. Add `Embedded repair` near the top of `skills/diagnosing-bugs/SKILL.md` with precedence over the listed standalone rules; update `SOURCE.md` with every intentional embedded deviation (caller checkout, no user/HITL prompts, caller-authorized static fallback instead of loop stop gates, caller-owned commits and commit message, suppressed Phase 7 line, shared return fields).
2. Update `skills/field-test-and-fix/references/repair-loop.md` to reference `Embedded repair`, require independent subagents to call `Skill tool with "diagnosing-bugs"`, and keep the field-test-only brief, gates and protection rules listed above. Keep `skills/field-test-and-fix/SKILL.md` unchanged.
3. Update `skills/fix-review/SKILL.md` for selection holds, fresh-fixer `diagnosing-bugs` brief (including violated invariant, sibling sites in scope, smallest coherent fix, removing local indirection over machinery, technical decision principles verbatim, frozen intent, rules, holds, human instructions and authorized doc anchors/paths), per-cluster handshake, proof provenance, cleanup verification and conditional simplify/cold review. Refer to `Embedded repair` in prose, never a Markdown link to another `SKILL.md`.
4. Add `docs/adr/0006-shared-embedded-repair-contract.md` referencing 0004 and 0005 and stating retained and updated rules; add the `> Updated by [0006]` banner to ADR 0004; update README's `diagnosing-bugs` and `fix-review` rows and extend `tests/test_distribution.py` and `tests/README.md`.
5. Run targeted and full unit tests, run the simplify pass on implementation/test files only (excluding the plan), then run full tests again and commit.

## Test Seams

- **Skill distribution checks (`tests/test_distribution.py`):** public file/metadata contract. Add `diagnosing-bugs` to `callers["fix-review"]` and keep `callers["diagnosing-bugs"] = {"worktree"}`. Add an `Embedded repair` contract test: heading exists in `diagnosing-bugs`; section mentions all reproduction enum values and contains no `intent-review`, `--yolo` or `handoff`; `fix-review` and `repair-loop.md` mention `Embedded repair` in prose/link; `repair-loop.md` calls `Skill tool with "diagnosing-bugs"` and retains `Repair blocked`, `Unconfirmed`, `case ids`, `cleanup manifest` and its worker doc prohibition. Existing tests already forbid `](../diagnosing-bugs/SKILL.md)` links in `SKILL.md` bodies and `--in-place` anywhere, and check single `technical-decisions.md` links. Never add links with anchors that escape the link checker.
- **Workflow evaluation set (`tests/README.md`):** add cases for embedded short/full repair and worker/main ownership, `fix-review`-only static fallback vs field-test strict reproduction gate, Normal/`--yolo` Source of Truth and README decisions, per-cluster clean-tree handshake and unexpected-scope stop, and probe/mutation cleanup. Automated unit tests do not prove model adherence; running the cross-model evaluation matrix is deferred outside this implementation unless separately requested, and that limit must be stated in the result.
- **Existing handoff and worktree tests:** unchanged; continue to cover `validate.py` and `select_checkout.py`.

## Rules and Scaling Limits

- One writer at a time; the main `fix-review` session is the only committer. Fixer never commits or pushes.
- Embedded `diagnosing-bugs` never calls `worktree`, changes branch/checkout or asks the user; caller's reproduction and protection gates always win.
- Never weaken tests, assertions or runtime/security guards. Never fabricate red evidence; forced-mutation red must be diffed against a pristine copy and cleaned before return.
- Cold reviewers never receive proof records, prior reports, selected findings or reviewer reasoning; proof records stay in git-excluded scratch.
- `simplify-code` runs only when `--no-simplify` was not passed, a first nonempty repair diff exists and checkout is clean on `<reviewed-head>..<repair-head>`. Fresh cold review runs for every changed head and stops on no changes. Keep existing round budget.
- No changes to v3 handoff schema, `validate.py`, worktree helper/script, `simplify-code`, `intent-review`, base `field-test` skill or `field-test-and-fix/SKILL.md`.

## Checks

- [ ] C1 (G1) Must work: fresh fixer receives selected items, violated invariant, sibling-site scope, smallest-coherent-fix and local-indirection guidance, technical decision principles verbatim, rules, holds and human instructions, with no reviewer reasoning; it calls `diagnosing-bugs` inline per selected item/cluster and never commits. Main combines fixer pre-fix evidence with its own post-fix and post-cleanup checks on final head into per-ID scratch proofs and commits only verified repair files.
- [ ] C2 (G1, G3) Must work: runnable defect uses short path by default with red-then-green evidence, correct-seam regression test or recorded missing seam, and original scenario rerun; full path only for stated escalation conditions; runnable bug with no test seam uses a non-test loop plus Phase 5 rule rather than static fallback; no `--full` flag on `fix-review`.
- [ ] C3 (G1, G3) Must reject or preserve: only brief-authorized no-runtime-loop items return `not applicable` with `fix-review` proof forms (red then green including clean forced-mutation evidence, before/after reproduction, or independently checked source trace); unreproduced runtime defects remain unrepaired and unverified for fix-review; blocked prerequisites stay blocked and worker returns `blocked_reason` and `proposed_remedy`; non-success mappings and field-test gates/statuses match the tables above.
- [ ] C4 (G2) Must work: `Embedded repair` in `diagnosing-bugs` overrides all listed standalone conflicts, contains exact shared return fields and no `intent-review`, `--yolo` or `handoff` content; both wrappers use it without losing field-test guardrails; independent field-test workers load it via Skill tool; standalone `worktree` behavior stays; automated distribution tests pass and no `](../.../SKILL.md)` or `--in-place` strings appear.
- [ ] C5 (G2, G4) Must reject or preserve: Source of Truth edits, behavior-versus-document conflicts and standalone doc mismatches route to `ask` in Normal mode (repair only after explicit human direction for that exact remedy) and hold/report in `--yolo`; anchored README/user-doc edits occur only when authorized in the fixer brief; mid-repair protected discoveries return unedited `blocked`; validated `round-*.json` and `policy` are never modified for selection holds.
- [ ] C6 (G1, G4) Must preserve: per-cluster clean-tree handshake, proof provenance, conditional `--no-simplify` handling, one simplify pass on clean `<reviewed-head>..<repair-head>` range, recheck of all repairs, cold review on changed head, validation and round budget hold; ADR 0006 with ADR 0004 banner, `SOURCE.md`, README and workflow evaluation cases land; `python3 -I -S -B -X utf8 -m unittest discover -s tests` passes. Cross-model eval execution is explicitly reported as not run.

## Out of Scope

- Changing `fix-review`'s review target, handoff schema, `validate.py`, policy file, human-decision mechanics or round budget, or mutating validated handoff `action`/`policy` fields.
- Changing `intent-review`, `simplify-code`, the worktree skill or helper, base `field-test`, or `field-test-and-fix/SKILL.md` and its status vocabulary or reproduction gates.
- Adding `--full` to `fix-review`, a proof JSON schema/validator, or new scripts.
- Running the cross-model workflow benchmark matrix in this implementation, or fixing unrelated defects.
