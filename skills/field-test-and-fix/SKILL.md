---
name: field-test-and-fix
description: "Field-test a product as a real user, repair Confirmed Defects through diagnosing-bugs, simplify the repair diff once, and re-verify failed and affected cases in fresh context. Use when the user wants thorough real-world end-to-end testing followed by fixes for the defects found."
argument-hint: "[--verify-findings] [--max-rounds <1|2>] [--no-simplify] [--artifact <path>] [revision or scope]"
---

# Field test and fix

Read and apply the [technical decision principles](../codebase-design/references/technical-decisions.md).

Input: `$ARGUMENTS`

- `--max-rounds <1|2>`: maximum repair rounds; default 1. Reject any other value.
- `--no-simplify`: skip the single `simplify-code` pass. Wrapper only.
- `--verify-findings`: forward to `field-test` for optional pre-repair verification.
- Keep `--artifact`, a named revision and the scope text for `field-test`; strip only the wrapper-only flags before forwarding.

The main session owns this repair loop, change checks and commits. Field testing, diagnosis, repairs and verification all follow the [field-test execution rules](../field-test/references/execution.md) for writes, Boundaries, authorization, secrets, sandbox state, cleanup and redaction. One writer at a time. Never pause mid-run for approval, push, merge, open a PR or rewrite history.

1. **Select the task checkout before any write.**
   - Resolve the tested revision: a named branch, tag or commit, otherwise the current commit. Without a supplied artifact, if no revision is named and the current working tree has uncommitted changes, stop and ask the user to commit or name a revision. Resolve a named revision to a full commit.
   - Derive a lowercase dashed task slug from the task, revision or scope. If a registered linked task checkout for `fix/<slug>` or a non-default tested branch exists, resume it through the Skill tool with "worktree" using that slug and `--branch <existing task branch>`, without `--base`. Otherwise call the Skill tool with "worktree" using the slug, `--branch fix/<slug>` and `--base <tested commit>`. Verify branch, tested HEAD and clean working tree; stop on mismatch or ambiguity. Never edit the main checkout or default branch in place; use this checkout for every command, write and subagent.
   - Preflight the wrapper report path `docs/reviews/YYYY-MM-DD-field-test-and-fix-<slug>.md` using the git-exclude and chat-fallback rules in [repair rules](references/repair-loop.md).

2. **Field-test first.**
   - Call the Skill tool with "field-test" in this checkout, forwarding the retained arguments. Let it finish its plan, execution, cleanup and report; do not modify the artifact or source while it runs.
   - Read its plan, evidence and report. Unresolved failures to triage are its Failed Cases plus any Unconfirmed cases. If there are none, print the base report link, state that no repair round ran, and stop; no wrapper report is written and the field-test report remains intact. Build failures and environment blocks are findings or blockers, not repair authority by themselves.
   - If a supplied artifact has no verified source provenance or no source revision maps to it, report the base result and stop the same way. Never guess a source mapping.

3. **Group failures and screen repairs.**
   - Group unresolved failures into dependency clusters by shared files, surfaces, symptoms, runtime state and acceptance cases; refine clusters after reproduction. Follow the [repair rules](references/repair-loop.md) for independence, worker briefs, checkout checks and verification scope.
   - Before editing, read repository rules applicable at the tested revision from the tested commit: root and ancestor `AGENTS.override.md`, `AGENTS.md` (fallback `CLAUDE.md`), `REVIEW.md`, `CODING_STANDARDS.md`, `CONTRIBUTING.md` and scoped `.cursor/rules/`. Respect scope and precedence. If rules cannot be established, hold affected repairs as `Needs approval` and make no edit there.
   - Hold a proposed remedy as `Needs approval` with evidence and proposed action, and continue safe unrelated work, when it changes access or permission semantics, irreversibly changes data, breaks public contracts, removes features or components, edits Source of Truth documents (specs, glossary, plans, design files), resolves a behavior-versus-document conflict, or needs product/design judgment beyond a clear defect. A README or user-doc edit proceeds only when the main session applies it as required by a confirmed fix anchored in a protected document; record a standalone doc mismatch as `Needs approval`. Record structural or out-of-scope work as `Skipped`.
   - Never pause mid-run. Use `Asked` only when a question was actually put to the user; otherwise use `Needs approval`. Statuses are `Fixed`, `Still failing`, `Repair blocked`, `Repair unverified`, `Needs approval`, `Skipped`, `Asked` and `Unconfirmed`. `Fixed` requires fresh-verifier evidence for every failed and affected case with no regression.

4. **Repair, simplify once and re-verify each round.**
   - Run dependent diagnosis through the Skill tool with "diagnosing-bugs" in the main session, telling it to use this checkout in place without creating or switching checkouts or branches. A fresh subagent instructed to follow `diagnosing-bugs` may handle only a cluster independent of every other open cluster, with the brief from [repair rules](references/repair-loop.md). Workers never commit or push.
   - Reproduction gate: a Confirmed Defect from a fresh verifier stays confirmed; if diagnosis cannot reproduce or is blocked, record `Repair blocked`. An unverified failure that diagnosis reproduces becomes a Confirmed Defect; a non-reproduction becomes `Unconfirmed`; a blocked diagnosis keeps its Failed Case or Unconfirmed status with the blocked prerequisite. Before editing, recheck the proposed remedy against the protection rules. Diagnosis minimizes the failure and states its hypothesis; add a regression test only where a correct seam exists, otherwise record the missing seam and use the field case as repeatable evidence. Apply the smallest coherent fix and run focused checks.
   - After any worker returns, recheck branch, HEAD, changed files and tests. Commit each verified repair cluster with its regression test when one exists, using a Conventional Commit that names the confirmed cause. Stop and report unexpected scope or checkout changes.
   - Only if the round made at least one repair: once per run on the first nonempty repair diff, unless `--no-simplify`, call the Skill tool with "simplify-code" on exact range `<tested commit>..<post-repair HEAD>`, this checkout, restrictions and human decisions. Confirm the checkout is clean and the range contains only repair changes; rerun focused checks and commit verified cleanup separately. A later round never gets a second cleanup pass.
   - Only if the round made at least one repair or cleanup commit: rebuild from the repaired revision and dispatch fresh-context verifier subagents on the affected set from [repair rules](references/repair-loop.md). Give them only frozen cases, artifact, revision, build/run commands and verification scope, never diagnosis reasoning or prior reports. Record `Fixed` only on their passing verdicts; otherwise record `Still failing`, `Repair blocked` or `Repair unverified` when verification could not run. Report anything not rerun as residual risk.

5. **Repeat within the round budget and report.**
   - Repeat steps 3-4 only while verified failures remain and rounds remain. Leave unresolved failures and residual risk in the report after the final round.
   - Write the wrapper report as described in [repair rules](references/repair-loop.md), keeping the base `field-test` report intact, and print its absolute link.
