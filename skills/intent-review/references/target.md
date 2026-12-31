# Resolve the Target

Run every command below in `<checkout>` per Checkout scope. Use read-only `git` (and the host's PR/MR CLI, such as `gh` or `glab`, when reviewing a PR/MR by number or URL). In `plan` mode, resolve `<base>` (for base-revision rules) and skip the diff steps below. In `review` mode, look only at file names and line counts here; build intent before reading any hunks.

| Target | `<base>` | Diff |
|---|---|---|
| None (working tree or branch) | `git merge-base HEAD <default>`, trying `origin/HEAD`, `main`, `master`, then `@{u}`; ask if none resolves (under `--handoff`, error on stderr) | `git diff <base>`, plus untracked files from `git status --short` |
| Branch `<b>` | as above, with `<b>` in place of `HEAD` | when `<checkout>` is on `<b>`: as above, including uncommitted changes; otherwise `git diff <base>...<b>` |
| Range `A..B` or `A...B` | `A` (merge-base for `A...B`) | `git diff A..B` or `git diff A...B` |
| PR/MR `<n>` | local merge-base when the PR/MR head is local, or an authoritative merge-base SHA from the host CLI (never substitute the target branch tip; never `git fetch`). If unresolved: human review proceeds from the host diff and notes the limitation; `--handoff` errors on stderr | checked out (confirm `HEAD` matches the PR/MR head SHA): `git diff <base>...HEAD`; otherwise the host CLI diff (for example `gh pr diff` or `glab mr diff`) |
| Path `<p>` | as above | append `-- <p>` (for `git diff`; for a host CLI diff, filter to `<p>`) |

Saved outputs in `docs/reviews/` are never in scope: leave `docs/reviews/` out of every diff, untracked list and intent source, so each review starts without prior review or walkthrough output.

If the target is not the checked-out working tree, read target files with `git show <rev>:<path>` instead of from disk. For a PR/MR that isn't checked out, review from the host CLI diff alone and say so in the hero's `Notes` bullet (also disclose when the base commit object is unavailable locally so base-revision rules and history checks could not run; never substitute current working-tree rules).

When reviewing a change, summarize scope with `git diff --stat` on the resolved diff target (for example `git diff --stat <base>`) and `git log --oneline <base>..<head>` (for an unfetched PR/MR, use the host CLI metadata and file list instead). In `review` mode, if the diff and untracked list are both empty (except a caller-supplied `--handoff` re-review with a non-empty `<prev-head>..<head>` fix diff, where intent is judged against the final branch state and the fix diff is inspected for coverage), stop and ask for a target (under `--handoff`, error on stderr with empty stdout); above roughly 1,000 changed lines (excluding lockfiles and generated files), add "consider splitting" to the hero's `Notes` bullet.
