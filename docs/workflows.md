# Workflows

How the skills combine. Every skill is optional: use one on its own, chain a few, or combine them with plain prompts, plan mode or [OpenSpec](https://github.com/Fission-AI/OpenSpec). [Skill reference](skills.md) lists every argument.

## Engineering loop

Skills are designed to work together, though each is optional and some are alternatives to others at the same stage. A full engineering loop can combine the skills below; entries separated by `|` are alternatives and consecutive bracketed groups are optional or repeatable steps.

[worktree] → [brainstorming-with-docs | brainstorming | domain-modeling | codebase-design | improve-codebase-architecture | openspec-explore] → [to-plan | openspec-propose] → [implement-fix | implement (with tdd, explicit) | openspec-apply-change] → [simplify-code] → [intent-review-fix] [intent-review] [bug-review] [explain-me] [field-test | field-test-fix] → [diagnosing-bugs] → [openspec-archive-change]

## Preferred workflow

```mermaid
flowchart LR
  W["worktree<br/>task checkout"] --> B["brainstorming-with-docs<br/>decisions, glossary, ADRs"]
  B --> P["to-plan<br/>reviewable plan"]
  P --> I["implement-fix<br/>build, review, repair"]
  I -.-> F["field-test[-fix]<br/>high-risk proof"]
```

1. **`brainstorming-with-docs`** settles the design, answers open questions and records agreed terms in `GLOSSARY.md` and decisions in ADRs. A task checkout is created at the first doc write.
2. **`to-plan`** turns the agreed design into one reviewable plan with observable goals and linked checks in `docs/plans/<slug>.md`, or updates a native OpenSpec change.
3. **`implement-fix`** calls `implement` to build the plan with TDD on the same checkout and clean up the implementation diff once with `simplify-code`, then calls `intent-review-fix` to review the committed branch, repair findings and re-review the final revision.

`worktree` selects the task checkout automatically and the same checkout is reused throughout. `simplify-code` runs once inside `implement`, the only skill that calls it automatically. `implement-fix` is the model-invoked default for defined work; use `implement` directly only when the user explicitly asks for a build without review and bounded repairs. The preferred workflow ends at `implement-fix`: the branch is implemented, reviewed and repaired, and its report shows whether the reviewed head is the delivered head. Further skills are optional: `field-test` or `field-test-fix` for user-facing verification (required for high-risk work), `diagnosing-bugs` to investigate a reported symptom or bug, `intent-review` for a blind audit or `explain-me` for a visual walkthrough.

## Reviewed head

The delivered state counts as reviewed only when the last reviewed head equals the final branch `HEAD` and the tree is clean. Any later edit, committed or not, including cleanup, formatting or a field-test repair, is unreviewed until another review round covers it: run `intent-review-fix --max-rounds 1` on the new head, or report the head as unreviewed. Run standalone `simplify-code` before the final review, or follow it with another round. `bug-review` is a standalone light check for small branches or an extra pass before the final review, not a routine step after `implement-fix`, which already verifies correctness, security, test integrity and scope.

## Workflow tiers

| Tier | When | Steps |
|---|---|---|
| Small | One seam, one clear change | `implement-fix`, no plan; `implement` only when the user explicitly asks for it |
| Normal | Multi-step work | A plan when needed, then `implement-fix` |
| High-risk | Security, permissions, secrets, data loss or migration, irreversible actions, payments, public contracts or API, user-facing behavior, or caller-designated | `intent-review plan` before coding when choices are consequential; `implement-fix`; `field-test` or `field-test-fix` at the final head with its proof read; a final `intent-review-fix` round after any code change, within the cycle cap below |

**High-risk cycle.** This is a procedure for the top-level session or the person; no skill runs it, and `field-test` and `field-test-fix` stay independent of review skills. After field proof at a head, run one final `intent-review-fix` round at that head. If it commits changes, rerun the affected field cases and the proof read at the new head, then cover that head with another final round. Stop after two such post-field review cycles and report the delivered head as not field-proven and unreviewed, handing the decision to the person. Reporting a head unreviewed before the cap is only for non-high-risk work.

**Blind audit.** For an independent second opinion run `intent-review review` without `--handoff`. It writes a human report only and never gates or feeds `intent-review-fix`, so settled decisions are not reopened through a baseline handoff.

## Stage map

```mermaid
flowchart LR
  S["Setup"] --> P["Plan"] --> PW["Plan write"] --> B["Build"] --> C["Cleanup"] --> R["Review or field test"] --> F["Diagnose or archive"]
```

| Stage | Skills | What happens |
|---|---|---|
| Setup | `worktree` | Selects or creates the task checkout before the first write. Usually automatic. |
| Plan | `brainstorming`, `brainstorming-with-docs`, `domain-modeling`, `codebase-design`, `improve-codebase-architecture`, `openspec-explore` | Explore the problem, settle decisions, sharpen domain language and find module-deepening opportunities. Alternatives: plan mode, chat or OpenSpec explore. |
| Plan write | `to-plan`, `openspec-propose` | Write one reviewable plan with goals and checks, or a native OpenSpec proposal. |
| Build | `implement-fix`, `implement`, `openspec-apply-change` | Implement with TDD, simplify once and verify every requirement. `implement-fix` is the model-invoked default and continues into review and repair; `implement` is explicit-only. |
| Cleanup | `simplify-code` | Behavior-preserving cleanup, called automatically by `implement` or run standalone on a change before the final review. |
| Review and field test | `intent-review-fix`, `intent-review`, `bug-review`, `explain-me`, `field-test`, `field-test-fix` | Critique a plan or change, walk through it visually, test the artifact as a real user, or repair findings and defects. |
| Diagnose | `diagnosing-bugs` | Find the root cause from a reported symptom, standalone or embedded in a fix skill. |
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

`implement` is the only skill that calls `simplify-code` automatically, once after all slices. For any other change, run `simplify-code` standalone before the final review (see Reviewed head). `implement` calls `tdd` before changing behaviour. `intent-review-fix` and `field-test-fix` repair through `diagnosing-bugs` and do not call `simplify-code`.

## Shared options

| Option | Accepted by | Effect |
|---|---|---|
| `--no-simplify` | `implement`, `implement-fix` | Skip the single `simplify-code` pass in `implement` (`implement-fix` forwards it). Final verification and review still run. |
| `--max-rounds <1\|2>` | `implement-fix`, `intent-review-fix`, `field-test-fix` | Repair rounds; default 1, maximum 2. |
| `--ledger <path>`, `--evidence <path>` | `intent-review-fix` | Supply settled human decisions and builder evidence records; `implement-fix` forwards the evidence `implement` wrote. Unusable records stop the run. |
| `--plan-only` | `field-test` | Write the coverage plan and self-check, then stop before build or execution. |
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
