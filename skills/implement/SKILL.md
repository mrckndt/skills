---
name: implement
description: "Build from a plan, spec, OpenSpec change, tickets or request using TDD. Use only when the user explicitly asks to implement without review and bounded repairs."
argument-hint: "[--no-simplify] [task, branch, plan or spec]"
---

# Implement

Implement the work described by the user in the request, plan, spec or tickets.

Read and apply the [technical decision principles](../codebase-design/references/technical-decisions.md).

Input: `$ARGUMENTS`

Read `Input` above if substituted; otherwise use the caller-supplied arguments or user request. Strip `--no-simplify` before checkout selection. It skips only step 4.

1. **Select the checkout before writing.** Call the Skill tool with "worktree" for this task first, passing `--branch` when known, `--plan` for a named plan file or OpenSpec change directory (checkout-relative or inside a workspace checkout - even if absent from the session checkout), and `--input` for each other required source. Reuse the planning checkout, read the plan's slug and branch when present and verify them against Git even if its filename differs, and confirm required inputs are present and current. Apply [Checkout scope](../worktree/references/checkout-scope.md) with the selected `<checkout>`.
2. **Read the work.** For an OpenSpec change, read [OpenSpec inputs](references/openspec-inputs.md) before coding; otherwise read the named request, plan or tickets.
3. **Before changing behaviour, call `tdd`.** Call the Skill tool with "tdd" at the seams the spec or plan names, or else the seams you state (see `tdd`), and follow its [test and comment defaults](../tdd/defaults.md).
4. **Simplify once.** Call the Skill tool with "simplify-code" after all slices, before final verification. Skip it when `--no-simplify` is set. Pass `<checkout>` and only this run's implementation and test diff, including new files; leave planning artifacts, task checkboxes and pre-existing edits out, even in the same file.
5. **Verify.** Run typechecking regularly, single test files regularly, and the full test suite once at the end. Account for every stated requirement, plan goal (`G1`...), plan check (`C1`...) and OpenSpec scenario: cite observed evidence or report why it is unverified, blocked, deliberately deferred or out of scope. Mark a slice done once its required checks pass and failures introduced by this change are fixed. Fix any remaining failure or stop before committing; otherwise report remaining gaps and commit the completed work in step 6.
6. **Finish.** Once done, commit your work to the current branch in `<checkout>`. When permitted, include the task plan and this task's other uncommitted planning docs (such as `GLOSSARY.md`, `GLOSSARY-MAP.md` or ADRs) so the working tree is clean. Then write the [builder evidence](../intent-review-fix/references/evidence.md) record for this run with `head` set to the new commit: confirm `scratch/` (or `tmp/` when `scratch/` is absent) is git-ignored per Checkout scope and write `<folder>/implement/<task>/<run>/evidence.json`; if no ignored folder can be confirmed, write nothing and report the omission. Report the checkout path, branch, full HEAD commit, the absolute evidence path or omission and the verification result.
