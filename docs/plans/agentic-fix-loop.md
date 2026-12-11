# Agentic fix loop: handoff, one-round fixer, separate simplify

## Problem Statement

The current skill set is a minimum build-and-review flow: a ticket is implemented once, reviewed once, and committed. `tdd` deliberately excludes refactoring, `code-review` reports smells but does not apply them, and no skill owns a bounded review-and-fix loop. `intent-review` has the strongest intent and verification methodology, but it produces a human report and has no machine-readable handoff. An agent therefore cannot consume its findings without re-parsing prose and cannot track whether a finding was fixed, is still open, or is new after a fix.

The human is also forced to carry the loop state: which round it is, which findings are open, what was already fixed, and which files were re-reviewed. That is exactly the state a loop should externalize.

## Solution

Add a machine-readable handoff to `intent-review`, a short `fix-review` skill that runs one bounded fix round, and a separate `simplify-code` skill for non-blocking cleanup. The main agent orchestrates the loop; review and fix run in fresh subagents. A ledger in the repository's scratch area carries the state across rounds, so the human does not remember it.

`fix-review` has two modes. Balanced is the default: it fixes mechanical findings and pauses on intent-sensitive ones. Unattended (`--auto`, with `--yolo` as an alias) attempts the intent-sensitive findings too, with guardrails, and never merges or pushes. The human returns to a diff and a short card, not a loop to steer.

The human report stays exactly as it is: all Critical/High, up to five Medium, up to three Low, saved as Markdown and HTML. Only the machine handoff carries every verified finding.

## User Stories

1. As a developer, I want one command to start a review-and-fix loop, so that I do not run the review, the fix, and the re-review by hand.
2. As a developer, I want the main agent to orchestrate the loop, so that I do not track rounds, finding IDs, or coverage in my head.
3. As a developer, I want a machine-readable handoff with every verified finding, so that no finding disappears because of a human display cap.
4. As a developer, I want each finding to carry an action (`fix`, `ask`, `ignore`), so that mechanical issues are fixed automatically and intent-sensitive issues are escalated.
5. As a developer, I want stable finding identities across rounds, so that the loop can tell fixed, still open, new, and regressed findings apart.
6. As a developer, I want a balanced mode that fixes mechanical findings and pauses only on genuine judgment calls, so that I am not interrupted for routine fixes.
7. As a developer, I want an unattended mode that attempts the judgment calls while I do other things, so that I can return to a reviewable diff instead of waiting.
8. As a developer, I want unattended mode to never push, open a PR, merge, remove features, or change auth, data, dependencies or configuration, so that walking away is safe.
9. As a developer, I want the fixer to close the invariant at every sibling site in one round, so that the next review does not report the sibling the fix left behind.
10. As a developer, I want the fixer to stop after two rounds by default and never exceed three, so that the loop cannot churn indefinitely.
11. As a developer, I want the loop to stop on no blocking findings, no new fixes, the same finding set twice, or exhausted rounds, so that "done" has a stable meaning.
12. As a developer, I want the re-review to be cold and targeted, so that the reviewer does not certify its own prescription and does not re-read the whole change every round.
13. As a developer, I want the reviewer to re-read the files named by selected findings and their sibling sites, so that a fix cannot hide an unfixed finding by silence.
14. As a developer, I want an append-only outstanding set, so that a finding clears only on positive coverage or an explicit human decision.
15. As a developer, I want the loop state in the scratch area, so that it does not pollute the diff or the review Reports.
16. As a developer, I want `docs/reviews/` to remain human Reports only, so that no later review reads a prior verdict.
17. As a developer, I want a separate `simplify-code` skill, so that cleanup does not mix with defect fixing.
18. As a developer, I want `simplify-code` to apply refactor-only improvements directly and ask before removing features or unrequested components, so that cleanup cannot silently change product behavior.
19. As a maintainer, I want the new skills to be short and single-purpose, so that they follow the repo's ported-skill style and do not add excessive procedure.
20. As a maintainer, I want `intent-review` to remain read-only and independent, so that the fixer cannot compromise the review.
21. As a maintainer, I want `bug-review` untouched, so that its Codex rubric stays a faithful port and a separate defect lens.
22. As a maintainer, I want the human report caps unchanged, so that the reading experience stays focused.
23. As a maintainer, I want the local `implement` behavior recorded as a deliberate divergence, so that future port updates do not mistake it for a bug.
24. As a maintainer, I want an ADR recording why the handoff is separate and why the loop is not a second review skill, so that the architecture is not re-litigated.
25. As a maintainer, I want a fail-to-pass evaluation plan, so that the loop is judged by whether acting on the review fixes real defects, not by how good the prose sounds.
26. As a maintainer, I want a small set of fixtures with known defects, so that handoff shape, action classification, ledger transitions and stop conditions are testable without a full benchmark.
27. As an agent, I want the handoff to be one JSON object on stdout with progress on stderr, so that I can parse it without file handling.
28. As an agent, I want the reviewer subagent to never see the ledger or the prior handoff, so that it cannot anchor on earlier verdicts.
29. As an agent, I want the orchestrator to compare rounds, so that state transitions happen in one place.
30. As an agent, I want the fixer to receive intent, out-of-scope boundaries and footprint deltas, so that it fixes without widening scope.

## Implementation Decisions

- **Handoff mode.** `intent-review review --handoff` emits one JSON object on stdout and progress on stderr. It does not print the human report and does not save a Report. The JSON schema is versioned and documented in a new handoff reference.
- **All findings in the handoff.** The human Spotlight caps (all Critical/High, five Medium, three Low) do not apply to the handoff. Every verified finding is included.
- **Finding actions.** Each finding carries `action: fix | ask | ignore`. `fix` is a concrete, minimal remedy inside the intent and out-of-scope boundary. `ask` is intent-sensitive, or its smallest honest remedy adds state, schema, background work, retries, a new subsystem, removes a feature, or otherwise extends the change. `ignore` is informational, duplicate, or no action.
- **Stable identity.** Each finding gets a deterministic key made from location, symbol, category and a short claim slug. Array position is never the identity. A hash is allowed only when a script computes it.
- **Handoff contents.** Intent goals with IDs and `stated | inferred`, out-of-scope items, plan checks with IDs, per-goal drift, unrequested changes with IDs, structured footprint deltas, coverage of the paths and symbols actually reviewed, every verified finding, test evidence, the decision and a compact round summary.
- **Invocation change.** Remove `disable-model-invocation` from `intent-review` so the main agent can call it from `fix-review`. Keep `disable-model-invocation` on `fix-review` and `simplify-code`, because both have side effects and are started by the user.
- **One-round fixer.** `fix-review` runs one round per invocation and may run a bounded loop internally. The main agent is the orchestrator. Review and fix run in fresh subagents.
- **Modes.** Balanced is the default. It fixes all Critical/High and all `action: fix` findings, plus goal gaps, harmful unrequested changes and failed checks, and pauses on `action: ask`. Unattended mode is `--auto`; `--yolo` is an alias. It attempts `action: ask` findings when the remedy is local and reversible, leaves the hard ones as notes, and never pushes, opens a PR, merges, removes features, or changes auth, data, dependencies or configuration.
- **Round budget.** Two fix rounds by default, three absolute maximum. The loop parks with the remaining findings when the budget is exhausted; it never auto-approves, lowers severity or drops findings.
- **Targeted full rereview.** After a fix, the reviewer covers the fix diff plus every file named by a selected finding and its sibling sites. It is a fresh context and does not read the ledger or prior handoff.
- **Append-only outstanding set.** A selected finding stays outstanding until a later review covers its path and symbol and no longer reports it, or a human explicitly approves, skips or aborts. Silence and missing coverage do not clear a finding.
- **Invariant-complete fixes.** The fixer states the invariant, enumerates sibling sites in the changed area, and closes the class in one round. It uses removal-first and does not add machinery for symptoms. It runs focused verification only; the full test and lint suite belong to the later gates.
- **Ledger.** State lives under the repository's scratch area, preferring `scratch/fix-review/<slug>/` and falling back to `tmp/fix-review/<slug>/`. The loop adds that directory to the target repo's local git exclude before the first write. It stores the handoff per round, finding statuses, goal, check and unrequested-change statuses, coverage, the last decision and the next action. `docs/reviews/` stays human Reports only and is never read by a later review.
- **Human card.** The orchestrator prints a short round card: round number, finding counts, open goal, check and unrequested-change counts, asks, stop state and the next action. The human does not read the ledger.
- **Separate simplify pass.** `simplify-code` uses the smell baseline from `code-review`, applies refactor-only improvements directly, and asks before removing a feature or an unrequested component. It never runs inside the defect fix loop.
- **Implement divergence.** Keep the local `implement` behavior of committing the review's fixes once. Record it as a deliberate change in its source note rather than treating it as a contradiction with upstream documentation.
- **ADR.** Record why the handoff is separate, why the loop is not a second review skill, and why the fixer is one round with an orchestrator-owned ledger.
- **Evaluation.** Define a c-CRAB-style fail-to-pass evaluation on ten to twenty merged pull requests. Measure false positives, fix success, regressions, rounds to converge and tokens per fixed finding.

## Testing Decisions

A good test observes behavior through a public interface: the skill command, its JSON output, the ledger after a round, and the round card. It does not assert that a prompt contains a sentence or that a Markdown file has a particular shape.

The seams, from highest to lowest:

1. **`intent-review review --handoff` on a fixture diff.** Assert valid JSON, all verified findings present, actions classified, stable IDs, no human report, no saved Report.
2. **`fix-review` balanced on a fixture handoff.** Assert mechanical findings are fixed, `ask` findings pause the round, the ledger moves statuses correctly, and the card shows the next action.
3. **`fix-review --auto` and `fix-review --yolo` on the same fixture.** Assert identical behavior, that reversible asks are attempted, that hard asks are left as notes, and that nothing is pushed, merged or removed.
4. **Round budget.** Assert two rounds by default, three maximum, and a park with remaining findings when the budget is exhausted.
5. **Coverage rule.** Assert a finding stays open when the next review does not cover its file, and clears only when the file is covered and the finding is no longer reported.
6. **`simplify-code`.** Assert refactor-only improvements are applied and feature removal asks first.
7. **Human report.** Assert the caps are unchanged and the saved Markdown/HTML still match each other.

The repo has no executable test suite. The prior art is `bug-review`, which validates the reviewer's JSON before printing it. Use a small fixture repository or a checked-in fixture diff with known defects. Validate JSON with a parser, not by eye. The later fail-to-pass evaluation is the real quality gate; the fixture tests protect the interface and the state machine.

## Out of Scope

- Changing the human Report caps or the HTML template.
- Rewriting or shortening `intent-review`.
- Merging `bug-review` into `intent-review` or replacing its rubric.
- Changing the local `implement` behavior beyond recording the divergence.
- Host-specific CI, GitHub App integration, auto-merge or remote push.
- A full c-CRAB benchmark implementation. The evaluation plan is defined; the benchmark is a later phase.
- Automatic feature removal in `simplify-code`.
- A second review skill or a second copy of the review methodology.

## Further Notes

The design borrows selectively from `no-mistakes`: the `auto-fix | ask-user | no-op` action model, the append-only outstanding set, cold rereview, invariant-complete fixes, focused verification in the fix round, and parking when the round budget is exhausted. It does not borrow the local git proxy, daemon, SQLite, TUI or nine-step pipeline.

The main agent is the orchestrator. The human starts `fix-review`, answers `ask` findings in balanced mode or reviews the result later in unattended mode, and merges. The ledger, not the human, remembers the loop.
