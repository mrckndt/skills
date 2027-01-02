# Repair loop

## Clusters and subagents

Group unresolved failures into dependency clusters by shared files, symbols, runtime state, lifecycle order and acceptance cases. A cluster is independent only when it shares no files, symbols, mutable sandbox or service state, lifecycle sequence, or acceptance cases with another open cluster, and can be verified without their changes. If anything is uncertain, keep the work in the main session. Independent clusters still run one at a time.

Apply the protection, Source of Truth and reproduction gates and status mapping in `SKILL.md` Steps 3-4 before any edit.

Preflight `scratch/field-test-fix/<slug>/<run>/patch/` (if `scratch/` exists, otherwise `tmp/field-test-fix/<slug>/<run>/patch/`) in Step 1 before `field-test` runs: confirm the directory is git-ignored per Checkout scope with upfront exclude permission, then pass `patch_dir` as its absolute path when that check succeeds and omit `patch_dir` otherwise. Run dependent diagnosis through the Skill tool with "diagnosing-bugs" in the main session using its `Embedded repair` section. For an independent cluster, dispatch a fresh-context subagent and tell it to call the Skill tool with "diagnosing-bugs" using `Embedded repair` with a brief carrying:

- the technical decision principles verbatim, `<checkout>` (absolute checkout path), branch, current expected HEAD, the [Checkout scope](../../worktree/references/checkout-scope.md) brief line with absolute paths, cluster item IDs, authorized paths and optional `patch_dir` (absolute paths);
- case ids, User Goals, Product Surfaces, Conditions, Expectation Sources, expected outcomes, Boundary maps and minimized reproductions;
- repository rules applicable at the tested revision, the protection and Source of Truth holds from `SKILL.md`, and the [field-test execution rules](../../field-test/references/execution.md): no writes outside the allowed project-root and sandbox scope, no new external or paid calls outside recorded authorization, field-test redaction format, a cleanup manifest for every resource created and cleanup on every exit;
- the [test and comment defaults](../../tdd/defaults.md) as proof rules, with project rules first;
- runtime-only proof: never authorize `Static proof`; leave commits, pushes and checkout changes to the main session; return any newly discovered protected or Source of Truth remedy unedited as `blocked` with `proposed_remedy`.

Workers never commit and return the `Embedded repair` fields. The main session performs the clean-HEAD, scope, cleanup and per-cluster commit checks in `SKILL.md` Step 4. On `not reproduced` or `blocked`, confirm clean expected HEAD (`patch_path` stays in the git-excluded run directory).

## Affected cases and verification

After a round with at least one repair commit, derive the verification set from the repair diffs:

1. the failed cases assigned to every repaired defect;
2. every plan case whose Product Surface, Condition, shared lifecycle state or Boundary touches changed files, symbols or behavior;
3. the regression tests added for the repairs;
4. the repository's relevant test suite.

Include a case when uncertain whether it is affected. Record the chosen set and deliberate exclusions in the evidence. Rebuild the artifact from the final repaired revision.

Write a new typed run at the repaired revision per **Run record** in the [field-test execution rules](../../field-test/references/execution.md). Affected and uncertain scenarios get fresh observations from the verifiers. An unaffected scenario may be carried as `{scenario, carriedFrom}` only when its definition is unchanged (every field except `observedBy`) and the verification confirms the repair diffs reach none of it; its proof remains attached to the run that observed it and is never restated as observed at the new revision. Anything neither rerun nor carried is residual risk. Any later code change repeats this at the new head, including the proof read.

Dispatch fresh-context verifier subagents for independent case sets or sandbox environments; run shared-resource cases sequentially or against separate copies. Follow the verifier isolation rules in [field-test execution rules](../../field-test/references/execution.md) and provide only:

- `<checkout>` (absolute repaired checkout path) with the Checkout scope brief line, the repaired checkout revision and HEAD, absolute artifact/run paths and digest, and build or run commands to run in `<checkout>`;
- the frozen case entries, including Goal, Surface, Condition, Expectation Source, expected outcome, Boundary map and minimal reproduction;
- the failed, affected, regression and repository test commands to run;
- sandbox, project-root write, redaction and cleanup constraints.

Withhold diagnosis hypotheses, fix explanations, prior reports and repair rationale from verifiers. Keep verifiers read-only and out of repairs: they return per-case verdicts with commands, evidence, any new reproduction, environment differences, resources created and removed, and cleanup status. A verifier-reproduced mismatch grounded in an Expectation Source is a Confirmed Defect for the next round; unreproduced failures are not confirmed; a blocked verification leaves the repair `Repair unverified` and the case unresolved. `Fixed` requires fresh-verifier passing verdicts for every failed and affected case with no regression. Report anything not rerun as residual risk.

## Report

Confirm `docs/reviews/` is git-ignored per Checkout scope; otherwise print the report in chat. Write wrapper reports to `docs/reviews/YYYY-MM-DD-field-test-fix-<slug>.md` without overwriting an existing file; append `-2`, `-3` and so on. Keep the base `field-test` report unchanged.

Include:

- **Outcome**: `<checkout>`, branch, tested revision, final revision and commits, rounds used, fixed defects and remaining failures;
- **Field test**: link to the base report, scope, artifact digest and Boundary gaps;
- **Defects**: each Confirmed Defect with case id, status (`Fixed`, `Still failing`, `Repair blocked`, `Repair unverified`, `Needs approval`, `Asked`, `Skipped`), commit and verification evidence; separate unresolved and Unconfirmed items;
- **Human decisions**: `Asked`, `Needs approval` with the proposed change, and `Skipped` items with reasons;
- **Verification**: fresh verifier verdicts, cases rerun, carried observations with their home run, cases not rerun and residual risk; the final run verdict and, for high-risk work, the proof-read verdict and coverage;
- **Cleanup and safety**: resources removed or left behind, cleanup failures, redaction incidents and authorization limits.

Never call a run clean while a case is blocked, unverified, failing or awaiting approval. Print the absolute report link.
