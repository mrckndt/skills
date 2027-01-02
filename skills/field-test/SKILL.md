---
name: field-test
description: "Field-test a frozen, user-facing artifact in a disposable sandbox without editing source. Use when the user asks to field-test, dogfood or end-to-end test a product as a real user rather than run its test suite."
argument-hint: "[--checkout <path>] [--verify-findings] [--plan-only] [--artifact <path>] [revision] [scope or instructions]"
---

# Field test

Read and apply the [technical decision principles](../codebase-design/references/technical-decisions.md).

Input: `$ARGUMENTS`

- `--verify-findings`: reproduce each candidate failure in fresh-context verifier subagents before reporting. Off by default.
- `--plan-only`: pin the target, create the run directory, write the plan and its self-check (step 2), print their paths and stop before any build, install or execution. Never run automatically by another step.
- `--artifact <path>`: test this artifact (copied into the sandbox). Record its digest and any declared source revision.
- `--checkout <path>`: optional absolute checkout root to test. Apply [Checkout scope](../worktree/references/checkout-scope.md) to set `<checkout>`, including its read-only lookup when the user names a branch or plan. `<checkout>` is also the project root; current commit and current working tree refer to it.
- Remaining text: optional revision, scope area or additional instructions. Treat a token as a revision only when it names or resolves to a branch, tag or commit (resolve commit IDs in `<checkout>`); otherwise treat the text as scope or instructions. Default revision is `<checkout>`'s current commit; default scope is all Product Surfaces. A named area limits scope; report in-scope surfaces that remain unverified. Additional instructions narrow the scope or add goals and cases and are recorded in the plan. Apply them within write-scope, Boundary authorization, secret handling, cleanup and report rules; record any conflict and follow the rules.

This skill is report-only: it never edits product source, configuration or Source of Truth documents. Working files, reports and project state stay under the project root; disposable sandbox guest state and container-engine managed storage may live outside it, are listed in the cleanup manifest and are removed. Use the field-testing terms consistently: **User Goal**, **Product Surface**, **Condition**, **Expectation Source**, **Boundary**, **Failed Case**, **Confirmed Defect** and **Unconfirmed**.

1. **Pin the target and prepare the artifact.**
   - Without `--artifact`, resolve the tested revision to a full commit in `<checkout>`. If no revision is named and `<checkout>`'s working tree has uncommitted changes, stop and ask the user to commit or name a revision. For a named revision, test a clean copy and list excluded working-tree changes as untested.
   - With `--artifact`, follow **Write scope and sandbox** in [execution rules](references/execution.md) to isolate the artifact. Provenance is verified only when a clean build from a pinned source revision matches its digest or content; without a declared source revision or matching build, provenance is unverified. A dirty working tree does not change the artifact test and is never used to infer a source revision.
   - Derive lowercase dashed `<task>` and `<slug>` names (max 64 characters) from the task or scope. Choose a fresh `<run>` and create `scratch/field-test/<task>/<run>/` if `scratch/` exists, otherwise `tmp/field-test/<task>/<run>/`; use a fresh run directory and fresh plan, evidence and manifest files each time. Confirm the run directory is git-ignored per Checkout scope; otherwise use another ignored project-root path or stop.
   - Preflight the report path `docs/reviews/YYYY-MM-DD-field-test-<slug>.md` using the git-exclude and chat-fallback rules in [execution rules](references/execution.md).
   - Build and install in the sandbox following **Write scope and sandbox** in [execution rules](references/execution.md) (container first), recording commands, outputs and artifact digest; a build or install failure is a Failed Case that blocks dependent cases. With `--plan-only`, skip the report preflight, build and install.

2. **Plan coverage before running.**
   - Enumerate Product Surfaces and derive User Goals, Conditions, Expectation Sources and Boundary maps per the [planning guidance](references/planning.md), meeting its coverage floor with the [techniques](references/techniques.md). Write the plan and typed scenarios to the run directory before executing; use the existing test suite as supporting evidence only.
   - Run the plan self-check. Execution does not start while it fails. With `--plan-only`, stop here.

3. **Execute cases in a disposable sandbox.**
   - Run the installed or shipped artifact through public surfaces as a user would. Follow [execution rules](references/execution.md) for sandbox writes, Boundaries, secrets, evidence and cleanup. Never pause mid-run for approval.
   - Record each case's verdict as pass, fail, blocked or untested with evidence. Stop when every planned case has a verdict or the user-supplied scope or budget is exhausted; report remaining planned cases as untested. Required cases are never dropped for budget.

4. **Triage failures and optionally verify.**
   - Triage executed failures within the remaining budget following **Triage and optional verification** in [execution rules](references/execution.md); carry blocked prerequisites and untested cases into the report.
   - With `--verify-findings`, dispatch fresh-context verifier subagents per [execution rules](references/execution.md); otherwise report Failed Cases and label a failure a Confirmed Defect only after fresh reproduction.
   - Write the typed run record and verdict per **Run record** in [execution rules](references/execution.md). For high-risk work, run the **Proof read** there before the report.

5. **Clean up and verify removal.**
   - Write the cleanup manifest before creating resources; on every exit (success, failure, interruption or budget exhaustion), remove created resources and verify removal per **Cleanup manifest** in [execution rules](references/execution.md). Keep the plan, evidence and report.

6. **Report.**
   - Write the report per **Report** in [execution rules](references/execution.md) (or print in chat if `docs/reviews/` is not git-excluded) and print the absolute report link when saved. Never weaken or skip a case to make the report look complete; blocked, untested and exploratory results are valid outcomes.
