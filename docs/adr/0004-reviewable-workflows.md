# Track behavior and verify the final revision

> Updated by [0006](0006-embedded-diagnosis-for-intent-review-fix.md). Embedded `diagnosing-bugs` calls use the caller checkout.

Supersedes the separate spec output in [0001](0001-skill-output-directories.md) and the repair and cleanup ordering in [0002](0002-agentic-fix-loop.md). Retains [0003](0003-skill-authoring-middle-ground.md): one set of skills for multiple models.

## Decision

Use one task checkout and one source of intent. Select or resume a named worktree at the first tracked write: `domain-modeling` before its first glossary or ADR write, `to-plan` and `implement` before planning or building, `diagnosing-bugs` before its first write, `simplify-code` before standalone edits, and `intent-review-fix` before repairs, unless explicitly working in place. A discussion that writes no docs creates no worktree. New task checkouts live in `.worktrees/<slug>` at the checkout root unless the user passes `--directory`, so every agent and harness finds the same ones; built-in harness worktree tools are not used. The helper auto-excludes `/.worktrees/` in the shared local Git exclude and keeps explicit approval for custom directories. Switch the session to the selected checkout when the host supports it; otherwise use explicit checkout paths. Read-only review and explanation never switch checkouts; `simplify-code` uses the caller's checkout when called by another skill, selects or resumes a task checkout for standalone edits, and creates none for `--report`; `intent-review-fix` resumes the task checkout and creates it only on an existing feature branch. Keep one `docs/plans/<slug>.md` with stable requirements and checks, or use the native OpenSpec change. Continue reading existing specs. Generated reports remain excluded from future reviews.

Verify the implementation and the final revision. Keep TDD as the default for testable behavior. Preserve independent backtranslation and verification; only load human presentation instructions when needed. Report maintainability and required human decisions separately from defects.

Use v3 handoffs with positive evidence, policy and revision checks. Only verified findings authorize repairs. Keep the one-round default and two-round cap. Unattended repairs can resolve ordinary trade-offs but never decide protected changes or removals. File coverage alone cannot prove a repair.

Keep implementation and repair independent. Both call `simplify-code` once before final verification unless passed `--no-simplify`. Limit cleanup to this implementation or the first nonempty repair diff. A follow-up repair round verifies corrections without another cleanup pass. The independent review covers the final revision, including cleanup.

## Trade-offs

- Worktrees isolate parallel edits but require explicit checkout paths and may need their own local dependencies. Never move uncommitted inputs to bridge that gap.
- A small Python validator costs one runtime dependency but rejects malformed or stale inputs before autonomous edits. It cannot decide whether the evidence actually proves the requirement or whether a reviewer correctly applied a policy.
- Retaining coverage checks can cost more than a quick review. Use `bug-review` for focused feedback rather than silently dropping steps from `intent-review`. Use evaluation cases before relaxing a required behavior.
