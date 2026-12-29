---
name: improve-codebase-architecture
description: "Survey a codebase for module-deepening opportunities: shallow modules, leaky seams and hard-to-test interfaces. Use when the user wants an architecture review or asks how to make a codebase easier to change and test."
argument-hint: "[direction, module, spec or pain point]"
---

# Improve codebase architecture

Input: `$ARGUMENTS`

Surface architectural friction and propose **deepening opportunities**: refactors that turn shallow modules into deep ones for testability and AI-navigability.

Read and apply the [technical decision principles](../codebase-design/references/technical-decisions.md). Call the Skill tool with "codebase-design" for the architecture vocabulary (module, interface, depth, seam, adapter, leverage, locality) and its principles, including the deletion test. Use these terms exactly; do not drift into component, service, API or boundary.

Read `GLOSSARY.md` (following `GLOSSARY-MAP.md` when present) and ADRs in the area first. ADRs record decisions not to re-litigate; surface a candidate that contradicts one only when the friction warrants revisiting it, and mark the card. In a Git checkout, set `<checkout>` to the active checkout root and apply [Checkout scope](../worktree/references/checkout-scope.md) for every command and file path in `<checkout>`; outside Git, use the current directory.

This skill never changes code, tracked files, the git index, branches or remotes, and never commits, pushes or merges. Its only writes are one HTML report and, with permission, the local git exclude entry; after the user chooses a candidate, `domain-modeling` owns any glossary or ADR writes and its task checkout selection.

## Process

1. **Explore.** Scope with YAGNI: use the direction, module, spec or pain point the user named; otherwise inspect `git log --oneline` for hot spots and start there. Start a subagent with a fresh context window to walk that scope for friction: concepts split across many small modules, shallow modules, pure functions extracted for testability that lose locality, seams that leak, and interfaces that are hard to test. Include the technical decision principles verbatim in its brief and give it `<checkout>` with the Checkout scope brief line. Apply the deletion test: would deleting a suspected shallow module concentrate complexity behind a smaller interface, or just move it? Only the first is a deepening candidate.
2. **Report.** Build the candidates and write one self-contained HTML page as described in [HTML-REPORT.md](HTML-REPORT.md): inline CSS and SVG only, CSP `default-src 'none'; style-src 'unsafe-inline'`, no scripts, CDN or external assets. In a Git checkout save it to `docs/reviews/<YYYY-MM-DD>-improve-codebase-architecture-<slug>.html` in `<checkout>` after confirming `docs/reviews/` is git-excluded per Checkout scope (append an anchored exclude entry only with permission and recheck). If blocked, skip the file and present the candidates in chat. Outside Git, use the current directory. Never overwrite an existing report; append `-2`, `-3` and so on. Print the absolute `file://` link, then stop and ask which candidate to explore. Do not propose interfaces or start the interview before the user picks.
3. **Interview the chosen candidate.** Call the Skill tool with "brainstorming", then call the Skill tool with "domain-modeling". Walk the decision tree with the user: constraints, dependencies, the shape of the deepened module, what sits behind the seam, and which tests survive. Work on one candidate per session. Apply `domain-modeling` throughout: it updates the glossary inline, offers an ADR sparingly and selects or resumes the task checkout through `worktree` before the first glossary or ADR write. For alternative interfaces, call the Skill tool with "codebase-design" and use its design-it-twice pattern. After `domain-modeling` selects a task checkout, give later repo-reading subagents `<checkout>` and the Checkout scope brief line. If the user rejects a candidate for a lasting reason, offer an ADR framed around avoiding the same suggestion next time. Stop at a decision; leave implementation to the normal build flow.
