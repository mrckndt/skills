# Workflows

How the skills combine. Every skill is optional: use one on its own, chain a few, or combine them with plain prompts, plan mode or [OpenSpec](https://github.com/Fission-AI/OpenSpec). [Skill reference](skills.md) lists every argument.

## Engineering loop

Skills are designed to work together, though each is optional and some are alternatives to others at the same stage. A full engineering loop can combine the skills below; entries separated by `|` are alternatives and consecutive bracketed groups are optional or repeatable steps.

[worktree] → [brainstorming-with-docs | brainstorming | domain-modeling | codebase-design | improve-codebase-architecture | openspec-explore] → [to-plan | openspec-propose] → [implement-fix | implement (with tdd) | openspec-apply-change] → [intent-review-fix] [intent-review] [bug-review] [explain-me] [field-test | field-test-fix] → [diagnosing-bugs] [simplify-code] → [openspec-archive-change]

## Preferred workflow

```mermaid
flowchart LR
  W["worktree<br/>task checkout"] --> B["brainstorming-with-docs<br/>decisions, glossary, ADRs"]
  B --> P["to-plan<br/>reviewable plan"]
  P --> I["implement-fix<br/>build, review, repair"]
  I -.-> S["simplify-code<br/>optional final cleanup"]
```

1. **`brainstorming-with-docs`** settles the design, answers open questions and records agreed terms in `GLOSSARY.md` and decisions in ADRs. A task checkout is created at the first doc write.
2. **`to-plan`** turns the agreed design into one reviewable plan with observable goals and linked checks in `docs/plans/<slug>.md`, or updates a native OpenSpec change.
3. **`implement-fix`** calls `implement` to build the plan with TDD on the same checkout and clean up the implementation diff once with `simplify-code`, then calls `intent-review-fix` to review the committed branch, repair findings and re-review the final revision.

`worktree` selects the task checkout automatically and the same checkout is reused throughout. `simplify-code` runs once inside `implement`, the only skill that calls it automatically. The preferred workflow ends at `implement-fix`: the branch is implemented, reviewed and repaired, and further skills are optional. From there, add `simplify-code` for an optional final cleanup of the whole change, `bug-review` for a last quick bug sweep, `field-test` or `field-test-fix` for user-facing verification, `diagnosing-bugs` to investigate a reported symptom or bug, `intent-review` for an independent critique or `explain-me` for a visual walkthrough.

## Stage map

```mermaid
flowchart LR
  S["Setup"] --> P["Plan"] --> PW["Plan write"] --> B["Build"] --> R["Review or field test"] --> F["Diagnose, cleanup or archive"]
```

| Stage | Skills | What happens |
|---|---|---|
| Setup | `worktree` | Selects or creates the task checkout before the first write. Usually automatic. |
| Plan | `brainstorming`, `brainstorming-with-docs`, `domain-modeling`, `codebase-design`, `improve-codebase-architecture`, `openspec-explore` | Explore the problem, settle decisions, sharpen domain language and find module-deepening opportunities. Alternatives: plan mode, chat or OpenSpec explore. |
| Plan write | `to-plan`, `openspec-propose` | Write one reviewable plan with goals and checks, or a native OpenSpec proposal. |
| Build | `implement-fix`, `implement`, `openspec-apply-change` | Implement with TDD, simplify once and verify every requirement. `implement-fix` continues into review and repair. |
| Review and field test | `intent-review-fix`, `intent-review`, `bug-review`, `explain-me`, `field-test`, `field-test-fix` | Critique a plan or change, walk through it visually, test the artifact as a real user, or repair findings and defects. |
| Diagnose | `diagnosing-bugs` | Find the root cause from a reported symptom, standalone or embedded in a fix skill. |
| Cleanup | `simplify-code` | Behavior-preserving cleanup, called automatically by `implement` or run standalone on a change. |
| Archive | `openspec-archive-change` | Archive a completed OpenSpec change. |
| Any | `token-saver` | Manual toggle for telegraphic chat replies. |

Run `intent-review` on a plan before coding when the choices are consequential, or on a branch or diff when the change needs an independent critique. `field-test` verifies a frozen artifact without editing source; `field-test-fix` tests in a linked task checkout, repairs Confirmed Defects and re-verifies them.

## Automatic calls

These skills invoke other skills without the user asking:

| Skill | Calls |
|---|---|
| `brainstorming-with-docs` | `brainstorming`, `domain-modeling` (which selects a checkout before its first doc write) |
| `improve-codebase-architecture` | `codebase-design`; then `brainstorming` and `domain-modeling` after the user picks a candidate |
| `to-plan` | `worktree` |
| `implement` | `worktree`, `tdd`, `simplify-code` |
| `implement-fix` | `implement`, then `intent-review-fix` |
| `intent-review-fix` | `worktree`, `intent-review` (fresh reviewer), `diagnosing-bugs` |
| `field-test-fix` | `worktree`, `field-test`, `diagnosing-bugs` |
| `diagnosing-bugs` (standalone) | `worktree` |
| `simplify-code` (standalone edits) | `worktree` |

`intent-review`, `bug-review`, `explain-me` and `field-test` are read-only or report-only entry points. They use fresh sub-agents or disposable sandboxes but do not call other skills.

`implement` is the only skill that calls `simplify-code` automatically, once after all slices. For any other change, or as a final pass, run `simplify-code` standalone. `implement` calls `tdd` before changing behaviour. `intent-review-fix` and `field-test-fix` repair through `diagnosing-bugs` and do not call `simplify-code`.

## Shared options

| Option | Accepted by | Effect |
|---|---|---|
| `--no-simplify` | `implement`, `implement-fix` | Skip the single `simplify-code` pass in `implement` (`implement-fix` forwards it). Final verification and review still run. |
| `--max-rounds <1\|2>` | `implement-fix`, `intent-review-fix`, `field-test-fix` | Repair rounds; default 1, maximum 2. |
| `--yolo` | `implement-fix`, `intent-review-fix` | Decide ordinary in-scope trade-offs without waiting. Protected remedies, feature removals, pre-existing issues and Source of Truth edits are still held for human direction. |
| `--verify-findings` | `field-test`, `field-test-fix` | Confirm candidate failures in fresh-context verifier subagents before reporting. |
| `--handoff` | `intent-review` (review mode only) | Emit the machine handoff contract on stdout instead of the human report; writes no files. `intent-review-fix` accepts the saved JSON as `handoff.json`. |
| `--zenburn`, `--polar`, `--paper` | `explain-me`, `intent-review`, `to-plan` (HTML output) | Select the saved HTML theme: Zenburn default, Polar or Paper. Ignored for Markdown, OpenSpec outputs and `--handoff`. |
| `--report` | `simplify-code` | Read-only candidate report with no edits. |

## OpenSpec

The OpenSpec skills (`openspec-explore`, `openspec-propose`, `openspec-apply-change`, `openspec-archive-change`) come from the OpenSpec project and are interchangeable with the default planning and build skills:

- `openspec-explore` fits the Plan stage.
- `openspec-propose` replaces `to-plan` for OpenSpec changes.
- `openspec-apply-change` replaces `implement` for applying an OpenSpec change; `implement` also reads native OpenSpec changes.
- `openspec-archive-change` archives a completed change.

`to-plan` can update native OpenSpec artifacts, but the `to-plan` Markdown format is not compatible with `openspec-apply-change`.
