---
name: implement-fix
description: "Implement defined work with TDD, then run independent review and bounded repairs in one run. Use when the user asks to implement a plan, spec, tickets or multi-step change."
argument-hint: "[--no-simplify] [--max-rounds <1|2>] [task, branch, plan or spec] [scope or instructions]"
---

# Implement fix

Read and apply the [technical decision principles](../codebase-design/references/technical-decisions.md).

Input: `$ARGUMENTS`

Read `Input` above if substituted; otherwise use the caller-supplied arguments or user request. Reject a missing or invalid `--max-rounds <1|2>` value. Reject any token starting with `--` other than `--no-simplify` and `--max-rounds` as an unknown flag, naming it, and stop; never forward it or treat it as instructions. Strip `--max-rounds` with its value before calling the Skill tool with "implement"; keep `--no-simplify` for that call. Pass all remaining arguments with that call. For step 3, strip both `--no-simplify` and `--max-rounds` with its value from the original request.

1. **Implement.** Call the Skill tool with "implement" and the implementation arguments. Let it finish its checkout, build, test, simplify, verification and commit. Record `<checkout>` (absolute checkout path), `<branch>`, full `<head>` and the builder evidence path or reported omission from its result.
2. **Check the handoff.** Apply [Checkout scope](../worktree/references/checkout-scope.md) for every check. Continue on a feature branch when `implement` reported passing checks, `<branch>` is not the default branch, `<head>` has commits beyond its merge-base with the default branch (use the base discovery in [Resolve the Target](../intent-review/references/target.md)), and verify-only `run_in_checkout.py` on `<checkout>` passes with `--branch <branch> --head <head> --clean`; otherwise report its result and stop. When `implement` reported an evidence path, confirm the file exists and its `head` equals `<head>`, otherwise stop before review and report the mismatch; leave schema checks to `intent-review-fix`. When it reported the omission, continue and carry the omission into the report.
3. **Intent review fix.** Call the Skill tool with "intent-review-fix" for branch `<branch>`, passing the user's original request stripped of both wrapper flags, any explicitly named plan, spec or OpenSpec change, and any scope or additional instructions, plus `--evidence <path>` (absolute) when recorded and `--max-rounds` when supplied; when `implement` reported the omission, call without `--evidence` so the reviewer records the missing builder evidence in `notes`. Let it run its normal review, repair and stop flow.
4. **Report.** Report the implementation result, the evidence path or omission, and either why intent-review-fix did not run or intent-review-fix's full result, including its last reviewed head, the final branch `HEAD` and clean-tree state.

Never create a worktree, branch or checkout, edit code, push, open a PR or merge in this wrapper.
