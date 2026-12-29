# Repair loop

## Clusters and subagents

Group unresolved failures into dependency clusters by shared files, symbols, runtime state, lifecycle order and acceptance cases. A cluster is independent only when it shares no files, symbols, mutable sandbox or service state, lifecycle sequence, or acceptance cases with another open cluster, and can be verified without their changes. If anything is uncertain, keep the work in the main session. Independent clusters still run one at a time.

Apply the reproduction and protection gates in `SKILL.md` before any edit. A verifier-confirmed defect whose diagnosis returns `not reproduced` or `blocked` is `Repair blocked` (or `Needs approval` when `proposed_remedy` hits a protection or Source of Truth hold). An unverified failure with a `blocked` diagnosis promotes to a Confirmed Defect with `Needs approval` when positive reproduction `evidence` accompanies a protected `proposed_remedy`, records `Needs approval` on a pre-reproduction policy block, or otherwise keeps its Failed Case or Unconfirmed status with `blocked_reason`. Use `Unconfirmed` only after an actual `not reproduced` result, never for a blocked attempt.

Preflight `scratch/fix-test/<slug>/<run>/patch/` (if `scratch/` exists, otherwise `tmp/fix-test/<slug>/<run>/patch/`) in Step 1 before `field-test` runs: check `git check-ignore -q <dir>/x`, add an anchored local exclude to `git rev-parse --git-path info/exclude` only with upfront permission and recheck; pass `patch_dir` only when that check succeeds, and omit `patch_dir` otherwise (never prompt mid-run). Run dependent diagnosis through the Skill tool with "diagnosing-bugs" in the main session using its `Embedded repair` section. For an independent cluster, dispatch a fresh-context subagent and tell it to call the Skill tool with "diagnosing-bugs" using `Embedded repair` with a brief carrying:

- the technical decision principles verbatim, exact checkout path, branch, current expected HEAD, cluster item IDs, authorized paths and optional `patch_dir`;
- case ids, User Goals, Product Surfaces, Conditions, Expectation Sources, expected outcomes, Boundary maps and minimized reproductions;
- repository rules applicable at the tested revision, the protection and Source of Truth holds from `SKILL.md`, and the [field-test execution rules](../../field-test/references/execution.md): no writes outside the allowed project-root and sandbox scope, no new external or paid calls outside recorded authorization, field-test redaction format, a cleanup manifest for every resource created and cleanup on every exit;
- runtime-only proof: never authorize `Static proof`; leave commits, pushes and checkout changes to the main session; return any newly discovered protected or Source of Truth remedy unedited as `blocked` with `proposed_remedy`.

Workers never commit and return the `Embedded repair` fields. Only the main session commits: start each cluster from clean expected HEAD, check branch, HEAD, authorized paths, cleanup and tests on return, commit each verified repair cluster with a Conventional Commit naming the confirmed cause and its regression test when a correct seam exists, and update expected HEAD for the next cluster. On `not reproduced` or `blocked`, confirm clean expected HEAD (`patch_path` stays in the git-excluded run directory). If branch, HEAD, scope or clean state changed unexpectedly, stop before committing.

## Affected cases and verification

After a round with at least one repair or cleanup commit, derive the verification set from the repair and cleanup diffs:

1. the failed cases assigned to every repaired defect;
2. every plan case whose Product Surface, Condition, shared lifecycle state or Boundary touches changed files, symbols or behavior;
3. the regression tests added for the repairs;
4. the repository's relevant test suite.

Include a case when uncertain whether it is affected. Record the chosen set and deliberate exclusions in the evidence. Rebuild the artifact from the final repaired revision.

Dispatch fresh-context verifier subagents for independent case sets or sandbox environments; run shared-resource cases sequentially or against separate copies. Follow the verifier isolation rules in [field-test execution rules](../../field-test/references/execution.md) and provide only:

- the repaired checkout revision and HEAD, artifact path or digest, and build or run commands;
- the frozen case entries, including Goal, Surface, Condition, Expectation Source, expected outcome, Boundary map and minimal reproduction;
- the failed, affected, regression and repository test commands to run;
- sandbox, project-root write, redaction and cleanup constraints.

Never give verifiers diagnosis hypotheses, fix explanations, prior reports or repair rationale. They must not edit source or fix failures. Ask them to return per-case verdicts with commands, evidence, any new reproduction, environment differences, resources created and removed, and cleanup status. A verifier-reproduced mismatch grounded in an Expectation Source is a Confirmed Defect for the next round; unreproduced failures are not confirmed; a blocked verification leaves the repair `Repair unverified` and the case unresolved. `Fixed` requires fresh-verifier passing verdicts for every failed and affected case with no regression. Report anything not rerun as residual risk.

## Report

Preflight `docs/reviews/` with `git check-ignore -q docs/reviews/x`; add an anchored `/docs/reviews/` entry to `git rev-parse --git-path info/exclude` only with permission and recheck. If it still is not ignored, print the report in chat. Write wrapper reports to `docs/reviews/YYYY-MM-DD-fix-test-<slug>.md` without overwriting an existing file; append `-2`, `-3` and so on. Keep the base `field-test` report unchanged.

Include:

- **Outcome**: branch, final revision and commits, rounds used, fixed defects and remaining failures;
- **Field test**: link to the base report, scope, artifact digest and Boundary gaps;
- **Defects**: each Confirmed Defect with case id, status (`Fixed`, `Still failing`, `Repair blocked`, `Repair unverified`, `Needs approval`, `Asked`, `Skipped`), commit and verification evidence; separate unresolved and Unconfirmed items;
- **Human decisions**: `Asked`, `Needs approval` with the proposed change, and `Skipped` items with reasons;
- **Verification**: fresh verifier verdicts, cases rerun, cases not rerun and residual risk;
- **Cleanup and safety**: resources removed or left behind, cleanup failures, redaction incidents and authorization limits.

Never call a run clean while a case is blocked, unverified, failing or awaiting approval. Print the absolute report link.
