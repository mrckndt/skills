# Walkthrough Playbook (`explain` Mode)

Build a clear, visual runtime walkthrough of a component, workflow, algorithm, data model or change, grounded in the real source and written for `SKILL.md` (`Reader Profile`). This is a guided tour, not a verdict (`intent-review review` covers full footprint and verified findings).

## Step 1: Locate and Trace From Source

1. **Target:** a component, file, symbol, workflow, algorithm, diff, range or PR. Resolve changes with `SKILL.md` Step 2; otherwise locate directly. With no target and no current changes, ask one question.
2. **Trace real code:** follow actual execution, data flow or structure from trigger to outcome. Cover at least one normal path and one failure, blocked or boundary path. For a change, focus on before vs. after.
3. **Check claims & costs:** use `GLOSSARY.md` vocabulary when present. Flag verified discrepancies between runtime behavior and comments, docs, commits or PR claims. State scaling or I/O costs where they matter (plain Big-O over what `n` counts; flag `O(n^2)` and N+1).
4. **Stay readable:** make system components, state and data flows the subjects of sentences; define practical mechanisms in one short clause on first use; put exact locations at the end of a line as trailing reference tags; skip code dumps unless asked.

## Step 2: Pick the Shape and Visuals

Organize the walkthrough to fit the topic - do **not** force every explanation into a fixed set of headings. Choose only the sections and visuals that make this topic click:

- **Inline SVG diagrams** (preferred for flows, architecture, state machines, sequence paths and before/after comparisons):
  - One concept per diagram: 2 or 3 focused figures beat one dense diagram.
  - Keep SVG labels to 2-5 words (SVG text does not wrap) and put prose beside or below in HTML.
  - Size every `<svg>` with `viewBox="0 0 W H"` and generous padding so text never clips or overlaps; use the shell's CSS classes (`box`, `box-info`, `box-ok`, `box-warn`, `box-bad`, `edge`, `label`, `sublabel`) and its `<defs>` arrow marker with a unique `id` per `<svg>` (for example `arr-1`, `arr-2`) so light and dark modes work automatically and diagrams never collide.
  - Never fake boxes-and-arrows with HTML `<div>` layouts: inline SVG owns diagrams; HTML owns prose, tables, cards and callouts.
- **HTML primitives** where clearer than prose: `.split` for before/after or normal-vs-failure side-by-side, `<table>` for state transitions or rule matrices, `.callout` for gotchas or claim-vs-code discrepancies, `<details>` for deeper branch traces or "What happens when...?" Q&A.

## Step 3: Save HTML and Summarize in Chat

Save the visual walkthrough in `docs/reviews/`, so later `intent-review review` runs never see it in diffs or intent sources:

1. **Exclude first:** if `git check-ignore -q docs/reviews/x` fails, append `docs/reviews/` to the file from `git rev-parse --git-path info/exclude`. Create `<repo root>/docs/reviews/` if needed.
2. **Name:** `docs/reviews/<YYYY-MM-DD>-intent-review-explain-<slug>.html`. `<slug>` comes from the topic, component or change; lowercase it, replace runs of characters other than `a-z0-9` with `-`, trim `-`, cut to 64 characters (fallback `walkthrough`). If the file exists, append `-2`, `-3` and so on; never overwrite.
3. **Write HTML:** wrap the walkthrough in `<skill-dir>/references/explain.html`, following its comments. HTML-escape all text from code, docs and PRs, keep the CSP meta tag, and add no scripts or external assets.
4. **Chat reply:** print a concise 3 to 6 sentence plain-words summary (plus any verified discrepancy or key failure mode), the clickable `file://` absolute link to the HTML file, and offer drill-downs (for a change, point to `intent-review review` for full footprint and verified findings).
