# `fix-review` repairs through embedded `diagnosing-bugs`

Updates the standalone worktree selection in [0004](0004-reviewable-workflows.md) for calls from another skill.

## Decision

Add a generic `Embedded repair` mode to `diagnosing-bugs` and use it from `fix-review`'s fresh fixer. For each selected defect or same-cause cluster, the fixer calls `diagnosing-bugs` with a brief carrying checkout, branch, expected HEAD, scope, rules, holds, decisions and proof rules. `Embedded repair` uses those inputs in place, works unattended, returns structured evidence and leaves verified changes uncommitted for the main session to verify and commit. Runnable defects follow the diagnosis loop; static proof applies only when the brief explicitly authorizes an item with no runtime loop.

`fix-review` keeps its selection, fresh-fixer isolation, main-session commits, proof records, one `simplify-code` pass, cold `intent-review`, validation and round budget. Source of Truth document edits and behavior-versus-document conflicts remain protected decisions (Normal asks; `--yolo` holds), and README/user-doc edits join a selected fix only when anchored in frozen intent. Standalone `diagnosing-bugs` keeps its `worktree` selection and normal behavior; `field-test-and-fix` keeps its repair behavior and status vocabulary.

## Considered Options

- **Keep the repair recipe inline in `fix-review`.** Rejected: it repeats a weaker form of the diagnosis method and drifts.
- **Put the shared rules in a separate reference file.** Rejected: `SKILL.md` already loads through the Skill tool; one file avoids a skipped read.
