---
name: simplify-code
description: "Clean up recently changed code without changing behavior: remove duplication, dead structure and over-generalization. Refactor-only changes apply directly; removing a feature or unrequested component asks first. Use after a fix loop or when the user asks to simplify a diff."
argument-hint: "[target]"
disable-model-invocation: true
---

# Simplify Code

Input: `$ARGUMENTS`

Target: the diff, path or branch the user named; otherwise the working tree. Read the repo's rules, glossary and ADRs first.

This is a cleanup pass, not a defect review and not a feature change. It never runs inside `fix-review`.

## Process

1. **Find candidates.** Match the change against the twelve-smell baseline in the `code-review` skill: duplicated code, mysterious names, feature envy, data clumps, primitive obsession, repeated switches, shotgun surgery, divergent change, speculative generality, message chains, middle man and refused bequest. Skip anything tooling already enforces.
2. **Classify.**
   - **Refactor-only** - deduplication, clearer control flow, inlining a shallow helper, removing dead local structure. Apply directly.
   - **Feature removal** - deleting a path, flag, mode, fallback, alias, public behavior or an unrequested component. Ask first.
3. **Apply in small batches.** One smell or one tightly related group at a time. Run the focused tests, typecheck and lint for the changed area after each batch. Do not run the full repository suite unless the repo has no focused command.
4. **Stop on behavior change.** If a cleanup would change an observable result, a contract, an error mode or a performance guarantee, it is not a cleanup. Stop and report it.
5. **Report.** List applied, asked and skipped candidates. Name the smell and the file for each.

## Safety

- Never push, open a PR, merge or rewrite history.
- Never add a feature, a flag, a public abstraction layer or a configuration option. Extracting a private shared helper to remove duplication is allowed.
- Never widen scope beyond the target.
- Never remove tests, weaken assertions or delete a guard as "cleanup".
- Never remove a feature or an unrequested component without explicit approval. Ask, and wait for the answer.

## Output

A short report:

```text
Applied: 3
- Duplicated Code: extracted the shared refund lookup
- Speculative Generality: inlined the unused options parameter
- Message Chains: hid the refund -> payment -> customer walk

Asked: 1
- Feature removal: the legacy refund flag is not required by the stated intent. Remove it?

Skipped: 2
- Primitive Obsession: outside the target
- Middle Man: the wrapper is part of the public surface
```
