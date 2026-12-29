# Checkout scope

Work in one checkout `<checkout>` (an absolute checkout root path). `<worktree-scripts>` is the `scripts/` directory of this installed `worktree` skill (`<this-file-dir>/../scripts` resolved to an absolute path); run scripts from this installed folder.

## Set `<checkout>`

- Selected by `worktree`: `<checkout>` is the absolute path `select_checkout.py` printed.
- Supplied by a caller or brief: `<checkout>` is the absolute path given by the caller.
- Already selected earlier in this session: keep that active task `<checkout>` so follow-up skills stay in the same checkout.
- Otherwise: `<checkout>` is the current checkout root from `git rev-parse --show-toplevel` run in session cwd (covers standalone runs, active-checkout reviews and working in place by user choice).

## Commands

Run every shell, Git, test, script and CLI command that operates on the repository or task through the runner so it executes in `<checkout>` or, before selection, in the source checkout:

`python3 -I -S -B -X utf8 "<worktree-scripts>/run_in_checkout.py" "<checkout>" -- <command> [args...]`

Use `--shell "<command line>"` (POSIX sh) in place of `-- <command>` for pipes, redirects or `&&` chains. Pass `--branch <branch>`, `--head <commit>`, `--clean` or `--linked` before `--` to check state right before running: exit code `125` means a check failed before anything ran; any other exit code comes from the command itself. Omit `-- <command>` and `--shell` to verify checkout state only (`0` on pass, `125` on mismatch). Session cwd and the client-bound checkout stay where they are.

Checkout selection and target-ref resolution are the only bootstrap exceptions in session cwd: `git rev-parse --show-toplevel`, `git rev-parse` of a target ref, and `select_checkout.py`. Verify selected or supplied checkouts with the runner.

## Paths and Git excludes

- Pass absolute paths under `<checkout>` to file read, write, edit and search tools. Repo-relative paths in instructions (`GLOSSARY.md`, `docs/plans/...`, `docs/reviews/...`, `scratch/...`, `tmp/...`) and repo-relative user paths live under `<checkout>`. Resolve explicit external input or output paths given by the user (handoffs, artifacts or paths outside the repository) to absolute paths in session cwd before checkout selection.
- For local Git excludes, check `git check-ignore -q -- <dir>/x` through the runner on `<checkout>` first. If unignored, confirm permission with the user, then resolve `git rev-parse --git-path info/exclude`, ensure its parent directory exists (`mkdir -p`), append `/<dir>/` with a leading newline and recheck together in one runner `--shell` call in `<checkout>`. Excludes apply across linked worktrees.

## Subagents

Give every child working in the repo `<checkout>` (plus branch and expected HEAD when relevant) and start its brief with this Checkout scope brief line, filling in absolute paths:

`Read <checkout-scope-abs> first and apply it with <checkout> = <checkout-abs> for every command and file path in this task.`
