---
name: worktree
description: "Create or resume an isolated Git worktree checkout for a task. Use only when the user explicitly asks to create or switch a task worktree, or when another skill invokes it."
argument-hint: "<task> [--branch <branch>] [--base <ref>] [--existing] [--accept-task-input] [--directory <folder>] [--plan <path>] [--input <path>] [--allow-exclude] [--json]"
---

# Task checkout

Input: `$ARGUMENTS`

Run before the first write. A checkout is a location, not permission to edit, commit or publish.

New checkouts go in `.worktrees/<slug>` at the main checkout root. Change the folder only when the user passes `--directory`. Select and create task checkouts only through `select_checkout.py`.

`<skill-dir>` is the installed directory of this `SKILL.md`.

1. If the user asked to work in place, set `<checkout>` to the current checkout root (`git rev-parse --show-toplevel` in session cwd) and go to step 4. Outside Git, work in place and say Git operations are unavailable.
2. Choose the slug: lowercase and dashed, matching `[a-z0-9][a-z0-9-]{0,63}`, from the plan, OpenSpec ID or topic. If none fits, ask. Branch: `--branch` if given, else the project's convention, else `feat/<slug>`.
3. Run `python3 -I -S -B -X utf8 "<skill-dir>/scripts/select_checkout.py" <slug>` in session cwd (it places worktrees under the main checkout root and checks inputs in the session's checkout) with:
   - `--branch` for a named or existing branch, and for any branch already known for this task. Add `--existing` when the local branch must already exist.
   - `--plan` for the plan file or OpenSpec change directory, and `--input` for each other required file, as checkout-relative paths (`GLOSSARY.md`, `docs/plans/x.md`) or absolute paths inside a workspace checkout. Add `--json` to receive `path`, `branch` and `head` as JSON.
   - `--base <ref>` for a new branch from a non-default session branch: pass the default branch name (such as `main`) or the stacking base ref the user named.
   - `--directory` only if the user gave one.

   The helper adds `/.worktrees/` to the shared local Git exclude on first creation. A custom directory without `--allow-exclude` exits with a permission request.

   It prints the checkout path (or JSON), or exits and changes nothing. When it exits:
   - Branch exists or conflicts with `--base`: confirm it is the task's branch, then rerun with `--branch` and without `--base`.
   - Asks to `Specify --base`: confirm the base ref (default branch unless stacking) and rerun with `--base <ref>`.
   - Exclude permission: ask the user, then rerun with `--allow-exclude` once approved.
   - Input dirty or ignored: ask whether to work in the session's current checkout. If yes, set `<checkout>` to its root and go to step 4; otherwise ask the user to clean the input and stop.
   - Input changed since the task branched: offer the existing task checkout's version; rerun with `--accept-task-input` on yes, otherwise stop for the user to reconcile.
   - Anything else: report the message and stop.

   Without Python 3.9+, stop and say so.
4. Set `<checkout>` to the selected path and apply [Checkout scope](references/checkout-scope.md) for every command and file path in `<checkout>`. Report `<checkout>` and branch, noting that session cwd and client branch views stay on the session's checkout. Pass `<checkout>` and the Checkout scope path to child agents. Keep sibling worktrees out of searches and leave existing work and branches untouched. Ask first if `<checkout>` is outside allowed boundaries.
