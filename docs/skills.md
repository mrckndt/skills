# Skill reference

Human reference for every skill in this repository: what it does, which arguments it accepts and how skills call each other. Each entry links to the full agent instructions in `SKILL.md`. For the stage map and recommended combinations, see [Workflows](workflows.md).

**Calling skills:** `/skills:<name>` with the Claude Code plugin, `/<name>` for Claude Code directory installs and Cursor/Grok Build, and `@<name>` in OpenCode. Text in `[brackets]` below is optional; `<angle brackets>` names a value.

## worktree

`<task> [--branch <branch>] [--base <ref>] [--existing] [--linked] [--accept-task-input] [--directory <folder>] [--plan <path>] [--input <path>] [--allow-exclude] [--remove <branch>] [--keep-branch]`

Creates, resumes or removes an isolated Git worktree checkout. New checkouts live in `.worktrees/<slug>` at the main checkout root; the session cwd and client branch badge stay unchanged. A checkout is a location, not permission to edit or publish.

On creation, gitignored files matching `.worktreeinclude` in the main checkout root are copied into the new checkout when they are also ignored there; a copy failure rolls back the new checkout and any branch it created. A session already started in a host-created or manually created worktree uses that checkout as its session checkout; keep one lifecycle owner per task. Explicit `--remove` cleans up one named checkout and its merged branch.

- `--branch <branch>`: use this branch instead of the project convention or `feat/<slug>`.
- `--base <ref>`: base for a new branch when the session is on a non-default branch.
- `--existing`: require the local branch to already exist.
- `--linked`: require a linked worktree and refuse when the branch is checked out in the main checkout.
- `--accept-task-input`: accept the task checkout's version when an input differs, changed since branching or is dirty.
- `--directory <folder>`: custom checkout folder. Without the shared exclude entry, the helper asks for permission.
- `--plan <path>`: plan file or OpenSpec change directory used to locate and verify the task checkout.
- `--input <path>`: required input file to verify against the task checkout; repeatable.
- `--allow-exclude`: grant the local Git exclude entry for `/.worktrees/` when using a custom directory.
- `--remove <branch>`: remove a clean linked checkout for the branch and delete its local branch when merged into the default branch.
- `--keep-branch`: keep the local branch when using `--remove`.

**Called by:** writer skills such as `to-plan`, `implement`, `intent-review-fix`, `simplify-code`, `diagnosing-bugs` and `domain-modeling`.

**Full instructions:** [SKILL.md](../skills/worktree/SKILL.md)

## codebase-design

No arguments.

Shared vocabulary and principles for designing deep modules: module, interface, depth, seam, adapter, leverage and locality, plus the deletion test and the [Design It Twice](../skills/codebase-design/DESIGN-IT-TWICE.md) pattern for exploring alternative interfaces.

**Called by:** `improve-codebase-architecture` and agents designing or restructuring code.

**Full instructions:** [SKILL.md](../skills/codebase-design/SKILL.md)

## brainstorming

No arguments.

Relentlessly interviews the user to stress-test a plan, decision or idea. Works a design tree in rounds, asking the whole current frontier with recommended answers and waiting for replies. Writes no files.

**Called by:** `brainstorming-with-docs` and `improve-codebase-architecture`.

**Full instructions:** [SKILL.md](../skills/brainstorming/SKILL.md)

## brainstorming-with-docs

No arguments.

Applies `brainstorming` and `domain-modeling` together throughout the interview, recording terms in `GLOSSARY.md` and decisions in ADRs as they settle. Selects a task checkout only at the first doc write.

**Calls:** `brainstorming`, `domain-modeling`.

**Full instructions:** [SKILL.md](../skills/brainstorming-with-docs/SKILL.md)

## domain-modeling

No arguments.

Actively builds and sharpens the project domain model: challenges terms, invents edge-case scenarios and writes `GLOSSARY.md` and ADRs at the moment they crystallise. Selects a task checkout before the first doc write.

**Calls:** `worktree` when writing docs in a Git repository.

**Full instructions:** [SKILL.md](../skills/domain-modeling/SKILL.md)

## to-plan

`[--html] [--zenburn | --polar | --paper] [spec-path or change] [out-path]`

Synthesizes the current conversation and codebase understanding into one reviewable plan with observable goals (`G1`, `G2`, ...) and linked checks (`C1`, `C2`, ...) in `docs/plans/<slug>.md`. Does not interview the user. OpenSpec changes stay native instead of becoming a Markdown plan. The optional HTML view uses the shared HTML shell and read-only page checker.

- `--html`: also render an HTML copy of the plan using the shared shell.
- `--zenburn`, `--polar`, `--paper`: select the HTML theme (Zenburn default, Polar or Paper); ignored without HTML and leaves Markdown and OpenSpec outputs unchanged.
- OpenSpec change ID or directory: update the native OpenSpec artifacts and skip the Markdown template.
- Existing file path: input spec to plan from.
- `.md` output path or a second `.md` path: set the Markdown plan path.
- `.html` path: sets the HTML output path and enables the shared-shell HTML copy.
- Remaining text: topic or slug guidance.

**Calls:** `worktree`.

**Full instructions:** [SKILL.md](../skills/to-plan/SKILL.md)

## implement

`[--no-simplify] [task, branch, plan or spec]`

Implements defined work from a request, plan, spec, tickets or OpenSpec change. Used directly only when the user explicitly asks for a build without review and bounded repairs; prefer `implement-fix` for defined work. Selects the task checkout, reads the work, calls `tdd` before changing behaviour, calls `simplify-code` once before final verification, verifies every requirement and check, commits on the task branch and writes a compact builder evidence record to a git-ignored folder (or reports its omission).

- `--no-simplify`: skip the single `simplify-code` pass. Final verification still runs.
- Remaining text: task, branch, plan, spec or OpenSpec change to implement.

**Calls:** `worktree`, `tdd`, `simplify-code`. It is the only skill that calls `simplify-code` automatically; for any other change, run `simplify-code` on your own before the final review, or follow it with another review round.

**Called by:** `implement-fix`.

**Full instructions:** [SKILL.md](../skills/implement/SKILL.md)

## tdd

No arguments.

Reference for test-driven development: the red-green loop, what makes a test worth keeping, where tests go, anti-patterns and the rules of the loop. Its shared defaults (see it fail, ten runs for timing-dependent tests, no retries, decision-only comments, stale-doc updates) also reach fixers through repair briefs.

**Called by:** `implement` before behaviour changes.

**Full instructions:** [SKILL.md](../skills/tdd/SKILL.md)

## implement-fix

`[--no-simplify] [--max-rounds <1|2>] [task, branch, plan or spec] [scope or instructions]`

The model-invoked default for defined work. Runs `implement`, checks the resulting clean committed feature branch and its builder evidence head, then runs `intent-review-fix` on the same checkout with that evidence. Reports the last reviewed head, final `HEAD` and clean-tree state. A wrapper only: it never edits code, creates checkouts, pushes or merges itself.

- `--no-simplify`: forwarded to `implement`; skips its single `simplify-code` pass.
- `--max-rounds <1|2>`: forwarded to `intent-review-fix`; default 1, maximum 2.
- Remaining text: forwarded as the implementation task and as intent source or scope.

**Calls:** `implement`, then `intent-review-fix`.

**Full instructions:** [SKILL.md](../skills/implement-fix/SKILL.md)

## field-test

`[--checkout <path>] [--verify-findings] [--plan-only] [--artifact <path>] [revision] [scope or instructions]`

Report-only field test of a frozen user-facing artifact in a disposable, container-first sandbox. Plans coverage to an adversarial floor with a self-check, runs the artifact through public surfaces as a user would, records typed scenarios and runs with a `go`, `no-go`, `inconclusive` or `no-surface` verdict, runs a fresh proof read for high-risk work, cleans up every created resource and writes `docs/reviews/YYYY-MM-DD-field-test-<slug>.md`. Never edits product source or Source of Truth documents.

- `--checkout <path>`: absolute checkout root to test; also the project root.
- `--verify-findings`: reproduce each candidate failure in fresh-context verifier subagents before reporting.
- `--plan-only`: write the coverage plan and self-check, then stop before build or execution.
- `--artifact <path>`: test a supplied artifact copied into the sandbox; records its digest and any declared source revision.
- `[revision]`: branch, tag or commit to test; default is the checkout's current commit.
- `[scope or instructions]`: limit product surfaces, narrow scope or add goals and cases.

**Called by:** `field-test-fix`.

**Full instructions:** [SKILL.md](../skills/field-test/SKILL.md)

## field-test-fix

`[--checkout <path>] [--verify-findings] [--max-rounds <1|2>] [--artifact <path>] [revision] [scope or instructions]`

Runs `field-test` against a linked task checkout, repairs Confirmed Defects through `diagnosing-bugs`, re-verifies failed and affected cases in fresh context, carries only provably unaffected observations and, for high-risk work, runs a fresh proof read on the final verification record. Holds protected changes for human direction and never pauses mid-run for approval. A repair commit leaves the new head unreviewed until a review round covers it (see [Reviewed head](workflows.md#reviewed-head)).

- `--checkout <path>`: optional checkout to test; resolved to an absolute path before checkout selection.
- `--verify-findings`: forwarded to `field-test`.
- `--max-rounds <1|2>`: repair rounds; default 1, maximum 2.
- `--artifact <path>`: forwarded to `field-test`.
- `[revision]` and `[scope or instructions]`: forwarded to `field-test`; a supplied revision must match an existing task branch head.

**Calls:** `worktree`, `field-test`, `diagnosing-bugs`.

**Full instructions:** [SKILL.md](../skills/field-test-fix/SKILL.md)

## diagnosing-bugs

`[--full] [bug description]`

Diagnosis loop for hard bugs and performance regressions, starting from the reported symptom. Standalone runs select a task checkout and use the short path; embedded calls from other skills use the caller's checkout and rules through the Embedded repair section. Does not call `simplify-code`; standalone runs end with a one-line Cleanup verdict (`Recommended`, `Optional` or `Not needed`) for the repair diff.

- `--full`: run the full investigation instead of the short path.
- `[bug description]`: symptom, failing command, error or slowdown.

**Calls:** `worktree` (standalone runs).

**Called by:** `intent-review-fix` and `field-test-fix` (Embedded repair).

**Full instructions:** [SKILL.md](../skills/diagnosing-bugs/SKILL.md)

## intent-review

`[plan | review] [--with-tests] [--handoff] [--zenburn | --polar | --paper] [target] [scope or instructions]`

Read-only systems-level critique for intent drift, System Footprint shifts and verified correctness, scaling, security and test-integrity defects. Plan mode checks a plan before coding and writes a content-first Markdown + HTML report pair; change review is the default when changes or a target exist and writes answer-first Markdown + HTML pairs with the hero, intent, open questions, compact footprint table and Spotlight in order. HTML uses the shared shell, the selected theme and the shared read-only page checker. Writes git-excluded report pairs to `docs/reviews/` unless `--handoff` is set.

- `plan`: plan review mode with a light content spine and free structure.
- `review`: change review mode.
- `--with-tests`: run tests as evidence in review mode.
- `--handoff`: review-only, non-interactive machine contract on stdout; writes nothing and ignores theme flags. Plan mode rejects it.
- `--zenburn`, `--polar`, `--paper`: select the saved HTML theme (Zenburn default, Polar or Paper); ignored for Markdown and `--handoff`.
- `[target]`: branch, diff, range, PR/MR, path, plan or spec.
- `[scope or instructions]`: focus areas, exclusions or requested checks.
- A standalone `explain` token points to `explain-me` instead of reviewing.

**Called by:** `intent-review-fix` (fresh reviewer running `intent-review review --handoff`).

**Full instructions:** [SKILL.md](../skills/intent-review/SKILL.md)

## bug-review

`[--uncommitted | --base <branch> | --commit <sha> [--title <title>] | --range <A..B|A...B> | <instructions>] [--spec <path>]`

Quick, independent, report-only check for bugs introduced by a change. Uses one fresh read-only reviewer and reports every finding with priority, location and rule citation. Never edits, stages, commits, fetches or fixes.

- `--uncommitted`: staged and unstaged changes against HEAD plus non-ignored untracked files.
- `--base <branch>`: working tree against its merge base with the branch.
- `--commit <sha>`: one commit's changes; `--title <title>` adds context.
- `--range <A..B>` or `<A...B>`: merge base of A and B to B.
- `--spec <path>`: intended behaviour from a named plan or OpenSpec change.
- `<instructions>`: custom scope resolved explicitly.

**Full instructions:** [SKILL.md](../skills/bug-review/SKILL.md)

## explain-me

`[--zenburn | --polar | --paper] [topic | path | diff | PR/MR]`

Builds a clear visual walkthrough of code, a workflow, a change, a doc, a plan or a concept, choosing figures, tables or other visual forms to fit the content without prescribing a figure shape. The page uses the shared HTML shell with automatic light and dark variants. Zenburn is the default palette; `--polar` selects the ice-cyan alternative and `--paper` selects the Paper alternative (`--zenburn` is accepted as the explicit default). It grounds a trace model first, carries a concrete example and the key contrast where they help, marks inferred paths, opens questions and changes with a short answer and its confidence, folds supporting evidence one level deep and runs a read-only page check. This is a guided tour, not a review: it points users to `intent-review review` for a judgment. Read-only; saves HTML to `docs/reviews/` and prints a `file://` link.

**Full instructions:** [SKILL.md](../skills/explain-me/SKILL.md)

## improve-codebase-architecture

`[direction, module, spec or pain point]`

Read-only survey for module-deepening opportunities: shallow modules, leaky seams and interfaces that are hard to test. Writes one self-contained HTML report to `docs/reviews/`, then asks which candidate to explore and interviews the chosen one with `brainstorming` and `domain-modeling`. Never edits code.

**Calls:** `codebase-design`, `brainstorming`, `domain-modeling`.

**Full instructions:** [SKILL.md](../skills/improve-codebase-architecture/SKILL.md)

## intent-review-fix

`[--max-rounds <1|2>] [--ledger <path>] [--evidence <path>] [branch | handoff.json | plan or spec] [scope or instructions]`

Bounded review-and-repair loop on an existing clean feature branch. Validates a v3 handoff from `intent-review` or runs a fresh read-only reviewer, presents every `ask` item, outgrowth decision and Source of Truth edit for human direction before dispatch, records answers in a decision ledger, repairs selected defects through `diagnosing-bugs` and independently re-reviews the final revision. Reports the last reviewed head, final `HEAD` and clean-tree state. One round by default, maximum two; never rewrites history, pushes, merges or opens a PR. Does not call `simplify-code`.

- `--max-rounds <1|2>`: repair rounds; default 1, maximum 2.
- `--ledger <path>`: settled human decisions from an earlier run; copied, never edited.
- `--evidence <path>`: builder evidence for the baseline head; unverified context for the reviewer, never proof.
- `[branch]`: existing local feature branch to repair.
- `[handoff.json]`: v3 handoff from `intent-review`.
- `[plan or spec]`: explicit intent source for the baseline review.
- `[scope or instructions]`: human decisions or narrowed scope.

**Calls:** `worktree` (`--existing`), `intent-review` (as fresh reviewer), `diagnosing-bugs`.

**Called by:** `implement-fix`.

**Full instructions:** [SKILL.md](../skills/intent-review-fix/SKILL.md)

## simplify-code

`[--report] [target]`

Behavior-preserving cleanup and standards pass against documented repository standards and twelve Fowler code smells. Only `implement` calls it automatically, once on that run's implementation and test diff; for other changes, run it standalone before the final review, or follow it with another review round. Standalone edits require a local target branch and reuse or create a task checkout.

- `--report`: read-only mode; find and classify candidates and print the report without editing files.
- `[target]`: diff, range, PR/MR, path or branch. Default standalone target is the working tree or branch.

**Calls:** `worktree` (standalone edits).

**Called by:** `implement`.

**Full instructions:** [SKILL.md](../skills/simplify-code/SKILL.md)

## update-skills

`[--tag <tag>]`

Updates the shared `.agents/skills` clone to the latest released tag, or to a named tag with `--tag`. Refuses local changes and untracked files. Compares `.claude-plugin/plugin.json` versions and checks out the target tag only when the version differs; refuses an implicit downgrade.

The updater script requires Git 2.30+ and Python 3.9+ (standard library only).

**Full instructions:** [SKILL.md](../skills/update-skills/SKILL.md)

## token-saver

`[status | on | off]`

Manual-only toggle for session-scoped telegraphic compression on direct chat replies. State lives only in this session's assistant replies; creates no files and runs no shell commands.

- `status` or empty: report `token-saver: on` or `token-saver: off`.
- `on`, `start` or `enable`: enable telegraphic replies.
- `off`, `stop` or `disable`: return to full grammatical replies.

**Full instructions:** [SKILL.md](../skills/token-saver/SKILL.md)
