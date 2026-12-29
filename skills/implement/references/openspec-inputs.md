# OpenSpec inputs

For `openspec/changes/<id>/`, use the [native artifacts and scenario IDs](../../to-plan/references/openspec.md). If the CLI is available, run `openspec instructions apply --change "<id>" --json` in `<checkout>`, retaining `--store` if specified.

- `blocked`: report the missing prerequisites and the CLI's next step, then stop. `all_done`: report completion and stop.
- `ready`: read every file in `contextFiles` and use the returned tasks and progress. If `taskTrackingConfigured` is false, work from the artifacts without inventing checkboxes. Stop on CLI or lifecycle errors, missing required inputs or unclear state.
- **Only if the CLI is unavailable**, read `proposal.md`, `design.md`, `specs/` and `tasks.md` directly for the default schema. Stop if required artifacts are missing, tracking is unclear or all tasks are done.

When permitted, commit only the uncommitted planning artifacts first so the implementation diff stays separate. Never force-add ignored files.

Use step 3 (tdd) for each pending task, or each testable slice if tracking is disabled. For tracked tasks, verify the description at `sourcePath` and `line` when provided, otherwise in the tracking file. Refresh stale locations before editing. Tick each task's checkbox (`- [ ]` to `- [x]`) as soon as it is done. With the CLI, rerun apply instructions to confirm progress. Leave partial or blocked work unchecked.

Run steps 4-6 (simplify, verify, finish) once for the whole change, not per task. Report remaining tasks separately from scenario evidence. Leave archiving to the user.
