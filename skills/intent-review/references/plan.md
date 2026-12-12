# Plan Review Playbook (`plan` Mode)

Critique a plan, spec, issue or prompt **before** implementation: is the intent unambiguous, does it fit the real codebase, what is its blast radius, and which checks would catch a shallow build. Write for the reader in `SKILL.md` (`Reader Profile`).

## Step 1: Locate the Plan and Extract Intent

1. **Find the plan**, in order: a path or plan named in the request, or pasted text; a plan visible in this conversation; or auto-discovered from active OpenSpec change folders (`openspec/changes/<id>/`, excluding `openspec/changes/archive/`: `proposal.md`, `design.md`, `specs/`, `tasks.md`) and plan files in `docs/plans/`, `plans/` or `.cursor/plans/` - pick the newest candidate across all of them (ask if ambiguous) and confirm any auto-discovered plan with the user before reviewing. Ask before reading outside the repo unless passed. If nothing is found, ask and stop.
2. **Extract:** a Goal List (1 to 8 imperative outcome sentences), the focus area the user is least sure about, and `Out of scope`.
3. **Ask only when needed:** if goals or key boundaries are missing or ambiguous, ask one consolidated question. Otherwise proceed and state assumed defaults.

## Step 2: Ground the Plan in the Codebase

Check the repository directly instead of trusting claims in the plan:

1. **Targets, callers & redundancy:** inspect every route, interface, worker, schema or config the plan touches, plus upstream and downstream callers. Search by domain concept (not just the plan's wording) for existing helpers or behavior that already solve part of this with a smaller blast radius.
2. **Invariants, ADRs & glossary:** load base-revision rules (`SKILL.md` Core Rule 3), `GLOSSARY.md` and `docs/adr/` in the touched area. Record invariants to preserve (tenant scoping, auth checks, idempotency, transaction order, backwards compatibility) and flag only real ADR or terminology conflicts.
3. **Material footprint & scaling:** note only concrete shifts in external I/O, auth/trust, DB schema/writes, files/subprocesses, config/deps, state/concurrency or existing behavior. Estimate Big-O over what `n` counts and count hot-path costs (N+1 calls, extra round trips, wide locks, unbounded memory); propose a cheaper design when risky.
4. **Door & rollout:** classify as a **two-way door** (cheap to revert) or **one-way door** (hard to reverse: destructive migrations, public contract breaks, auth semantics), name the blast radius, flag-off/rollback behavior, failure visibility, and whether a wide refactor needs **expand-contract** sequencing.
5. **Design & test seams:** check whether planned modules stay deep behind small interfaces (deletion test) and whether minimal, high-level public **test seams** are named for `tdd`.
6. **Falsifiable checks:** write concrete positive, negative, boundary, rollback and regression checks so an implementer cannot pass with happy-path or tautological tests.

## Step 3: Emit the Plan Review

````markdown
## In plain words
<3 to 5 system-level sentences: what capability the plan adds, how it changes data flow or boundaries, and the single most important decision to settle before building.>

## Verdict
- **Readiness**: Ready to build | Revise plan first
- **Door**: Two-way | One-way - <blast radius in one clause>
- **Decide before building**: <1 or 2 decisions needing user judgment, or "None">

## Goals and boundaries
1. <goal>
- **Ambiguities an agent would guess at**: None | <unspecified behaviors or edge cases>
- **Out of scope**: <workflows, components or files to leave untouched>
- **Your focus area**: <assessment, or "General pass">

## Fit with the codebase
*(Omit any bullet that has nothing material to report.)*
- **Rules, ADRs & glossary**: <invariants or real conflicts - `path/file.ext`>
- **Material footprint**: <concrete shifts in I/O, auth, schema, state, config or behavior - `path/file.ext` (`symbolName`)>
- **Simpler alternative**: <existing art or smaller design - `path/file.ext` (`symbolName`)>
- **Affected callers**: <upstream and downstream effects - `path/file.ext` (`symbolName`)>
- **Design & test seams**: <module depth and agreed high-level seams for `tdd` - `path/file.ext` (`symbolName`)>
- **Performance & scaling**: <Big-O over what `n` counts and hot-path costs as counts, or a cheaper design>
- **Rollout & diagnostics**: <flag-off behavior, rollback or expand-contract need, failure visibility>

## Checks the implementation must pass
- **Must work**: <input or trigger -> expected outcome>
- **Must reject or preserve**: <blocked, malformed, boundary, rollback and regression cases>

## Prompt for your next session
```text
<5 to 10 self-contained lines with no references back to this chat.
Both cases: ensure the plan is written down so a later `intent-review review` can verify it:
- Single-file plan (its existing path, or `docs/plans/<slug>.md` if only in chat): write into it the goals plus `Out of scope`, `Rules and Scaling Limits`, `Test seams` and `Checks` sections (`- [ ] Must work: ...`, `- [ ] Must reject or preserve: ...`).
- OpenSpec change (`openspec/changes/<id>/`): update its files instead of creating a separate plan file - record goals and `Out of scope` in `proposal.md`, `Rules and Scaling Limits` and `Test seams` in `design.md`, behavioral requirements and edge cases in `specs/`, and `Checks` (`- [ ] Must work: ...`, `- [ ] Must reject or preserve: ...`) in `tasks.md`.
Revise plan first: tell the planning agent which ambiguities to resolve, boundaries and seams to lock, invariants and scaling bounds to keep, and checks to add.
Ready to build: tell the coding agent to implement the plan, with the goals, out-of-scope boundaries, target locations, agreed test seams, constraints and checks to run before `intent-review review`.>
```

*Ask about any boundary, caller or rule for the exact source lines.*
````

## Step 4: Save the Report

Leave the plan untouched. Save the review as Markdown + HTML in `docs/reviews/`, so later `intent-review review` runs never see it in diffs or intent sources:

1. **Exclude first:** if `git check-ignore -q docs/reviews/x` fails, append `docs/reviews/` to the file from `git rev-parse --git-path info/exclude`. Create `<repo root>/docs/reviews/` if needed.
2. **Name:** `docs/reviews/<YYYY-MM-DD>-intent-review-plan-<slug>.md` and `.html` with the same stem. `<slug>` comes from the plan filename, OpenSpec change id or short topic name; lowercase it, replace runs of characters other than `a-z0-9` with `-`, trim `-`, cut to 64 characters (fallback `plan`). If either file exists, append `-2`, `-3` and so on; never overwrite.
3. **Markdown:** a short metadata header, then the review exactly as printed:

   ```markdown
   # Plan review: <plan name or topic>

   - **Date**: <YYYY-MM-DD>
   - **Repository**: <repo root folder name>
   - **Plan**: <path, OpenSpec folder, issue or "chat">
   - **Base**: <short SHA>
   ```

4. **HTML:** fill `<skill-dir>/references/plan-report.html`, following its comments. Same content as the Markdown, nothing added or dropped. HTML-escape all text (`&`, `<`, `>`, `"`), keep the CSP meta tag, and add no scripts or external assets.
5. **Tell the user:** end the chat output with one line giving both paths, the HTML first as a `file://` link with its absolute path.
