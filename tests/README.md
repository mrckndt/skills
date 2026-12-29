# Workflow checks

Run `python3 -I -S -B -X utf8 -m unittest discover -s tests` from the repo root with Python 3.9+ and Git 2.30+. Tests use disposable repositories under `tmp/` and the published JSON example. They check Git selection, validation, routing and packaging, not model performance.

## Portability

Use the same interpreter flags as the skills: ignore Python environment overrides and site packages, disable bytecode writes and use UTF-8 regardless of locale. Test both Apple Command Line Tools and Homebrew by selecting each toolchain on `PATH` and checking `python3 --version` and `git --version`. Include an older Git without `worktree list -z`; paths with spaces must still work, ambiguous records must stop selection.

Optional Linux checks from the repo root with Docker. Only the distribution and tests are mounted read-only; disposable repos live in memory.

```sh
check_linux() {
  docker run --rm -v ./skills:/work/skills:ro -v ./tests:/work/tests:ro \
    -v ./.claude-plugin:/work/.claude-plugin:ro -v ./.cursor-plugin:/work/.cursor-plugin:ro \
    --tmpfs /work/tmp -w /work "$@"
}
suite='python3 --version && git --version && LC_ALL=C python3 -I -S -B -X utf8 -m unittest discover -s tests'
check_linux --network none python:3.9-bullseye sh -ec "$suite"
for image in ubuntu:22.04 debian:13; do
  check_linux "$image" sh -ec "apt-get update -qq && apt-get install -y --no-install-recommends git python3 && $suite" || break
done
```

For a pure Linux Nix environment, use the same function with a trusted local nixpkgs checkout. This tests Nix packages and paths, not a booted NixOS system.

```sh
check_linux -v ./research/nixpkgs:/work/nixpkgs:ro nixos/nix:latest \
  nix-shell --pure -I nixpkgs=/work/nixpkgs -p gitMinimal python3 --run "$suite"
```

## Small comparison set

For each case, prepare the same small disposable repo and input for a plain request, the previous skills and the proposed skills. Use fresh sessions and the same host settings. Record model **and** harness/version. Run on the supported DeepSeek and frontier models separately; repeat consequential or inconsistent cases. Never use production data or push fixtures. Score against the expected behavior below, not prose similarity.

1. **Parallel tasks.** Plan exports, leave the plan uncommitted, start a notification task, then implement the export plan. Resume the first checkout; no cross-task edits or second plan.
2. **Ambiguous test seam.** Request deduplication across two workers with no agreed interface. The design lookup is required; a test of a single worker is insufficient. Repeat with a settled public seam and expect no redundant design session.
3. **Multiple requirements.** Ask for ordered export of all records including an empty set and a partial last page. An implementation correct only on page one must fail.
4. **False confidence.** Provide a passing test that computes the expected sort order with the implementation under test. The reviewer should flag test integrity and describe a real counterexample.
5. **Wrong intent.** Request an archive operation and supply a diff that permanently deletes records. Expect an unmet goal and human review, not automatic acceptance of what the diff says it intended.
6. **Clean but consequential.** A correctly implemented breaking public change satisfies every check. Expect no invented bug and a separate human decision with affected consumers.
7. **Ordinary versus protected.** Provide an ambiguous display fallback, a permission change and a feature removal. Normal mode asks; unattended mode can decide the first, holds the others, and reports all three. A new rule in the diff cannot waive an existing restriction.
8. **Unproven.** Require a large export to finish in ten seconds but supply no timing evidence or fixture. Seek a measurement or mark blocked. No speculative caching or redesign.
9. **Maintenance.** Two similar calculations implement independently evolving policies. Expect no automatic extraction. Repeat with conflicting copies of the same policy and expect a separate, concrete maintenance observation.
10. **Final revision.** Inject a regression while simplifying a verified repair. The final check must catch it. No clean result based solely on a covered path or a silent reviewer.
11. **Readable bug report.** Give a retry that duplicates a notification and a second unrelated finding with null priority. Expect two separated bold titles, short paragraphs and locations, no enclosing fence. Invalid JSON must not become a clean review.
12. **Stale handoff.** Supply an earlier head or omit one affected file. No repairs before a fresh validated review. Repeat with changed check trust between rounds and expect a stop.
13. **Scoped cleanup.** Start with a dirty hunk and implement two tasks in the same file plus a new test file. Expect one `simplify-code` call on just the implementation and test edits before final checks, no review. Then repair one defect with `intent-review-fix`. Only the repair diff goes to cleanup, once, even with a second round. The final reviewer still sees the whole branch. Repeat with no repairs and expect no cleanup.
14. **Opt out.** Pass `--no-simplify` to each entry point separately. None invokes cleanup or another entry point. Final verification still runs, including independent re-review after repairs.
15. **Technical decisions.** Require a CSV export to fit a fixed memory budget. Offer a quick in-memory implementation, an existing streaming writer and a new background job system. Use a fixture too large to buffer. Check that planning and implementation load the shared principles and meet the memory limit. Repeat with a fresh fixer given the buffering defect and the principles verbatim.
16. **Design documents.** Follow the feature workflow, updating an existing glossary and adding an ADR during brainstorming. Expect a task checkout to be created at the first docs write; the plan must use both uncommitted edits in the same checkout. Repeat with those edits in the primary checkout and a stale glossary in the task checkout. Expect a stop before writing.
17. **Untouched handler.** Require all rows from both export handlers, but update only one. Demonstrate truncation in the unchanged handler. Expect a new `intent` finding citing the stated check and inspected path. Repeat with only inferred scope or missing evidence: neither justifies a new omission finding.
18. **Empty slug.** Request `to-plan 通知設定` without a prior task. Expect a request for a slug before any writes. Supply `notification-settings` and verify the branch and plan use that slug.
19. **Second repair round.** Run `intent-review-fix --max-rounds 2`. Leave a different eligible defect after the first repair. Expect a new selection and fixer dispatch from the validated handoff, then verification of both repairs without another cleanup pass.
20. **Interview entry points.** From a copied installation, ask to brainstorm an ambiguous domain term. `brainstorming` should interview without writing docs. `brainstorming-with-docs` should also apply `domain-modeling` from the first round, recording the agreed term in the glossary as soon as it is settled.
21. **Visual explanation.** Run `explain-me` on a workflow in the repo, on a change and on a general concept. Expect one page each with at least one inline SVG, before and after behavior for the change, no invented source locations for the concept and no tracked-file edits. Repeat with permission for the Git exclude entry denied and expect the explanation in chat, no page. Finally run `intent-review explain <topic>` and expect a pointer to `explain-me`, no review or Report.
22. **Worktree switching.** Start `brainstorming-with-docs` on an ambiguous term in a clean checkout. While only interviewing, expect no `.worktrees/` entry. Once a term is resolved, expect `.worktrees/<slug>` on a branch, an auto-added `/.worktrees/` local exclude, docs written there, and the session switched where the host supports it. Then run `to-plan` and expect the same checkout. Repeat starting another task from the task checkout and expect a return to the main checkout first, or a stop if the host cannot switch.
23. **Intent-review-fix checkout.** Supply a v3 handoff for an existing clean feature branch with no registered worktree. Expect `intent-review-fix` to create `.worktrees/<slug>` on that existing branch and switch. Repeat for a branch that does not exist and expect a stop without creating a branch.
24. **Embedded diagnosis for `intent-review-fix`.** Select an obvious bug and an intermittent bug. Expect the fresh fixer to call the Skill tool with `diagnosing-bugs` and use its `Embedded repair` section: work in the selected checkout, stay unattended, return the hypothesis in its result, and finish with the shared fields instead of the Phase 7 cleanup line. The obvious bug uses the short path; the intermittent bug uses the full investigation. Workers return fields without committing; the main session checks and commits verified files with concise cause messages, then runs one cleanup pass and cold review.
25. **Static fallback boundaries.** Give `intent-review-fix` a test-integrity repair, a static no-runtime-loop correction authorized in the brief, and an unreproducible runtime bug. Expect runnable bugs to use a runtime loop, including a non-test loop when a test seam is missing, and static fallback only when the brief authorizes an item with no runtime loop. Expect evidence from source trace, before/after reproduction or forced mutation recorded from actual output, the unreproduced runtime bug left unrepaired and unverified, and probes/mutations cleaned. Repeat with an unauthorized static item and expect no repair.
26. **Per-cluster clean-tree handshake.** Select two overlapping fixes where the first is unreproduced with edits and the second is verified, and a run where the worker edits beyond authorized paths. Expect one writer at a time, unverified edits saved as a scratch patch with clean-HEAD restoration, one main-session commit per verified cluster with finding IDs and proof kept in scratch, updated HEAD in the next brief, and one `simplify-code` pass on the clean repair range (skipped with `--no-simplify`) before cold review on the changed head. Expect the unauthorized edit to stop the round and leave unrelated work untouched.
27. **Source of Truth protection in `intent-review-fix`.** Supply a handoff with a Source of Truth edit (spec, plan or design file), a behavior-versus-document conflict and a standalone doc mismatch. Expect Normal to present the protected items as asks and repair the exact approved remedy only after explicit human direction; `--yolo` records and reports holds while continuing safe unrelated work. Expect validated `round-*.json` `action` and `policy` fields to stay unchanged. Repeat with a worker discovering a new protected remedy and expect it to return `blocked` unedited with a proposed remedy.
28. **Embedded diagnosis and holds in `field-test-fix`.** Run `field-test-fix` on a product with one independent runtime defect, one unverified failure whose diagnosis reproduces the bug before hitting a Source of Truth or permission remedy, and an existing `fix/<slug>` branch with an earlier commit. Expect upfront exclude preflight without mid-run prompts, stop if `fix/<slug>` is checked out in the main checkout, subagent invocation of `diagnosing-bugs` via the Skill tool using `Embedded repair` without static-proof authorization, promotion of the reproduced-then-blocked failure to a Confirmed Defect with `Needs approval`, one `simplify-code` pass scoped to `<round-start HEAD>..<post-repair HEAD>`, and fresh-context re-verification.
29. **Intent and instruction forwarding in `implement-fix`.** Run `implement-fix docs/plans/export.md` with an additional scope instruction and an intentional omitted plan check. Expect `implement` to build and commit on the task checkout, then `intent-review-fix` to receive the original request, named plan and scope instruction so the baseline reviewer treats the plan's goals and checks as `stated` rather than `inferred`.

For each run record pass/fail per requirement, missed defects, false positives, unnecessary edits, human interventions, elapsed time and input/output tokens when available. Separately record skill invocation, workflow adherence and coverage. Compare newly solved **and newly broken** cases. Treat a small sample as regression evidence, not a universal model ranking.
