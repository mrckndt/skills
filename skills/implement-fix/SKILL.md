---
name: implement-fix
description: "Implement defined work with TDD, then run independent review and bounded repairs. Use only when the user asks for both implementation and review-and-repair in one run."
argument-hint: "[--no-simplify] [--yolo] [--max-rounds <1|2>] [task, branch, plan or spec] [scope or instructions]"
---

# Implement fix

Read and apply the [technical decision principles](../codebase-design/references/technical-decisions.md).

Input: `$ARGUMENTS`

Read `Input` above if substituted; otherwise use the caller-supplied arguments or user request. Reject a missing or invalid `--max-rounds <1|2>` value. Strip `--yolo` and `--max-rounds` with its value before calling the Skill tool with "implement"; keep `--no-simplify` for both stages. Pass all remaining arguments with that call.

1. **Implement.** Call the Skill tool with "implement" and the implementation arguments. Let it finish its checkout, build, test, simplify, verification and commit.
2. **Check the handoff.** Continue only on a feature branch with a clean tree, committed changes and no blocked or failed checks. Verify the branch and status; otherwise report the result and stop.
3. **Intent review fix.** Call the Skill tool with "intent-review-fix" on the same checkout, passing `--yolo`, `--max-rounds` and `--no-simplify` when supplied, plus the user's original request, any explicitly named plan, spec or OpenSpec change, and any scope or additional instructions (never a handoff path). Let it resume the checkout and run its normal review, repair, simplify and stop flow.
4. **Report.** Report the implementation result and either why intent-review-fix did not run or intent-review-fix's full result.

Never create a worktree, branch or checkout, edit code, push, open a PR or merge in this wrapper.
