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

## Arguments

- `--html` (standalone token) enables Step 4. An explicit `.html` path enables Step 4 and sets only the HTML output path (never Step 3's Markdown path).
- An existing file path is the input spec; if a path clearly meant as a spec (named as source or under `docs/specs/`) does not exist, stop and tell the user.
- A second `.md` path (or a single non-existent `.md` path under `docs/plans/` or phrased as output) sets Step 3's Markdown output path. Any remaining text is topic/slug guidance.

## Process

1. **Gather context.** Explore the repo as needed, use `GLOSSARY.md` vocabulary, and respect `docs/adr/` in the touched area. If a spec file is supplied, read it in full, merge newer decisions from the current conversation, and preserve every requirement, state, edge case, and constraint - compress the format, never drop scope.

2. **Confirm test seams (only when needed).** Skip this step when a supplied spec already names concrete test seams. Otherwise propose the minimal highest-level public seams for `tdd` (prefer existing seams; ideal is one), each with a one-line note on what it catches and what it misses, and confirm them with the user before writing.

3. **Write the Markdown plan.** Derive `<slug>` from the spec filename stem (or short topic name): lowercase, replace runs outside `a-z0-9` with `-`, trim `-`, cap at 64 chars (fallback `plan`). Write to `docs/plans/<slug>.md` (creating `docs/plans/` if needed) or the explicit `.md` output path. Compare canonical paths so Step 3 never overwrites the input spec (fall back to `docs/plans/<slug>-plan.md`, `-plan-2`, ...). If an unrelated `docs/plans/<slug>.md` already exists and was not explicitly passed as output, confirm before overwriting.

4. **Optional HTML copy (`--html` or explicit `.html` path).** Read `<skill-dir>/references/plan.html` and write a self-contained HTML copy with the same content (HTML-escape `&`, `<`, `>`, `"`; no `<script>`, no external assets, CSP meta tag intact; replace any Markdown ASCII diagram with an inline SVG depicting the same states/transitions, keeping `<text>` labels to 2-5 words since SVG text does not wrap).
   - Default path: `docs/reviews/<YYYY-MM-DD>-to-plan-<slug>.html` (create `docs/reviews/` if needed; append `-2`, `-3`, ... if it exists; or use the explicit `.html` path).
   - When writing under `docs/reviews/` inside a git repo, exclude first: if `git check-ignore -q docs/reviews/x` fails, append `docs/reviews/` to `git rev-parse --git-path info/exclude`.
   - End chat output with one line giving both paths, HTML first as a `file://` absolute link.

## Authoring Rules

- **No user-story walls.** Never copy `"As a <actor>, I want <X>, so that <Y>"` lists; compress behaviors into 1-8 Goals, a state/edge-case table, and falsifiable Checks.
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

1. <Imperative outcome sentence (1-8 goals)>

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
