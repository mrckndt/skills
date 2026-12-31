---
name: worktree
description: "Create, resume or remove an isolated Git worktree checkout for a task. Use only when the user explicitly asks to create, switch or clean up a task worktree, or when another skill invokes it."
argument-hint: "<task> [--branch <branch>] [--base <ref>] [--existing] [--linked] [--accept-task-input] [--directory <folder>] [--plan <path>] [--input <path>] [--allow-exclude] [--remove <branch>] [--keep-branch]"
---

# Task checkout

Input: `$ARGUMENTS`

Run before the first write, or when the user asks to clean up a task checkout. A checkout is a location, not permission to edit, commit or publish.

New checkouts go in `.worktrees/<slug>` at the main checkout root. Change the folder only when the user passes `--directory`. Select, create and remove task checkouts only through `select_checkout.py`.

A session may start inside a host-created or manually created linked worktree. That checkout is the session checkout and is reused as-is. Linked worktrees under the main checkout root can also be resumed by branch or plan; one outside that root must be the session checkout. Choose one owner per task: let the host manage the worktree it created, or let this helper create `.worktrees/<slug>` and remove it only when the user asks with `--remove`. This helper never locks or sweeps checkouts.

`<skill-dir>` is the installed directory of this `SKILL.md`. [Checkout scope](references/checkout-scope.md) defines the terms below and the fallback outside Git.

1. If the user asked to work in place, set `<checkout>` to the session checkout and go to step 4.
2. Choose the slug: lowercase and dashed, matching `[a-z0-9][a-z0-9-]{0,63}`, from the plan, OpenSpec ID or topic. If none fits, ask. Branch: `--branch` if given, else the project's convention, else `feat/<slug>`.
3. Run `python3 -I -S -B -X utf8 "<skill-dir>/scripts/select_checkout.py" <slug>` in session cwd with:
   - `--branch` for a known, named or existing branch; add `--existing` when the local branch must already exist; add `--linked` when a linked worktree is required.
   - `--plan` for the plan file or OpenSpec change directory, and `--input` for each other required file. Checkout-relative paths (`GLOSSARY.md`, `docs/plans/x.md`) are checked in the session checkout; paths inside another workspace checkout are checked there.
   - `--base <ref>` for a new branch from a non-default session branch: pass the default branch name (such as `main`) or the stacking base ref the user named.
   - `--directory` only if the user gave one.

   The helper adds `/.worktrees/` to the shared local Git exclude on first creation. A custom directory without `--allow-exclude` exits with a permission request.

   On creation, the helper copies gitignored files from the main checkout that match `.worktreeinclude` in the main checkout root. The file uses `.gitignore` syntax; only untracked ignored files are copied and existing paths in the new checkout are left untouched. Each copied path must also be ignored in the new checkout.

   It prints the checkout path on success. It validates before creating and rolls back on copy failure, so a failed check leaves branches and checkouts unchanged. When it exits with an error:
   - Branch exists, locally or on a remote, or conflicts with `--base`: confirm with the user that it is the task's branch, then rerun with `--branch` and without `--base`.
   - Asks to `Specify --base`: use the base the user or caller named, otherwise confirm it with the user (default branch unless stacking), then rerun with `--base <ref>`.
   - Exclude permission: confirm with the user, then rerun with `--allow-exclude`.
   - Input differs from the task's version, changed since the task branched, or is dirty with a task checkout to resume: offer the task's version and rerun with `--accept-task-input` on yes. Otherwise stop for the user to reconcile.
   - Input dirty or ignored with no task checkout yet: ask whether to work in the session checkout. If yes, set `<checkout>` to it and go to step 4; otherwise ask the user to clean the input and stop.
   - `git worktree add failed`: the branch or checkout may already exist, for example after a failing post-checkout hook. Report the cause, leave both in place, and rerun to resume once it is fixed.
   - Anything else: report the message and stop.

   Without Python 3.9+, stop and say so.
4. Set `<checkout>` to the selected path and apply Checkout scope. Report `<checkout>` and branch, noting that session cwd and client branch views stay on the session checkout. Leave unrelated work and branches untouched. Ask first if `<checkout>` is outside allowed boundaries.

## Remove a checkout

When the user asks to clean up a task checkout, run `python3 -I -S -B -X utf8 "<skill-dir>/scripts/select_checkout.py" --remove <branch>` in session cwd, adding `--keep-branch` to keep the local branch. It removes the branch's clean linked checkout when present and refuses the main checkout, the session checkout, dirty checkouts and invalid branches. It deletes the local branch only when merged into the default branch; an unmerged branch is kept and reported. Remote branches are untouched. Report the helper's output; on any error, report the message and stop.
