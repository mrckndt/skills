# Plan Review Playbook (`plan` Mode)

Critique a plan, spec, issue or prompt **before** implementation: is the intent unambiguous, does it fit the real codebase, what is its blast radius, and which checks would catch a shallow build. Write for the reader in `SKILL.md` (`Reader Profile`).

## Step 1: Locate the Plan and Extract Intent

1. **Find the plan**, in order: a path or plan named in the request, or pasted text; a plan visible in this conversation; or auto-discovered from the **plan locations** in `SKILL.md` - pick the newest candidate across all of them (ask if ambiguous) and confirm any auto-discovered plan with the user before reviewing. Ask before reading outside the repo unless passed. If nothing is found, ask and stop.
2. **Extract:** every goal, associated check, focus area and `Out of scope`. Preserve IDs. For OpenSpec, use the [native artifacts and scenario IDs](../../to-plan/references/openspec.md). Flag requirements with no meaningful check.
3. **Ask only when needed:** if goals or key boundaries are missing or ambiguous, ask one consolidated question. Otherwise proceed and state assumed defaults.

## Step 2: Ground the Plan in the Codebase

Check the repository directly instead of trusting claims in the plan:

1. **Targets, callers & redundancy:** inspect every route, interface, worker, schema or config the plan touches, plus upstream and downstream callers. Search by domain concept (not just the plan's wording) for existing helpers or behavior that already solve part of this with a smaller blast radius.
2. **Invariants, policy, ADRs & glossary:** apply [policy.md](policy.md) at `<base>` (for `Human review` verdict triggers as well as repo rules), and read `GLOSSARY.md` and `docs/adr/` in the touched area. Record invariants to preserve (tenant scoping, auth checks, idempotency, transaction order, backwards compatibility) and flag only real ADR or terminology conflicts.
3. **Material footprint & scaling:** note only concrete shifts in external I/O, auth/trust, DB schema/writes, files/subprocesses, config/deps, state/concurrency, error handling (partial writes, swallowed errors, fallback semantics) or existing behavior. Flag scaling risks and hot-path costs as counts (superlinear paths, N+1 calls, extra round trips, wide locks, unbounded memory; when scaling is non-linear or risky, use plain-text Big-O like `O(n^2)` and say what `n` counts); propose a cheaper design when risky.
4. **Door & rollout:** classify as a **two-way door** (cheap to revert) or **one-way door** (hard to reverse: destructive migrations, public contract breaks, auth semantics), name the blast radius, flag-off/rollback behavior, failure visibility, and whether a wide refactor needs **expand-contract** sequencing.
5. **Design & test seams:** check whether planned modules stay deep behind small interfaces (internals changeable without breaking callers) and whether minimal, high-level public **test seams** are named for `tdd`.
6. **Falsifiable checks:** write concrete positive, negative, boundary, rollback and regression checks so an implementer cannot pass with happy-path or tautological tests.

## Step 3: Emit the Plan Review

Write the review for the reader in `SKILL.md` (`Reader Profile`). Use the same light content spine for Markdown and HTML: a plain-language orientation and takeaway first, then readiness and what a person must decide, then the evidence that supports the decision. Choose headings, order and visual forms to fit the plan; this playbook does not prescribe fixed Markdown sections, HTML sections, placeholders or a class recipe. Use shared shell components only where they make the plan easier to read.

Report readiness, the decision and what a person must decide together. Cover this light content spine, omitting an item only when it has nothing material to report:

- **Plain-language orientation and takeaway:** 1-2 system-level sentences on what capability the plan adds, how it changes data flow or boundaries, and the single most important consequence to settle before building. Lead with the answer; do not repeat it elsewhere.
- **Readiness and decisions:** Ready to build | Revise plan first; Door (Two-way | One-way - blast radius in one clause); Human review (`Required: reason and decision` | `No trigger found` | `Policy unavailable`); Decide before building (1 or 2 decisions needing user judgment, or "None").
- **Goals, boundaries and fit with the codebase:** preserve goal IDs and stated `Out of scope` items; name ambiguities an agent would guess at and your focus-area assessment; report only material codebase-fit findings (rules, ADRs and glossary; material footprint; simpler alternative; affected callers; design and test seams; performance and scaling; rollout and diagnostics) with concise trailing locations.
- **Checks and open questions:** concrete positive, negative, boundary, rollback and regression checks the implementation must pass. Put decisions a human must settle before building under **Open questions** and omit that part when there are none. A checkbox is not evidence.
- **Optional next-session prompt:** include when it helps the reader hand off the next step. Write 5 to 10 self-contained lines with no references back to this chat:
  - Single-file plan (its existing path, or `docs/plans/<slug>.md` if only in chat): preserve goal IDs, `Out of scope`, relevant limits and optional test seams. Link observable checks to goals (`- [ ] C1 (G1) Must work: ...`).
  - OpenSpec change (`openspec/changes/<id>/`): name the active change. Keep requirements and acceptance scenarios in the native specs, implementation progress in the tracked tasks. Suggest artifact edits only if revision is needed. Never request a parallel plan or a duplicate checklist.
  - Revise plan first: tell the planning agent which ambiguities to resolve, boundaries and seams to lock, invariants and scaling bounds to keep, and checks to add.
  - Ready to build: tell the coding agent to implement the plan, with the goals, out-of-scope boundaries, target locations, agreed test seams, constraints and checks to run before `intent-review review`.

Keep every fact, ID, location and check the reader needs to act; cut repetition. Ask about any boundary, caller or rule for the exact source lines.

## Step 4: Save the Report

Leave the plan untouched. Save the review as Markdown + HTML in `docs/reviews/`, so later `intent-review review` runs never see it in diffs or intent sources:

1. **Exclude first:** apply Core Rule 2 before creating `docs/reviews/`.
2. **Name:** `docs/reviews/<YYYY-MM-DD>-intent-review-plan-<slug>.md` and `.html` with the same stem. `<slug>` comes from the plan filename, OpenSpec change id or short topic name; lowercase it, replace runs of characters other than `a-z0-9` with `-`, trim `-`, cut to 64 characters (fallback `plan`). If either file exists, append `-2`, `-3` and so on; never overwrite.
3. **Markdown:** a short metadata header, then the review in the light content spine:

   ```markdown
   # Plan review: <plan name or topic>

   - **Date**: <YYYY-MM-DD>
   - **Repository**: <repo root folder name>
   - **Plan**: <path, OpenSpec folder, issue or "chat">
   - **Base**: <short SHA>
   ```

4. **HTML:** read [the shared shell](../../explain-me/references/shell.html) (`<skill-dir>/../explain-me/references/shell.html`) and fill it with the same facts and light content spine as the Markdown, following its comments. Choose headings, flow and optional visuals that fit the plan; do not copy Markdown headings or force a diagram. Use the selected theme: no attribute for `--zenburn` (the default), `data-theme="polar"` for `--polar`, and `data-theme="paper"` for `--paper`. Use the shared shell's visual forms only where they help; for a complex figure, see [the diagram skeletons](../../explain-me/references/diagrams.md). Keep the HTML self-contained and HTML-escape inserted values. Run [the shared checker](../../explain-me/scripts/check_page.py) after writing HTML (read-only, writes nothing):

   ```sh
   python3 -I -S -B -X utf8 "<skill-dir>/../explain-me/scripts/check_page.py" <path-to-the-html>
   ```

   Fix every error it reports: leftover placeholders or template comments, duplicate or unresolved SVG ids, missing `viewBox` or accessible name, nested `<details>`, external assets, scripts or inline handlers, escaped markup. Review its warnings; warnings do not block saving. If the script cannot run, check those rules by eye and say so.
5. **Tell the user:** end the chat output with one line giving both absolute paths under `<checkout>`, the HTML first as a `file://` link.
