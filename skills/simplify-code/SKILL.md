---
name: simplify-code
description: "Clean up changed code against repo standards and Fowler code smells without changing behavior. Applies refactor-only edits directly, asks before removing features/components, or reports only with --report."
argument-hint: "[--report] [target]"
disable-model-invocation: true
---

# Simplify Code

Input: `$ARGUMENTS`

- `--report`: read-only mode. Find and classify candidates, then print the report without editing files.
- `[target]`: the diff, path, or branch the user named; otherwise the working tree.

This is a behavior-preserving cleanup and standards pass, not a defect review and not a feature change.

## Process

1. **Load repo standards.** Search the repo for every file that documents how code should be written, always including `CODING_STANDARDS.md`, `CONTRIBUTING.md`, `AGENTS.md`, `CLAUDE.md`, `.cursor/rules/`, `GLOSSARY.md`, and ADRs in the touched area when present.
   - **The repo overrides.** A documented repo standard always wins over the smell baseline below.
   - **Skip tooling.** Ignore anything linters, formatters, or typecheckers already enforce.
   - **Hard vs judgment calls.** Documented repo-standard breaches can be hard violations; baseline smells are always judgment calls.
2. **Find candidates.** Check the target diff for violations of documented repo standards and for the twelve-smell baseline (Fowler, *Refactoring*, ch. 3):
   - **Mysterious Name:** a function, variable, or type whose name hides what it does or holds -> rename it; if no honest name comes, the design is murky.
   - **Duplicated Code:** the same logic shape appears in more than one hunk or file in the change -> extract the shared shape and call it from both.
   - **Feature Envy:** a method reaches into another object's data more than its own -> move the method onto the data it envies.
   - **Data Clumps:** the same fields or params keep travelling together -> bundle them into one type.
   - **Primitive Obsession:** a primitive or string stands in for a domain concept -> give the concept its own small type.
   - **Repeated Switches:** the same `switch`/`if`-cascade on the same type recurs across the change -> replace with polymorphism or one shared map.
   - **Shotgun Surgery:** one logical change forces scattered edits across many files -> gather what changes together into one module.
   - **Divergent Change:** one file or module changes for several unrelated reasons -> split so each module changes for one reason.
   - **Speculative Generality:** abstraction, parameters, or hooks added for needs the spec does not have -> delete and inline until a real need appears.
   - **Message Chains:** long `a.b().c().d()` walks the caller should not depend on -> hide the walk behind one method on the first object.
   - **Middle Man:** a class or function that mostly delegates onward -> cut it and call the real target directly.
   - **Refused Bequest:** a subclass or implementer ignores or overrides most of what it inherits -> drop inheritance and use composition.
3. **Classify.**
   - **Refactor-only:** clear repo-standard fixes, deduplication, clearer control flow, inlining a shallow helper, removing dead local structure. Apply directly.
   - **Feature or component removal:** deleting a path, flag, mode, fallback, alias, public behavior, or an unrequested component. Ask first (or list as a note when invoked from `fix-review --yolo`).
4. **Apply in small batches (skip when `--report` is set).** One standard/smell or tightly related group at a time. Run focused tests, typecheck, and lint for the changed area after each batch (full suite only if no focused command exists).
5. **Stop on behavior change.** If a cleanup would change an observable result, contract, error mode, or performance guarantee, stop and report it instead of editing.
6. **Report.** List applied (or `Candidates` under `--report`, distinguishing hard repo-standard breaches from smell judgment calls), asked/noted, and skipped items with the standard or smell name and file.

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
