---
name: simplify-code
description: "Simplify changed code against repo standards and Fowler code smells without changing behavior, or report candidates only with --report. Use when the user asks to simplify, clean up or refactor changed code without altering behavior."
argument-hint: "[--report] [target]"
---

# Simplify Code

Input: `$ARGUMENTS`

- `--report`: read-only mode. Find and classify candidates, then print the report without editing files.
- `[target]`: the target the user named. Resolve standalone diff, range, PR/MR or path targets with [Resolve the Target](../intent-review/references/target.md), treating a named branch as the diff from its merge-base with the default branch. When invoked standalone with no target, use the `None (working tree or branch)` target from `target.md`.
- When called by another skill, use its checkout, explicit diff, restrictions and decisions. Read surrounding code for context but edit only the supplied changes, not entire files. Skip and report any changes you cannot isolate. An empty target means no work.

This is a behavior-preserving cleanup and standards pass, not a defect review and not a feature change.

Read and apply the [technical decision principles](../codebase-design/references/technical-decisions.md).

**Select the checkout before editing.** When invoked standalone and not `--report`, resolve the target first. For an edit run, the target must resolve to a local branch. If the target has uncommitted changes in the current checkout, do not switch; stop and offer to stay in the current checkout. Otherwise call the Skill tool with "worktree" for this task, using the task slug derived from the target or task and passing the target branch as `--branch`; verify the selected checkout's HEAD matches the target revision before editing. If the target has no local branch, stop and ask to check it out or use `--report`. Scope edits to the selected checkout. `--report` never edits and needs no checkout.

## Process

1. In the active or selected checkout, use [shared criteria](references/criteria.md). Check the target diff against documented repo standards and all [twelve Fowler smells](references/smells.md). Apply the [human-review policy](../intent-review/references/policy.md) to each proposed remedy. `--report` never edits.
2. Keep only improvements that demonstrably reduce a concrete maintenance burden. Prefer the smallest local change. Similar syntax alone does not justify abstraction. If nothing qualifies, make no edits.
3. **Classify and continue.** Never pause for approval during a pass; report `Asked`, `Needs approval` or `Skipped` items to the caller and continue.
   - **Refactor-only:** apply only unprotected improvements, never under `--report`. List protected changes as `Needs approval` without applying them.
   - **Structural change:** changing a module's interface or seam, or needing edits outside the target diff. Do not edit; list it as `Skipped` with a pointer to `improve-codebase-architecture` or `to-plan`.
   - **Feature or component removal:** deleting a path, flag, mode, fallback, alias, public behavior, or an unrequested component. List it as `Needs approval`; never remove it without explicit approval.
4. **Apply in small batches (skip when `--report` is set).** One standard/smell or tightly related group at a time. Run focused tests, typecheck, and lint for the changed area after each batch. Leave final verification and commits to the caller. When standalone, run the full suite if no focused command exists.
5. **Preserve behavior.** If a cleanup would change an observable result, contract, error mode, or performance guarantee, list it as `Skipped` instead of editing. Do not halt the rest of the pass.
6. **Report.** Separate documented violations from judgment calls. List applied (or candidates under `--report`), asked, needs approval and skipped items with location, concrete consequence and verification. Use `Asked` only when a question was actually put to the user; use `Needs approval` for candidates that still need authorization. Never commit in a reviewer's place.

## Safety

- Never push, open a PR, merge, or rewrite history.
- Never add features, flags, public abstraction layers, or configuration options (extracting a private shared helper to remove duplication is fine).
- Never widen scope beyond the target.
- Never remove tests, weaken assertions, or delete runtime/security guards as cleanup.
- Never silently remove a feature or unrequested component without explicit approval.

## Output

```text
Applied: 3
- Repo standard (CODING_STANDARDS.md): use shared error wrapper in src/refunds.ts
- Duplicated Code: extracted the shared refund lookup in src/refunds.ts
- Speculative Generality: inlined the unused options parameter in src/refunds.ts

Asked: 1
- Behavior change: is the old refund fallback still required? (already raised with the user)

Needs approval: 1
- Feature removal: the legacy refund flag in src/refunds.ts is not required by intent. Remove it?

Skipped: 1
- Middle Man: wrapper in src/api.ts is part of the public surface
```
