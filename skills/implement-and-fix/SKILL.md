---
name: implement-and-fix
description: "Implement a task, spec, request or OpenSpec change with TDD, then run fix-review on the result. Use when the user wants implementation followed by independent review and repairs."
argument-hint: "[--in-place] [--no-simplify] [--yolo] [--max-rounds <1|2>] [task, branch or plan]"
---

# Implement and fix

Read and apply the [technical decision principles](../codebase-design/references/technical-decisions.md).

Use `$ARGUMENTS` or the words following `implement-and-fix`. Reject a missing or invalid `--max-rounds <1|2>` value. Strip `--yolo` and `--max-rounds` with its value before calling `implement`; keep `--no-simplify` for both stages. Pass all other arguments, including `--in-place`, to `implement`.

1. **Implement.** Call the Skill tool with "implement" and the implementation arguments. Let it finish its checkout, build, test, simplify, verification and commit.
2. **Check the handoff.** Continue only on a feature branch with a clean tree, committed changes and no blocked or failed checks. Verify the branch and status; otherwise report the result and stop.
3. **Fix review.** Call the Skill tool with "fix-review" on the same checkout, passing only `--yolo`, `--max-rounds` and `--no-simplify` when supplied. Let it resume the checkout and run its normal review, repair, simplify and stop flow.
4. **Report.** Report the implementation result and either why fix-review did not run or fix-review's full result.

Never create a worktree, branch or checkout, edit code, push, open a PR or merge in this wrapper.
