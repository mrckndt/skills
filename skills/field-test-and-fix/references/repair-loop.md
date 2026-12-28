# Repair loop

## Clusters and subagents

Group unresolved failures into dependency clusters by shared files, symbols, runtime state, lifecycle order and acceptance cases. A cluster is independent only when it shares no files, symbols, mutable sandbox or service state, lifecycle sequence, or acceptance cases with another open cluster, and can be verified without their changes. If anything is uncertain, keep the work in the main session. Independent clusters still run one at a time.

Apply the reproduction and protection gates in `SKILL.md` before any edit. A verifier-confirmed defect whose diagnosis is blocked or cannot reproduce is `Repair blocked`. An unverified failure with a blocked diagnosis keeps its Failed Case or Unconfirmed status and records the prerequisite. Use `Unconfirmed` only after an actual non-reproduction, never for a blocked attempt.

Run dependent diagnosis through the Skill tool with "diagnosing-bugs" in the main session, using the selected checkout in place without creating or switching checkouts or branches. For an independent cluster, dispatch a fresh-context subagent instructed to follow `diagnosing-bugs` with:

- exact checkout path, branch and expected HEAD; use that checkout without creating or switching checkouts;
- case ids, User Goals, Product Surfaces, Conditions, Expectation Sources, expected outcomes, Boundary maps and minimized reproductions;
- repository rules applicable at the tested revision, the protection rules from `SKILL.md` and the [field-test execution rules](../../field-test/references/execution.md): no writes outside the allowed project-root and sandbox scope, no new external or paid calls outside recorded authorization, redaction, a cleanup manifest for every resource created and cleanup on every exit;
- unattended constraints: no commits, pushes, checkout changes, Source of Truth or README/user-doc edits; stop and report instead of fixing a protected or unreproducible case;
- required return: reproduction result (`reproduced`, `not reproduced` or `blocked`), hypothesis, changed paths, focused tests and results, regression test path or the missing seam, resource cleanup status and residual risks.

Workers never commit. Only the main session may make a README or user-doc edit required by a confirmed fix anchored in a protected document, and records that anchor. After any worker returns, the main session checks branch, HEAD, changed files, cleanup and tests, then commits each verified repair cluster with a Conventional Commit naming the confirmed cause and its regression test when a correct seam exists. If branch, HEAD or scope changed unexpectedly, stop before committing.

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

Preflight `docs/reviews/` with `git check-ignore -q docs/reviews/x`; add an anchored `/docs/reviews/` entry to `git rev-parse --git-path info/exclude` only with permission and recheck. If it still is not ignored, print the report in chat. Write wrapper reports to `docs/reviews/YYYY-MM-DD-field-test-and-fix-<slug>.md` without overwriting an existing file; append `-2`, `-3` and so on. Keep the base `field-test` report unchanged.

Include:

- **Outcome**: branch, final revision and commits, rounds used, fixed defects and remaining failures;
- **Field test**: link to the base report, scope, artifact digest and Boundary gaps;
- **Defects**: each Confirmed Defect with case id, status (`Fixed`, `Still failing`, `Repair blocked`, `Repair unverified`), commit and verification evidence; separate unresolved and Unconfirmed items;
- **Human decisions**: `Asked`, `Needs approval` with the proposed change, and `Skipped` items with reasons;
- **Verification**: fresh verifier verdicts, cases rerun, cases not rerun and residual risk;
- **Cleanup and safety**: resources removed or left behind, cleanup failures, redaction incidents and authorization limits.

Never call a run clean while a case is blocked, unverified, failing or awaiting approval. Print the absolute report link.
