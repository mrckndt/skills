---
name: worktree
description: "Create or resume an isolated Git checkout for one task. Also used before to-plan and implement write."
argument-hint: "<task> [--branch <branch>] [--base <ref>] [--directory <folder>] [--plan <path>] [--input <path>] [--allow-exclude] [--in-place]"
disable-model-invocation: true
---

# Task checkout

Run before the first write. A checkout is a location, not permission to edit, commit or publish.

New checkouts go in `.worktrees/<slug>` at the checkout root. Change the folder only when the user passes `--directory`. Never use a harness worktree tool, such as Claude Code's `EnterWorktree` or `--worktree`.

1. With `--in-place`, or if the user said to stay, use the current checkout and go to step 4. Outside Git, stay in place and say Git operations are unavailable.
2. Choose the slug: lowercase and dashed, matching `[a-z0-9][a-z0-9-]{0,63}`, from the plan, OpenSpec ID or topic. If none fits, ask. Branch: `--branch` if given, else the project's convention, else `feat/<slug>`.
3. Resolve this skill's directory, then from the checkout root run `python3 -I -S -B -X utf8 "<skill-dir>/scripts/select_checkout.py" <slug>` with:
   - `--branch` for a named or existing branch.
   - `--plan` for the plan file or OpenSpec change directory, and `--input` for each other required file. Use checkout-relative paths.
   - `--base <default-branch>` only for a new branch when you are not on the default branch, unless the user asked to stack.
   - `--directory` only if the user gave one.

   It prints the checkout path, or exits and changes nothing. When it exits:
   - Branch exists: confirm with the user that it is the task's branch, then rerun with `--branch`.
   - Exclude permission: ask the user. Rerun with `--allow-exclude` only if they agree.
   - Input changed since the task branched: ask whether to update the task branch or run from the task checkout.
   - Anything else: report the message and stop. Never fall back to working in place.

   Without Python 3.9+, stop and say so.
4. Report the path and branch. Use that path for every file, search, tool, test and Git command, and pass it to child agents. Leave other worktrees out of searches. Never copy, stash, discard, merge or remove work. If the path is outside allowed boundaries, stop and ask.
