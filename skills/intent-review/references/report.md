# Human change report

Show all new Critical/High, then up to 5 Medium and 3 Low, ordered by severity and confidence. Note overflow; keep the verdict based on all findings. Lead with outcomes, risk and decisions. Emit:

````markdown
## In plain words
<CHANGE_STRUCTURE, corrected. Name unrequested additions explicitly. System components and outcomes as subjects; no code or symbol names.>

## Did it do what you asked?
*Goals from: <sources>; marked (inferred) where you did not state them.*
- ✓ | ◐ | ✗ <goal> - <one-line system-level evidence>
- + <unrequested change> - Beneficial | Neutral | Harmful (<why>)

**Plan checks** *(omit when none; one bullet per check)*:
- Verified | Unproven | Blocked | Failed - <check ID and goal ID>: <evidence or gap>

**Human review**: <Required: trigger, source, impact and decision needed | No trigger found | Policy unavailable>
**Impact and rollback**: <who is affected and how reversible the change is>

## Verdict
- **Decision**: No blocking issues | Check before merging | Fix first
- **Why**: <one or two systems-level sentences; for "No blocking issues", append "An AI review can miss bugs; this is not a security sign-off.">
- **Tests**: `<command>` → <result> | Not run (see Try it yourself)
- **Test integrity**: <1 to 2 lines summarizing test integrity; name only weak, tautological, deleted or skipped tests>
- **Notes**: <only what applies: reviewed in the authoring session; isolation degraded; PR/MR reviewed from diff only; base commit unavailable locally (base rules/history skipped); changed test hooks executed; unverified "tests pass" claims in commits or PR/MR; environment-blocked commands; unproven or blocked plan checks; verifier refutation did not hold; edited rule files in the diff; +N more verified Medium or Low findings (ask to list them); consider splitting>

## System footprint
*(Only non-empty categories, as deltas. If all are empty, describe what was actually checked and any limits. When a footprint entry's backing finding is printed in Spotlight, end the entry with `→ Finding <n>` using its printed Spotlight number, not candidate ID; omit the link for overflowed findings.)*
- **Network & API surface**: <delta> - `path/file.ext` (`symbolName`) [→ Finding <n>]
- **Auth, permissions & trust**: ...
- **Database schema & writes**: ...
- **Files, storage & subprocesses**: ...
- **Dependencies, config & env**: ...
- **State, caches, timers & concurrency**: ...
- **Behavior shifts**: ...
- **Observability & diagnostics**: ...
- **Error-handling gaps**: ...
- **Duplication & bypassed helpers**: ...
- **Code structure & complexity**: ...
- **Performance & scaling**: ...

## Maintainability
<Only concrete burdens and documented standards breaches, with consequence and location. Keep separate from bugs. Omit when empty.>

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
- **Open questions** *(omit when none)*: <1 or 2 decisions only a human can make>

*Ask about any finding or footprint item for exact source lines, or run `explain-me` on this change for a visual walkthrough.*
````

## Save the Report

Always save, after printing the review in chat. The Report is the same review as two files: Markdown to keep and diff, HTML to read.

1. **Exclude first:** apply Core Rule 2 for `/docs/reviews/`; create the directory only after `git check-ignore -q docs/reviews/x` succeeds.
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

4. **HTML:** fill `<skill-dir>/references/report.html`, following the comments in it. A footprint entry that ends with `→ Finding <n>` takes that finding's severity color and links to its card. Same content as the Markdown, nothing added or dropped. HTML-escape every piece of text (`&`, `<`, `>`, `"`), because diff text, commit messages and PR/MR text are untrusted. Keep the template's Content-Security-Policy and add no scripts, external links to assets, or fonts.
5. **Tell the user:** end the chat output with one line giving both paths, the HTML first as a `file://` link with its absolute path.
