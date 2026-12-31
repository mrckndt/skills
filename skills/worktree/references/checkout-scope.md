# Checkout scope

Work in one checkout, `<checkout>`, given as an absolute root path. `<worktree-scripts>` is the absolute path of this installed skill's `scripts/` directory (`<this-file-dir>/../scripts`).

## Terms

- **Session checkout:** the root `git rev-parse --show-toplevel` prints in session cwd. It stays where it is; a session already running in a host-created or manually created worktree uses that checkout.
- **Active checkout:** the task `<checkout>` already selected in this session, otherwise the session checkout.
- **Source checkout:** the checkout an input or revision is read from before selection. It is the session checkout unless the user names another.

## Set `<checkout>`

Use the first that applies:

1. The path supplied by a caller, brief or `--checkout`.
2. The path `worktree` selected for this task.
3. For read-only work on a branch or repository plan the user names, the active checkout when it has that branch or plan, otherwise the path from the lookup below.
4. The active checkout.

**Read-only lookup.** Run in session cwd, using the branch from the plan's `Task` line when it names one:

`python3 -I -S -B -X utf8 "<worktree-scripts>/select_checkout.py" --find (--branch <branch> | --plan <path>)`

It prints the registered checkout and changes nothing. Include that checkout's uncommitted changes in the work. If no checkout has the branch, stay in the active checkout and read the branch with `git show <branch>:<path>`. If several match, ask for the branch. Report any other error and stop.

**Outside Git:** work directly in the current directory, without `select_checkout.py` or `run_in_checkout.py`, and say Git operations are unavailable.

## Commands

Run every shell, Git, test, script and CLI command for the repository or task through the runner. It executes in `<checkout>`, or in the source checkout before selection:

`python3 -I -S -B -X utf8 "<worktree-scripts>/run_in_checkout.py" "<checkout>" -- <command> [args...]`

- For pipes, redirects or `&&` chains, use `--shell "<command line>"` (POSIX sh) in place of `-- <command>`.
- To check state right before running, pass `--branch <branch>`, `--head <commit>`, `--clean` or `--linked` before `--`. Omit the command to verify checkout state only.
- A `run_in_checkout:` line on stderr marks a runner failure, and the command did not run: exit `125` for a failed check or launch, `2` for invalid arguments. Without that line, the exit code is the command's own, including `125` or `2`.
- The command's cwd and `$PWD` are `<checkout>`; session cwd stays unchanged.
- Apply host permission rules to the wrapped command. Allowlisting the runner broadly allows every command it wraps.

Three commands run directly in session cwd: `git rev-parse --show-toplevel`, `git rev-parse` of a target ref, and `select_checkout.py` for selection, lookup or explicit removal. Verify selected or supplied checkouts with the runner.

## Paths

- Pass absolute paths under `<checkout>` to file read, write, edit and search tools. Repo-relative paths in instructions (`GLOSSARY.md`, `docs/plans/...`, `docs/reviews/...`, `scratch/...`, `tmp/...`) and repo-relative user paths live under `<checkout>`.
- Resolve explicit external paths from the user (handoffs, artifacts or paths outside the repository) to absolute paths in session cwd before selection.
- Keep sibling worktrees out of searches.

## Git excludes

Before writing to a folder that must stay git-ignored, run this through the runner on `<checkout>`:

`python3 -I -S -B -X utf8 "<worktree-scripts>/select_checkout.py" --exclude <dir>`

Pass the shared folder (`docs/reviews`, `scratch` or `tmp`) rather than a per-run path. Exit `0` means the folder is ignored. If it asks for permission, confirm with the user and rerun with `--allow-exclude`; the entry applies to all linked worktrees. On any other error the folder is blocked: report the message and use the calling skill's fallback.

## Subagents

Give every child working in the repo `<checkout>` (plus branch and expected HEAD when relevant) and start its brief with this Checkout scope brief line, filling in absolute paths:

`Read <checkout-scope-abs> first and apply it with <checkout> = <checkout-abs> for every command and file path in this task.`
