---
name: field-test-fix
description: "Field-test a product, then repair and re-verify confirmed defects. Use only when the user asks to field-test, dogfood or end-to-end test a product and fix the defects found."
argument-hint: "[--checkout <path>] [--verify-findings] [--max-rounds <1|2>] [--no-simplify] [--artifact <path>] [revision] [scope or instructions]"
---

# Field test fix

Read and apply the [technical decision principles](../codebase-design/references/technical-decisions.md). Include them verbatim in each repair subagent brief.

Input: `$ARGUMENTS`

- `--max-rounds <1|2>`: maximum repair rounds; default 1. Reject any other value.
- `--no-simplify`: skip the single `simplify-code` pass. Wrapper only.
- `--checkout <path>`: optional checkout to test; resolve it to an absolute path in session cwd before selection. Revision, branch and dirty-state checks use this checkout.
- `--verify-findings`: forward to `field-test` for optional pre-repair verification.
- Resolve `--artifact` to an absolute path in session cwd before selection. Forward `--artifact` (when supplied), scope and additional instructions to `field-test`, with the resolved `<tested commit>` as its revision in place of any named revision; strip the wrapper-only flags.

The main session owns this repair loop, change checks and commits. Field testing, diagnosis, repairs and verification all follow the [field-test execution rules](../field-test/references/execution.md) for writes, Boundaries, authorization, secrets, sandbox state, cleanup and redaction. One writer at a time. Never pause mid-run for approval, push, merge, open a PR or rewrite history.

1. **Select the task checkout before any write.**
   - Apply [Checkout scope](../worktree/references/checkout-scope.md) throughout, first to `<source>`, then to `<checkout>`.
   - Set `<source>` to the resolved `--checkout` path (stop if outside this repository's workspace), otherwise the active checkout.
   - Resolve the tested revision in `<source>` to a full commit `<tested commit>`: a named branch, tag or commit, otherwise `<source>`'s current commit.
   - If no revision or artifact is supplied and `<source>` has uncommitted changes, stop and ask the user to commit or name a revision.
   - If neither `--checkout` nor a revision is named and `<source>` is on the default branch, stop and ask for a revision or `--checkout`.
   - Derive a lowercase dashed task slug from the task, revision or scope. Select a linked task checkout through the Skill tool with "worktree" passing `--linked` (which stops if the branch is checked out in the main checkout; never edit the main checkout or default branch in place):
     - Existing linked checkout or local branch for `fix/<slug>` or the non-default tested branch: pass `--branch <task branch> --linked` without `--base` (confirm ownership first if local `fix/<slug>` has no linked checkout). Require any named revision to match that branch's HEAD and stop on mismatch; otherwise set `<tested commit>` and `<expected-head>` to that branch's clean HEAD.
     - New task branch: pass `--branch fix/<slug> --base <tested commit> --linked`, with `<expected-head>` equal to `<tested commit>`.
   - Set `<checkout>` to the selected absolute path and `<branch>` to the selected branch. Verify `<checkout>` with verify-only `run_in_checkout.py` using `--linked --branch <branch> --head <expected-head> --clean`, stopping on exit 125 or ambiguity. Give subagents `<checkout>` and the Checkout scope brief line.
   - Preflight `docs/reviews/YYYY-MM-DD-field-test-fix-<slug>.md` and a fresh `scratch/field-test-fix/<slug>/<run>/` directory (if `scratch/` exists, otherwise `tmp/field-test-fix/<slug>/<run>/`) before running `field-test`, using the git-exclude and fallback rules in [repair rules](references/repair-loop.md).

2. **Field-test first.**
   - Call the Skill tool with "field-test" passing `--checkout <checkout>` (absolute path), `<tested commit>` as its revision, and the retained `--artifact` (absolute path, when supplied), flags, scope and instructions. Let it finish its plan, execution, cleanup and report; do not modify the artifact or source while it runs.
   - Read its plan, evidence and report. Unresolved failures to triage are its Confirmed Defects, Failed Cases and Unconfirmed cases. If there are none, print the base report link, report `<checkout>`, `<branch>` and `<tested commit>`, state that no repair round ran, and stop; no wrapper report is written and the field-test report remains intact. Build failures and environment blocks are findings or blockers, not repair authority by themselves.
   - If a supplied artifact has no verified source provenance or no source revision maps to it, report the base result and stop the same way. Never guess a source mapping.

3. **Group failures and screen repairs.**
   - Group unresolved failures into dependency clusters by shared files, surfaces, symptoms, runtime state and acceptance cases; refine clusters after reproduction. Follow the [repair rules](references/repair-loop.md) for independence, worker briefs, checkout checks and verification scope.
   - Before editing, read repository rules applicable at `<tested commit>`: root and ancestor `AGENTS.override.md`, `AGENTS.md` (fallback `CLAUDE.md`), `REVIEW.md`, `CODING_STANDARDS.md`, `CONTRIBUTING.md` and scoped `.cursor/rules/`. Respect scope and precedence. If rules cannot be established, hold affected repairs as `Needs approval` and make no edit there.
   - Hold a proposed remedy as `Needs approval` with evidence and proposed action, and continue safe unrelated work, when it changes access or permission semantics, irreversibly changes data, breaks public contracts, removes features or components, or needs product/design judgment beyond a clear defect. Hold edits to Source of Truth documents (specs, glossary, plans, design files), behavior-versus-document conflicts and standalone doc mismatches for human direction: mark them `Needs approval` with evidence and proposed action and continue safe unrelated work. Record structural or out-of-scope work as `Skipped`.
   - Never pause mid-run. Use `Asked` only when a question was actually put to the user; otherwise use `Needs approval`. Statuses are `Fixed`, `Still failing`, `Repair blocked`, `Repair unverified`, `Needs approval`, `Skipped`, `Asked` and `Unconfirmed`. `Fixed` requires fresh-verifier evidence for every failed and affected case with no regression.

4. **Repair, simplify once and re-verify each round.**
   - Run dependent diagnosis in the main session by calling the Skill tool with "diagnosing-bugs" using its `Embedded repair` section. For an independent cluster, dispatch a fresh-context subagent with the brief from [repair rules](references/repair-loop.md) and tell it to call the Skill tool with "diagnosing-bugs" using `Embedded repair`. Keep proof runtime-only; workers leave commits and pushes to the main session.
   - Reproduction gate: a Confirmed Defect from a fresh verifier stays confirmed; if diagnosis returns `not reproduced` or `blocked`, record `Repair blocked` (or `Needs approval` when `proposed_remedy` hits a protection or Source of Truth hold). An unverified failure that diagnosis reproduces becomes a Confirmed Defect; `not reproduced` becomes `Unconfirmed`; `blocked` promotes the failure to a Confirmed Defect with `Needs approval` when positive reproduction `evidence` accompanies a protected `proposed_remedy`, records `Needs approval` on a pre-reproduction policy block, or otherwise keeps its Failed Case or Unconfirmed status with `blocked_reason`. Use `Unconfirmed` only after an actual `not reproduced` result, never for a blocked attempt. Recheck the proposed remedy against the protection rules before editing. Minimize the failure, state the hypothesis, add a regression test where a correct seam exists (otherwise record the missing seam and use the field case as repeatable evidence), apply the smallest coherent fix and run focused checks.
   - Start each cluster from clean expected HEAD; after each main-session commit, pass the updated expected HEAD to the next cluster. After each return, check branch, HEAD, authorized paths, probe/mutation cleanup and tests, then commit each verified cluster with its regression test when one exists using a Conventional Commit naming the confirmed cause. On `not reproduced` or `blocked`, confirm clean expected HEAD and continue safe unrelated clusters. Stop and report unexpected branch, HEAD, scope or dirty-state changes.
   - On the first round with repair commits, unless `--no-simplify` was passed, call the Skill tool with "simplify-code" once on `<round-start HEAD>..<post-repair HEAD>`, passing `<checkout>`, restrictions and human decisions. Confirm `<checkout>` is clean and the range contains only repair changes, rerun focused checks and commit verified cleanup separately. Later rounds skip cleanup.
   - After any repair or cleanup commit, rebuild from the repaired revision and dispatch fresh-context verifier subagents on the affected set from [repair rules](references/repair-loop.md). Give them only `<checkout>`, the Checkout scope brief line, frozen cases, artifact, revision, build/run commands, the absolute run directory and verification scope, withholding diagnosis reasoning and prior reports. Record `Fixed` only on their passing verdicts; otherwise record `Still failing`, `Repair blocked` or `Repair unverified`. Report anything not rerun as residual risk.

5. **Repeat within the round budget and report.**
   - Repeat steps 3-4 only while verified failures remain and rounds remain. Leave unresolved failures and residual risk in the report after the final round.
   - Write the wrapper report as described in [repair rules](references/repair-loop.md), keeping the base `field-test` report intact. Report `<checkout>`, `<branch>`, initial `<tested commit>`, final HEAD and the absolute report link.
