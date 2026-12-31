---
name: to-plan
description: "Synthesize a request, conversation or spec into one reviewable plan with testable checks, preserving native OpenSpec changes. Use when the user asks to write or revise a plan."
argument-hint: "[--html] [--zenburn | --polar | --paper] [spec-path or change] [out-path]"
---

# To Plan

Input: `$ARGUMENTS`

This skill takes the current conversation context and codebase understanding and produces a plan. Do NOT interview the user; just synthesize what you already know.

Read and apply the [technical decision principles](../codebase-design/references/technical-decisions.md).

Read `Input` above if substituted; otherwise take the text after `to-plan` in the user message. `<skill-dir>` is the directory of this loaded `SKILL.md`.

## Arguments

- `--html` (standalone token) enables Step 4. An explicit `.html` path enables Step 4 and sets only the HTML output path (never Step 3's Markdown path).
- `--zenburn`, `--polar` and `--paper` select the HTML theme for Step 4 (`--zenburn` is the default alias, `--polar` uses `data-theme="polar"` and `--paper` uses `data-theme="paper"`). They do nothing without `--html` or an explicit `.html` path and leave Markdown and OpenSpec outputs unchanged.
- An active OpenSpec change ID or directory selects the native change, not a Markdown output path.
- An existing file path is the input spec; if a path clearly meant as a spec (named as source or under `docs/specs/`) is absent from both the session checkout and `<checkout>` after selection, stop and tell the user.
- A second `.md` path (or a single non-existent `.md` path under `docs/plans/` or phrased as output) sets Step 3's Markdown output path. Any remaining text is topic/slug guidance.

## Process

1. **Select the task checkout before writing.** Reuse the task slug and branch selected for brainstorming. Otherwise use an explicit slug or derive one from the intended plan filename, OpenSpec ID, spec stem or topic: lowercase, replace runs outside `a-z0-9` with `-`, trim `-`, cap at 64 characters. If empty, stop before selecting a checkout or writing files and request only a nonempty ASCII task slug. Do not guess a shared fallback like `plan`.

   Call the Skill tool with "worktree" for this task, using this slug, `--branch` for any known branch, `--plan` for an existing OpenSpec change directory, and `--input` for each other required source (checkout-relative or inside a workspace checkout). Include glossary, glossary map and ADR files edited for this task.

   Apply [Checkout scope](../worktree/references/checkout-scope.md) with the selected `<checkout>`. Plan Markdown and OpenSpec outputs live under `<checkout>`; stop if input versions differ or a plan output escapes `<checkout>`. Keep the original slug even if the output filename changes. Return the task, selected branch, `<checkout>` and checkout-relative plan or change path for `implement`.

2. **Gather context.** Explore the repo to understand the current state of the codebase, if you haven't already. Use the project's domain glossary vocabulary throughout the plan, and respect any ADRs in the area you're touching.

   Read the relevant `GLOSSARY.md` when present (follow `GLOSSARY-MAP.md` for multiple contexts). Read the whole supplied spec, merge newer decisions and preserve every requirement, state, edge case and constraint.

   **OpenSpec:** follow the [native artifacts and scenario IDs](references/openspec.md). Keep the change as the plan. Update only requested artifacts using their schema; put behavior in scenarios, not extra task checkboxes. Report unresolved decisions that block planning instead of guessing. Skip step 3 and the Markdown template. If `--html` was requested, render the change as a read-only view and return the change directory alongside it.

3. **Write the Markdown plan.** Write to `docs/plans/<slug>.md` (creating `docs/plans/` if needed) or an explicit `.md` output path resolved per Checkout scope; stop and ask when that path resolves outside `<checkout>`. Compare canonical paths so Step 3 never overwrites the input spec (fall back to `docs/plans/<slug>-plan.md`, `-plan-2`, ...). If an unrelated plan already exists and was not explicitly passed as output, confirm before overwriting.

4. **Optional HTML copy (`--html` or explicit `.html` path).** Read [the shared shell](../explain-me/references/shell.html) (`<skill-dir>/../explain-me/references/shell.html`) and fill it with a content-faithful free presentation of the plan, following its comments. Keep the same plan facts and IDs as the Markdown plan or native OpenSpec change, including every goal/check ID, decision, check and out-of-scope item; choose headings, order and optional visuals that make it readable. Do not force diagrams or copy Markdown sections. Use only visuals that clarify; for a complex figure, see [the diagram skeletons](../explain-me/references/diagrams.md). Use the selected theme: no attribute for `--zenburn` (the default), `data-theme="polar"` for `--polar`, and `data-theme="paper"` for `--paper`. Keep the HTML self-contained and HTML-escape inserted values everywhere. Run [the shared checker](../explain-me/scripts/check_page.py) after writing HTML (read-only, writes nothing):

   ```sh
   python3 -I -S -B -X utf8 "<skill-dir>/../explain-me/scripts/check_page.py" <path-to-the-html>
   ```

   Fix every error it reports: leftover placeholders or template comments, duplicate or unresolved SVG ids, missing `viewBox` or accessible name, nested `<details>`, external assets, scripts or inline handlers, escaped markup. Review its warnings; warnings do not block saving. If the script cannot run, check those rules by eye and say so.

   - Default path: `docs/reviews/<YYYY-MM-DD>-to-plan-<slug>.html` (create `docs/reviews/` if needed; append `-2`, `-3`, ... if it exists; or use the resolved explicit `.html` path).
   - Never overwrite an existing view. Confirm `docs/reviews/` is git-ignored per Checkout scope; otherwise skip the view and explain.
   - End chat output with one line giving both absolute paths under `<checkout>`, HTML first as a `file://` link.

## Authoring Rules

- **No restatement:** goals say why, behavior says what and checks say how to prove it. State each behavior once across those sections.
- Use one stable ID per observable requirement and a separate ID for each check. Preserve IDs across revisions and give new requirements IDs unused in any prior revision. Link every check to a goal. Cover failure, boundary and preservation cases where relevant. Walk the source once more for omissions.
- Example: `G1 Prevent duplicate refunds` → `C1 (G1) Two simultaneous requests cause exactly one refund`. A checkbox is not evidence.
- Include build sequence only when ordering matters.
- **Tables over prose** for states, edge cases, and decision/trade-off pairs.
- **Stable abstraction level.** Specify contracts, schemas, invariants, and module responsibilities; avoid fragile file paths and code snippets (exception: trim a prototype snippet that encodes a state machine, reducer, schema, or type shape more precisely than prose, and note it came from a prototype).
- **Omit empty optional sections** rather than padding with `"None"`.

### Testing Decisions

When the choice affects coverage and the seams aren't already agreed:

Sketch out the seams at which you're going to test the feature. Existing seams should be preferred to new ones. Use the highest seam possible. If new seams are needed, propose them at the highest point you can. The fewer seams across the codebase, the better - the ideal number is one.

For an unresolved seam, call the Skill tool with "codebase-design". Explain what each option catches and misses, and list the choice as open until confirmed.

For the `Test Seams` section, include:

- Which modules will be tested
- Prior art for the tests (i.e. similar types of tests in the codebase)

## Plan Template

````markdown
# <Title>

> **TL;DR:** <2-4 sentences: problem, chosen approach, and main trade-off.>
> **Door:** Two-way | One-way - <blast radius and reversibility in one clause>
> **Task:** `<original slug>` on `<branch>` *(omit outside Git)*
> **Source spec:** `<path>` *(omit if not derived from a spec)*

## Goals

- G1: <Observable outcome and why it matters>

## Behavior, States & Edge Cases

*(Include a short ASCII state or flow diagram when the feature has states or multi-step transitions.)*

| State / Case | Trigger / Condition | Expected Behavior |
|---|---|---|

## Design & Key Decisions

| Area / Decision | Choice | Why (trade-off or rejected alternative) |
|---|---|---|

*(Follow with brief bullets only for exact API contracts, schema changes, or transaction order that do not fit in the table.)*

## Build Sequence

*(Omit if ordering does not matter.)*

1. <Ordered vertical slice or expand-contract step - verifiable on its own>

## Test Seams

*(Omit if seams are already agreed.)*

- **<Seam name>:** <what it catches; what it misses>

## Rules and Scaling Limits

*(Omit if none. Hard invariants, auth/tenant boundaries, concurrency rules, hot-path scaling limits.)*

## Checks

- [ ] C1 (G1) Must work: <trigger or input -> observable outcome>
- [ ] C2 (G1) Must reject or preserve: <trigger -> observable outcome>

## Out of Scope

- <Explicitly excluded item>

## Open Questions

*(Omit if none. Concrete decisions where colleague feedback is wanted before building.)*
````
