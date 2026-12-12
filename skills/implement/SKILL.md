---
name: implement
description: "Implement a piece of work based on a spec or set of tickets."
disable-model-invocation: true
---

Implement the work described by the user in the spec or tickets.

If the user passes an OpenSpec change (`openspec/changes/<id>/`), run `openspec instructions apply --change <id> --json` when the `openspec` CLI is available and use the context files and task list it returns (if it reports the change as blocked or all done, stop and tell the user); otherwise read `proposal.md`, `design.md`, `specs/` and `tasks.md` in that folder. When that OpenSpec folder is uncommitted, commit it first so the implementation diff stays separate. Tick each task's checkbox (`- [ ]` to `- [x]`) as soon as it is done; `/openspec-archive-change` warns about open boxes and asks before archiving.

Call the Skill tool with "tdd" where possible, at the seams the spec or plan names, or else the seams you state (see `tdd`).

Run typechecking regularly, single test files regularly, and the full test suite once at the end.

Once done, commit your work to the current branch.
