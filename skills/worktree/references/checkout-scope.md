# Checkout scope

Work in one checkout `<checkout>` (an absolute checkout root path). `<worktree-scripts>` is the `scripts/` directory of this installed `worktree` skill (`<this-file-dir>/../scripts` resolved to an absolute path); run scripts from this installed folder.

## Set `<checkout>`

- Selected by `worktree`: `<checkout>` is the absolute path `select_checkout.py` printed.
- Supplied by a caller or brief: `<checkout>` is the absolute path given by the caller.
- Otherwise: `<checkout>` is the current checkout root from `git rev-parse --show-toplevel` run in session cwd (covers standalone runs, active-checkout reviews and working in place by user choice).

## Commands

Run every shell, Git, test, script and CLI command that operates on the repository or task through the runner so it executes in `<checkout>` or, before selection, in the source checkout:

`python3 -I -S -B -X utf8 "<worktree-scripts>/run_in_checkout.py" "<checkout>" -- <command> [args...]`

Use `--shell "<command line>"` in place of `-- <command>` for pipes, redirects or `&&` chains. Pass `--branch <branch>`, `--head <commit>`, `--clean` or `--linked` before `--` to check state right before running: exit code `125` means a check failed before anything ran; any other exit code comes from the command itself. Session cwd and the client-bound checkout stay where they are.

Checkout selection and target-ref resolution are the only bootstrap exceptions in session cwd: `git rev-parse --show-toplevel`, `git rev-parse` of a target ref, and `select_checkout.py`. Verify selected or supplied checkouts with the runner.

## Paths and Git excludes

- Pass absolute paths under `<checkout>` to file read, write, edit and search tools. Repo-relative paths in instructions (`GLOSSARY.md`, `docs/plans/...`, `docs/reviews/...`, `scratch/...`, `tmp/...`) and repo-relative user paths live under `<checkout>`. Resolve explicit external input or output paths given by the user (handoffs, artifacts or paths outside the repository) to absolute paths in session cwd before checkout selection.
- Run `git check-ignore` and local exclude (`git rev-parse --git-path info/exclude`) updates together inside one runner `--shell` call in `<checkout>` so `.git/...` paths resolve inside `<checkout>`. Confirm permission before appending an anchored exclude entry and recheck. Excludes apply across linked worktrees.

## Subagents

Give every child working in the repo `<checkout>` (plus branch and expected HEAD when relevant) and start its brief with this Checkout scope brief line, filling in absolute paths:

`Read <checkout-scope-abs> first and apply it with <checkout> = <checkout-abs> for every command and file path in this task.`
