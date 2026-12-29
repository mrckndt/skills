---
name: implement
description: "Build from a plan, spec, OpenSpec change, tickets or request using TDD. Use when the user asks to implement defined work."
argument-hint: "[--no-simplify] [task, branch, plan or spec]"
---

# Implement

Implement the work described by the user in the request, plan, spec or tickets.

Read and apply the [technical decision principles](../codebase-design/references/technical-decisions.md). Include them verbatim when delegating implementation.

Input: `$ARGUMENTS`

Read `Input` above if substituted; otherwise use the caller-supplied arguments or user request. Strip `--no-simplify` before checkout selection. It skips only step 4.

1. **Select the checkout before writing.** Call the Skill tool with "worktree" for this task first, passing `--branch` when known, `--plan` for a named plan file or OpenSpec change directory (checkout-relative or inside a workspace checkout - even if absent from the session checkout), and `--input` for each other required source. Reuse the planning checkout, read the plan's slug and branch when present and verify them against Git even if its filename differs, and confirm required inputs are present and current. Apply [Checkout scope](../worktree/references/checkout-scope.md) with the selected `<checkout>`.
2. **Read the work.** For an OpenSpec change follow **OpenSpec inputs** below before coding; otherwise read the named request, plan or tickets.
3. **Before changing behaviour, call `tdd`.** Call the Skill tool with "tdd" at the seams the spec or plan names, or else the seams you state (see `tdd`).
4. **Simplify once.** Unless `--no-simplify` was passed, call the Skill tool with "simplify-code" after all slices, before final verification. Pass `<checkout>` and only this run's implementation and test diff, including new files. Exclude planning artifacts, task checkboxes and pre-existing edits, even in the same file.
5. **Verify.** Run typechecking regularly, single test files regularly, and the full test suite once at the end. Account for every stated requirement, plan goal (`G1`...), plan check (`C1`...) and OpenSpec scenario: cite observed evidence or report why it is unverified, blocked, deliberately deferred or out of scope. Do not mark a slice done while a required check for it fails or a failure introduced by this change remains; fix it or stop before committing. Otherwise report remaining gaps and commit the completed work in step 6.
6. **Finish.** Once done, commit your work to the current branch in `<checkout>`. When permitted, include the task plan and this task's other uncommitted planning docs (such as `GLOSSARY.md`, `GLOSSARY-MAP.md` or ADRs) so the working tree is clean. Report the checkout path, branch, full HEAD commit and verification result.

## OpenSpec inputs

For `openspec/changes/<id>/`, use the [native artifacts and scenario IDs](../to-plan/references/openspec.md). If the CLI is available, run `openspec instructions apply --change "<id>" --json` in `<checkout>`, retaining `--store` if specified.

- `blocked`: report the missing prerequisites and the CLI's next step, then stop. `all_done`: report completion and stop. Never archive automatically.
- `ready`: read every file in `contextFiles` and use the returned tasks and progress. If `taskTrackingConfigured` is false, work from the artifacts without inventing checkboxes. Stop on CLI or lifecycle errors, missing required inputs or unclear state.
- **Only if the CLI is unavailable**, read `proposal.md`, `design.md`, `specs/` and `tasks.md` directly for the default schema. Do not bypass a blocked change. Stop if required artifacts are missing, tracking is unclear or all tasks are done.

When permitted, commit only the uncommitted planning artifacts first so the implementation diff stays separate. Never force-add ignored files.

Use step 3 for each pending task, or each testable slice if tracking is disabled. For tracked tasks, verify the description at `sourcePath` and `line` when provided, otherwise in the tracking file. Refresh stale locations before editing. Tick each task's checkbox (`- [ ]` to `- [x]`) as soon as it is done. With the CLI, rerun apply instructions to confirm progress. Leave partial or blocked work unchecked.

Run steps 4-6 once for the whole change, not per task. Report remaining tasks separately from scenario evidence. Leave archiving to the user.
