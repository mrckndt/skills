---
name: simplify-code
description: "Simplify changed code against repo standards and Fowler code smells without changing behavior. Report only with --report."
argument-hint: "[--report] [target]"
disable-model-invocation: true
---

# Simplify Code

Input: `$ARGUMENTS`

- `--report`: read-only mode. Find and classify candidates, then print the report without editing files.
- `[target]`: the diff, path, or branch the user named. Default to the working tree only when invoked standalone.
- When called by another skill, use its checkout, explicit diff, restrictions and decisions. Read surrounding code for context but edit only the supplied changes, not entire files. Skip and report any changes you cannot isolate. An empty target means no work.

This is a behavior-preserving cleanup and standards pass, not a defect review and not a feature change.

Read and apply the [technical decision principles](../codebase-design/references/technical-decisions.md).

## Process

1. In the selected checkout, use [shared criteria](references/criteria.md). Check the target diff against documented repo standards and all [twelve Fowler smells](references/smells.md). Apply the [human-review policy](../intent-review/references/policy.md) to each proposed remedy. `--report` never edits.
2. Keep only improvements that demonstrably reduce a concrete maintenance burden. Prefer the smallest local change. Similar syntax alone does not justify abstraction. If nothing qualifies, make no edits.
3. **Classify.**
   - **Refactor-only:** apply only unprotected improvements, never under `--report`. Hold protected changes for a person; skip and list in unattended mode.
   - **Feature or component removal:** deleting a path, flag, mode, fallback, alias, public behavior, or an unrequested component. Ask first (or list as a note when invoked from `fix-review --yolo`).
4. **Apply in small batches (skip when `--report` is set).** One standard/smell or tightly related group at a time. Run focused tests, typecheck, and lint for the changed area after each batch. Leave final verification and commits to the caller. When standalone, run the full suite if no focused command exists.
5. **Stop on behavior change.** If a cleanup would change an observable result, contract, error mode, or performance guarantee, stop and report it instead of editing.
6. **Report.** Separate documented violations from judgment calls. List applied (or candidates under `--report`), held and skipped items with location, concrete consequence and verification. Never commit in a reviewer's place.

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
- Feature removal: the legacy refund flag in src/refunds.ts is not required by intent. Remove it?

Skipped: 1
- Middle Man: wrapper in src/api.ts is part of the public surface
```
