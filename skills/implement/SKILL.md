---
name: implement
description: "Build from a plan, request, spec, OpenSpec change or tickets. Test first and show evidence per requirement."
argument-hint: "[--in-place] [--no-simplify] [task, branch or plan]"
disable-model-invocation: true
---

# Implement

Read and apply the [technical decision principles](../codebase-design/references/technical-decisions.md). Include them verbatim when delegating implementation.

Read `$ARGUMENTS` or the words following `implement`. Strip `--no-simplify` before checkout selection. It skips only step 4.

1. **Select the checkout before writing.** Follow the installed [worktree instructions](../worktree/SKILL.md) directly. Pass `--plan` for a named plan file or OpenSpec change directory, `--input` for each other required source, and any `--in-place` instruction. Verify the plan's original task slug and branch against Git, even if its filename differs. Reuse the planning checkout; verify the requested input is present and current. Scope all tools and children to this checkout.
2. **Establish the agreement.** For an OpenSpec change follow **OpenSpec inputs** below before coding. Otherwise read the named request, plan or tickets. Keep stable goal and check IDs; for unnumbered inputs assign temporary IDs without requiring a plan file. Include failure cases, limits and things to preserve. Resolve consequential ambiguities before building. Respect [review policy](../intent-review/references/policy.md) and project restrictions on implementation.

   Before implementation, record the starting HEAD and any staged, unstaged and untracked work once for the whole run. Keep the original contents of dirty files you touch so you can isolate your edits.

3. **Test first.** Invoke `tdd` or read the installed sibling [instructions](../tdd/SKILL.md) directly. For each testable slice, link the check to a test, observe failure for the intended reason, implement, rerun, and refactor locally only on green. Explicit user opt-out changes ordering, not required tests. If a meaningful red is unavailable, explain why and verify the behavior another way. Never count an unrelated failure.
4. **Simplify once.** Unless `--no-simplify` was passed, follow the installed [simplify-code](../simplify-code/SKILL.md) instructions after all slices, before final verification. Pass only this run's implementation and test diff, including new files. Exclude planning artifacts, task checkboxes and pre-existing edits, even in the same file.
5. **Verify the whole request.** Run typechecking regularly, single test files regularly, and the full test suite once at the end. Follow project-specific lint and integration requirements. For each check report `ID: before -> after; evidence` or a concrete gap. Revisit uncovered requirements. Never claim success for blocked checks or weaken assertions to pass.
6. **Finish.** Report branch, checkout, cleanup, verification, affected users, reversibility and pending human decisions. Only commit this run's changes on a feature branch when permitted, required tests are included and required checks pass. Leave unrelated work intact. No automatic review, push or merge.

## OpenSpec inputs

For `openspec/changes/<id>/`, use the [native artifacts and scenario IDs](../to-plan/references/openspec.md). If the CLI is available, run `openspec instructions apply --change "<id>" --json` in the selected checkout, retaining `--store` if specified.

- `blocked`: report the missing prerequisites and the CLI's next step, then stop. `all_done`: report completion and stop. Never archive automatically.
- `ready`: read every file in `contextFiles` and use the returned tasks and progress. If `taskTrackingConfigured` is false, work from the artifacts without inventing checkboxes. Stop on CLI or lifecycle errors, missing required inputs or unclear state.
- **Only if the CLI is unavailable**, read `proposal.md`, `design.md`, `specs/` and `tasks.md` directly for the default schema. Do not bypass a blocked change. Stop if required artifacts are missing, tracking is unclear or all tasks are done.

When permitted, commit only the uncommitted planning artifacts first so the implementation diff stays separate. Never force-add ignored files.

Use step 3 for each pending task, or each testable slice if tracking is disabled. For tracked tasks, verify the description at `sourcePath` and `line` when provided, otherwise in the tracking file. Refresh stale locations before editing. Tick each task's checkbox (`- [ ]` to `- [x]`) as soon as it is done. With the CLI, rerun apply instructions to confirm progress. Leave partial or blocked work unchecked.

Run steps 4-6 once for the whole change, not per task. Report remaining tasks separately from scenario evidence. Leave archiving to the user.
