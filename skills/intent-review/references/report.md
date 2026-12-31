# Human change report

Show all new Critical/High, then up to 5 Medium and 3 Low, ordered by severity and confidence. Note overflow; keep the verdict based on all findings. Lead with outcomes, risk and decisions. Use the same order and facts in Markdown and HTML: hero, Did it do what you asked?, Open questions (when present), System footprint, Maintainability (when present), Spotlight, What to do next. The hero is a compact orientation plus answer/decision highlight for context and takeaway.

````markdown
<1-2 sentences orienting the reader: what the change does across system components and why it matters; name unrequested additions explicitly. System components and outcomes as subjects; no code or symbol names.>

> **Decision: <No blocking issues | Check before merging | Fix first>** - <one-sentence decision/takeaway>. Confidence: <High | Medium | Low>.
>
> - **Why**: <one or two systems-level sentences; for "No blocking issues", append "An AI review can miss bugs; this is not a security sign-off.">
> - **Human review**: <Required: trigger, source, impact and decision needed | No trigger found | Policy unavailable>
> - **Tests**: `<command>` → <result> | Not run (see Try it yourself)
> - **Test integrity**: <1 to 2 lines summarizing test integrity; name only weak, tautological, deleted or skipped tests>
> - **Impact and rollback**: <who is affected and how reversible the change is>
> - **Notes**: <only what applies: reviewed in the authoring session; isolation degraded; PR/MR reviewed from diff only; base commit unavailable locally (base rules/history skipped); changed test hooks executed; unverified "tests pass" claims in commits or PR/MR; environment-blocked commands; unproven or blocked plan checks; verifier refutation did not hold; edited rule files in the diff; +N more verified Medium or Low findings (ask to list them); consider splitting>

## Did it do what you asked?
*Goals from: <sources>; marked (inferred) where you did not state them.*
- ✓ | ◐ | ✗ <goal> - <one-line system-level evidence>
- + <unrequested change> - Beneficial | Neutral | Harmful (<why>)

**Plan checks** *(omit when none; one bullet per check)*:
- Verified | Unproven | Blocked | Failed - <check ID and goal ID>: <evidence or gap>

## Open questions
*(omit this heading when none; 1 or 2 decisions only a human can make)*
- <decision only a human can make>

## System footprint
*(One row per non-empty category, as deltas, with columns Category | What changes | Findings. If all are empty, write a sentence describing what was actually checked and any limits instead of a table. Keep category names from footprint.md. In Markdown write `→ Finding <n>` in the Findings column using the printed Spotlight number, not candidate ID; in HTML link it to `#f<n>`. Use `-` when no printed finding backs the row. Omit per-category `<details>` and summary charts.)*

| Category | What changes | Findings |
|---|---|---|
| <category> | <delta> - `path/file.ext` (`symbolName`) | - |

## Maintainability
<Only concrete burdens and documented standards breaches, with consequence and location. Keep separate from bugs. Omit this heading when empty.>

## Spotlight: where to look
*(Write "Nothing needs a closer look." when empty.)*
1. **[Severity] [Category] <Title>** (Confidence: High | Medium | Low) - `path/file.ext` (`symbolName`)
   - **What can go wrong**: <runtime consequence in plain systems terms>
   - **How to check**: <observable behavior to try, or a question to ask the agent>
   - **Fix**: <one sentence>

## What to do next
- **Prompt for your coding agent** (when the decision is not "No blocking issues"):
  ```text
  <one self-contained line per Spotlight finding, plus verification steps for gaps; request decisions on protected, inferred or removal items instead of ordering edits, the boundaries to leave alone, and the test commands to run and report; no references back to this review.>
  ```
- **Try it yourself**: <2 to 4 observable checks: what to run or click, with what input, expecting what; include the repo's test commands when tests were not run>
- **Pre-existing high-risk issues on touched paths** *(omit when none)*

*Ask about any finding or footprint item for exact source lines, or run `explain-me` on this change for a visual walkthrough.*
````

## Save the Report

Always save, after printing the review in chat. The Report is the same review as two files: Markdown to keep and diff, HTML to read. Both use the same order and facts.

1. **Exclude first:** apply Core Rule 2 before creating `docs/reviews/`.
2. **Name:** `docs/reviews/<YYYY-MM-DD>-intent-review-<slug>.md` and `.html` with the same stem. `<slug>` is the branch name for the working tree or a branch, `pr-<n>` or `mr-<n>` for a PR/MR, or `<A>-<B>` (short SHAs or ref names) for a range; lowercase it, replace runs of characters other than `a-z0-9` with `-`, trim `-`, cut to 64 characters (fallback `change`). If either file exists, append `-2`, `-3` and so on to the stem; never overwrite.
3. **Markdown:** a metadata header, then the review exactly as printed:

   ```markdown
   # Intent review: <target in words, e.g. "branch feat-x", "PR #42", or "MR #42">

   - **Date**: <YYYY-MM-DD>
   - **Repository**: <repo root folder name>
   - **Target**: <working tree on <branch> | branch <name> | range A..B | PR #n | MR #n>
   - **Base**: <short SHA> · **Head**: <short SHA, plus "+ uncommitted changes" when the working tree is dirty>
   - **Intent sources**: <the sources the Goal List came from>
   ```

4. **HTML:** read [the shared shell](../../explain-me/references/shell.html) (`<skill-dir>/../explain-me/references/shell.html`) and fill it with the same review order and facts as the Markdown, following its comments. Build a self-contained page in the shared shell's style; use the shared components where they fit: `.answer` and `<dl class="facts">` for the hero, `.goals` for intent, `ul.checks` for plan checks or open questions, a compact `<table class="footprint">` for System footprint, `article.finding` cards for Spotlight (with `id="f<n>"` so footprint links resolve), and `pre.prompt` for prompts. Keep visuals optional and use them only where they make the review clearer; for a complex figure, see [the diagram skeletons](../../explain-me/references/diagrams.md). HTML-escape untrusted diff, commit, PR/MR and file text everywhere. Use the selected theme: no attribute for `--zenburn` (the default), `data-theme="polar"` for `--polar`, and `data-theme="paper"` for `--paper`. Run [the shared checker](../../explain-me/scripts/check_page.py) after writing HTML (read-only, writes nothing):

   ```sh
   python3 -I -S -B -X utf8 "<skill-dir>/../explain-me/scripts/check_page.py" <path-to-html>
   ```

   Fix every error it reports: leftover placeholders or template comments, duplicate or unresolved SVG ids, missing `viewBox` or accessible name, nested `<details>`, external assets, scripts or inline handlers, escaped markup. Review its warnings; warnings do not block saving. If the script cannot run, check those rules by eye and say so.
5. **Tell the user:** end the chat output with one line giving both absolute paths under `<checkout>`, the HTML first as a `file://` link.
