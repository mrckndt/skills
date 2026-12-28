# Field testing is independent of bounded repair

## Decision

Add two skills. `field-test` verifies **User Goals** against a frozen, user-facing artifact under realistic **Conditions** and declared **Boundary** levels, and writes only a plan, evidence and report. It never edits source or **Source of Truth** documents.

`field-test-and-fix` is a thin wrapper. It selects a task checkout first, runs `field-test` there, repairs **Confirmed Defects** through `diagnosing-bugs`, simplifies the first repair diff once unless `--no-simplify`, and re-verifies failed and affected cases in fresh context for at most two repair rounds (default one).

The field test covers **Product Surfaces** across **User Goals** and **Conditions**, with risk-selected depth rather than a full matrix. Every case declares its **Expectation Source** and **Boundary**. Reproduction without an authorized expectation is an exploratory question, not a defect. Synthetic boundaries are the default; any external account, credential, paid call or provider sandbox needs explicit preflight authorization. Supported real-boundary checks remain with the human when access is unavailable.

The base skill reports failed cases rather than confirmed defects. Diagnosis reproduction gates repair by default; `--verify-findings` optionally adds fresh-context pre-repair verification. A fresh-context verifier always re-runs failed and affected cases after repairs.

All writes stay under the project root apart from disposable sandbox internals and cleaned-up engine storage. Host-run cases redirect state into the project root; cases that cannot are containerized or blocked. The wrapper owns commits and the task checkout, uses subagents for independent defect clusters and fresh-context verification, holds access changes, irreversible data changes, breaking contracts, removals and source-of-truth conflicts as `Needs approval` using the `Asked`/`Needs approval`/`Skipped` vocabulary, and never pauses mid-run for them. The protection rules are self-contained; the field-test skills do not depend on `intent-review`.

## Considered Options

- **One skill with `--fix`.** Rejected: fixing during a test run mutates the artifact and contaminates remaining coverage. Report-only observation and bounded repair stay separate so the base skill is useful alone.
- **Reuse `intent-review` policy or handoffs.** Rejected: field testing judges runtime behavior from user goals, not a change diff; keeping it independent avoids policy and schema coupling.
- **Exhaustive Surface x User Goal x Condition matrix.** Rejected: unbounded and mostly low-value. Smoke every in-scope surface and go deep on risk-based charters.
- **Fresh pre-repair verifier on every run.** Rejected as the default: `diagnosing-bugs` already requires a tight reproduction loop, so an extra verifier duplicates it. Keep it optional for high-stakes reports and use fresh context always after repairs.
- **One subagent per defect.** Rejected: dependent fixes and shared checkout state turn handoffs into a coordination problem. Only independent clusters delegate; dependent work stays in the main session.
- **Allow fixes without a reproduction or an expectation source.** Rejected: that would convert tester assumptions and harness mistakes into code changes.

## Consequences

- Field testing keeps its own workflow vocabulary and evidence categories, separate from the existing review skills.
- The base skill produces a report even when no repair is authorized or the artifact is opaque. The wrapper stops after that report when no source revision corresponds to the artifact.
- Evidence and reports remain git-excluded (`scratch/field-test/<task>/<run>/` or `tmp/field-test/<task>/<run>/` and `docs/reviews/`), so they never enter later review diffs.
- The approach assumes source control and a pinnable artifact. Build or installation failures themselves become failed cases and block dependent coverage.
