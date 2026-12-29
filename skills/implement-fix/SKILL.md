---
name: implement-fix
description: "Implement defined work with TDD, then run independent review and bounded repairs. Use only when the user asks for both implementation and review-and-repair in one run."
argument-hint: "[--no-simplify] [--yolo] [--max-rounds <1|2>] [task, branch, plan or spec] [scope or instructions]"
---

# Implement fix

Read and apply the [technical decision principles](../codebase-design/references/technical-decisions.md).

Input: `$ARGUMENTS`

Read `Input` above if substituted; otherwise use the caller-supplied arguments or user request. Reject a missing or invalid `--max-rounds <1|2>` value. Strip `--yolo` and `--max-rounds` with its value before calling the Skill tool with "implement"; keep `--no-simplify` for both stages. Pass all remaining arguments with that call.

1. **Implement.** Call the Skill tool with "implement" and the implementation arguments. Let it finish its checkout, build, test, simplify, verification and commit. Record `<checkout>` (absolute checkout path), `<branch>` and full `<head>` from its result.
2. **Check the handoff.** Apply [Checkout scope](../worktree/references/checkout-scope.md) for every check. Continue on a feature branch when `implement` reported passing checks, `<branch>` is not the default branch, `<head>` has commits beyond its merge-base with the default branch (use the base discovery in [Resolve the Target](../intent-review/references/target.md)), and the Checkout scope runner on `<checkout>` succeeds with `--branch <branch> --head <head> --clean -- git rev-parse --show-toplevel`; otherwise report its result and stop.
3. **Intent review fix.** Call the Skill tool with "intent-review-fix" for branch `<branch>`, passing the user's original request, any explicitly named plan, spec or OpenSpec change, and any scope or additional instructions, plus `--yolo`, `--max-rounds` and `--no-simplify` when supplied. Let it run its normal review, repair, simplify and stop flow.
4. **Report.** Report the implementation result and either why intent-review-fix did not run or intent-review-fix's full result.

Never create a worktree, branch or checkout, edit code, push, open a PR or merge in this wrapper.
