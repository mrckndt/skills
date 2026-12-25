# Fixed directories for skill outputs

> Updated by [0004](0004-reviewable-workflows.md). New plans replace separate spec output.

Skills write their outputs to fixed folders in the repo they run in, so the files are easy to find and other skills can locate them: specs in `docs/specs/<slug>.md` (tracked), plans in `docs/plans/<slug>.md` (tracked), decisions in `docs/adr/NNNN-<slug>.md` (tracked), the glossary in `GLOSSARY.md` at the root, and review, walkthrough, or optional `--html` plan views in `docs/reviews/<YYYY-MM-DD>-<skill>-<slug>.{md,html}` (or `.html` alone for visual outputs). Everything in `docs/reviews/` is added to the local git exclude file, not committed, and no review ever reads it, because each review must judge the change without seeing earlier verdicts or notes. The skill name in the file name keeps outputs from different skills apart. `intent-review`, `explain-me` and `to-plan --html` write to `docs/reviews/`, and other review or visual skills follow the same name and template style when they start. Outside a Git repo, `explain-me` saves its page under the same file name in the current directory.

## Considered Options

- **A hidden working folder per skill** (`intent-review` used `.intent-review/` for plan contracts): dropped. A contract was a second copy of the plan's intent that could drift from it, and reading it back would carry one review run's output into the next. Its goals, boundaries, rules and checks now go into the plan file itself.
- **Committing Reports:** rejected. A tracked Report would appear in the next review's diff, and the review skill would need a carve-out from its read-only rule.
- **A Markdown Report only:** rejected because long reviews are hard to read in a terminal. The HTML copy has the same content and a layout made for reading, with no scripts and no network access.
