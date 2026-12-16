---
name: to-plan
description: "Turn a to-spec file and/or the current conversation into a concise, human-reviewable and LLM-buildable plan in docs/plans/<slug>.md (with optional --html shareable view)."
argument-hint: "[--html] [spec-path] [out-path]"
disable-model-invocation: true
---

# To Plan

Input: `$ARGUMENTS`

Turn a `to-spec` file and/or the current conversation into a concise plan that a colleague can review in minutes and a coding agent (`implement`, `tdd`, `intent-review`) can execute directly. Do NOT interview the user; synthesize what is already known and list unresolved gaps under `Open Questions`.

Read `Input` above if substituted; otherwise take the text after `to-plan` in the user message. `<skill-dir>` is the directory of this loaded `SKILL.md`.

## Process

1. **Gather context.**
   - **Spec file supplied** (passed as an argument or named in the request): read it in full and merge any newer decisions from the current conversation. Preserve every requirement, state, edge case, and constraint - compress the format, never drop scope. Skip step 2 (seams were already checked in `to-spec`).
   - **No spec file supplied** (from current conversation only): explore the repo as needed. Use `GLOSSARY.md` vocabulary and respect `docs/adr/` in the touched area.

2. **Confirm test seams (only when no spec file was supplied).** Propose the minimal highest-level public seams for `tdd` (prefer existing seams; ideal is one), each with a one-line note on what it catches and what it misses, and confirm them with the user before writing.

3. **Write the Markdown plan** to `docs/plans/<slug>.md` (creating `docs/plans/` if needed), or to the output path the user passed. Never overwrite the input spec file - if the resolved path equals the input file, write to `docs/plans/<slug>-plan.md` instead.

4. **Optional HTML copy (`--html` only).** Read `<skill-dir>/references/plan.html` and write a self-contained HTML copy with the same content (HTML-escaped, no `<script>`, no external assets, CSP meta tag intact; render state/flow diagrams as clean inline SVG where helpful).
   - Default path: `docs/reviews/<YYYY-MM-DD>-to-plan-<slug>.html` (append `-2`, `-3`, ... if it exists; or use an explicit `.html` path if passed).
   - Exclude first when writing under `docs/reviews/`: if `git check-ignore -q docs/reviews/x` fails, append `docs/reviews/` to `git rev-parse --git-path info/exclude`.
   - End chat output with one line giving both paths, the HTML first as a `file://` absolute link.

## Authoring Rules

- **No user-story walls.** Never copy `"As a <actor>, I want <X>, so that <Y>"` lists; compress behaviors into Goals, a state/edge-case table, and falsifiable Checks.
- **Tables over prose** for states, edge cases, and decision/trade-off pairs.
- **Stable abstraction level.** Specify contracts, schemas, invariants, and module responsibilities; avoid fragile file paths and code snippets (exception: trim a prototype snippet that encodes a state machine, reducer, schema, or type shape more precisely than prose, and note it came from a prototype).
- **Omit empty optional sections** rather than padding with `"None"`.

## Plan Template

````markdown
# <Title>

> **TL;DR:** <2-4 sentences: problem, chosen approach, and main trade-off.>
> **Door:** Two-way | One-way - <blast radius and reversibility in one clause>
> **Source spec:** `<path>` *(omit if not derived from a spec)*

## Goals

1. <Imperative outcome sentence>

## Behavior, States & Edge Cases

*(Include a short ASCII state or flow diagram when the feature has states or multi-step transitions.)*

| State / Case | Trigger / Condition | Expected Behavior |
|---|---|---|

## Design & Key Decisions

| Area / Decision | Choice | Why (Trade-off) |
|---|---|---|

*(Follow with brief bullets only for exact API contracts, schema changes, or transaction order that do not fit in the table.)*

## Build Sequence

1. <Ordered vertical slice or expand-contract step - verifiable on its own>

## Test Seams

- **<Seam name>:** <what it catches; what it misses>

## Rules and Scaling Limits

*(Omit if none. Hard invariants, auth/tenant boundaries, concurrency rules, hot-path scaling limits.)*

## Checks

- [ ] Must work: <trigger or input -> observable outcome>
- [ ] Must reject or preserve: <blocked, malformed, boundary, rollback, or regression case>

## Out of Scope

- <Explicitly excluded item>

## Open Questions

*(Omit if none. Concrete decisions where colleague feedback is wanted before building.)*
````
