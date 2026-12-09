---
name: implement
description: "Implement a piece of work based on a spec or set of tickets."
disable-model-invocation: true
---

Implement the work described by the user in the spec or tickets.

If the user passes a ticket reference, fetch it (and its spec, if any) with `gh` or `glab` when available and state its title before starting. If the reference is ambiguous or can't be fetched, ask.

If the user passes an OpenSpec change (`openspec/changes/<id>/`), run `openspec instructions apply --change <id> --json` when the `openspec` CLI is available and use the context files and task list it returns (if it reports the change as blocked or all done, stop and tell the user); otherwise read `proposal.md`, `design.md`, `specs/` and `tasks.md` in that folder. Tick each task's checkbox (`- [ ]` to `- [x]`) as soon as it is done; `/openspec-archive-change` warns about open boxes and asks before archiving.

Before starting, note the current commit (`git rev-parse HEAD`). When working from an OpenSpec change whose folder is uncommitted, commit that folder first, so the review covers only the implementation.

Call the Skill tool with "tdd" where possible, at the seams the spec or plan names, or else the seams you state (see `tdd`).

Run typechecking regularly, single test files regularly, and the full test suite once at the end.

Once done, commit your work to the current branch.

Then call the Skill tool with "code-review" (installed as a Claude Code plugin: "skills:code-review", not a built-in skill of the same name) to review the work, passing the commit you noted as the fixed point and the spec or plan (its path, or its text if it exists only in this conversation). Commit any fixes on top.
