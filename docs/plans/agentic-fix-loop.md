# Agentic fix loop: handoff, lean fixer, self-contained simplify

## Problem Statement

The skill set had a coupled build-and-review flow (`implement` always ran `code-review` + one fix pass) and no bounded review-and-fix loop. `intent-review` has the strongest intent and verification methodology, but it produced only a human report with no machine-readable handoff. Meanwhile, `code-review`'s Spec axis overlapped `intent-review` while its Standards and Fowler smell baseline were report-only.

We want a minimal, pluggable skill set where every SDLC stage is optional, skills stay short and add minimal permanent context load, and fixing review findings is automated without burying the model in heavy prose state machines.

## Solution

1. **Compact machine handoff on `intent-review`:** `intent-review review --handoff` emits one JSON object on stdout (all verified findings, intent/drift, footprint, `coverage.reviewed_paths`, tests, decision) with progress on stderr and no saved Report. `intent-review` keeps `disable-model-invocation: true` so it costs zero context load when unused.
2. **Lean, single-file `fix-review` skill:** Orchestrated by the main agent with fresh reviewer and fixer subagents, capped at 2 rounds by default (3 max). Per-round handoffs (`round-0.json`, `round-<n>.json`) and settled human answers (`decisions.md`) live in a git-excluded scratch folder (`scratch/fix-review/<slug>/` or `tmp/fix-review/<slug>/`).
   - **Default mode** follows the `no-mistakes` action model: auto-fixes all `new` `action: fix` findings (any severity) plus open stated-goal and plan-check gaps, and pauses on `action: ask` (intent-sensitive, inferred-goal gaps, access-policy ambiguity, or remedy adds durable state, schema, retries/background work, a new subsystem, or removes a component).
   - **`--yolo` mode** is hands-off on the local feature branch: attempts both `action: fix` and `action: ask` `new` findings without pausing and lists every `ask` judgment call on the final card for human diff review. Neither mode ever pushes, opens a PR, merges, rewrites history, or commits on the default branch.
3. **Self-contained `simplify-code` + decoupled `implement`:** Port `code-review`'s repo-standards override rules and twelve Fowler smells into `simplify-code`, remove `code-review`, decouple `implement` from calling `code-review`, and update `tdd` to point post-loop refactoring to `simplify-code`. `fix-review` runs `simplify-code` automatically once at the end (forward-only, never looping back into defect review); `simplify-code` also remains callable standalone.

## Implementation Decisions

- **Handoff mode (`skills/intent-review/references/handoff.md`).** Version `1` JSON on stdout, progress on stderr, read-only (no `docs/reviews/` write). Uncapped verified findings. Each finding carries `action: fix | ask | ignore` classified by both topic and remedy; missing/unclear defaults to `ask`; `pre-existing` is never `fix`.
- **Two clear modes (`skills/fix-review/SKILL.md`).** Drop `--auto`. Default = `no-mistakes` action routing (`fix` auto, `ask` pause, `ignore` skip). `--yolo` = hands-off local mode attempting both `fix` and `ask`.
- **Minimal state instead of a 6-status ledger.** Store `round-0.json`, `round-<n>.json`, and `decisions.md` in git-excluded `scratch/fix-review/<slug>/` (fallback `tmp/`). Avoid duplicating state-machine prose across multiple files.
- **Cold reviewer isolation + settled decisions + revert-over-patch.** Reviewer subagents receive `<skill-dir>/../intent-review/` files, the target diff focused on edited files and sibling sites, the intent, and `Settled decisions (do not re-raise)` from `decisions.md`. They never read `scratch/fix-review/`, `tmp/fix-review/`, prior handoffs, or `docs/reviews/`. If a defect lives in over-engineered code a prior fix round added, the reviewer emits one `ask` recommending reverting to the minimal fix instead of piling patches on top.
- **Positive coverage check.** A fix is verified only when `coverage.reviewed_paths` includes the edited file and the cold re-review no longer reports the defect. Silence without coverage warns and parks rather than declaring clean.
- **Invariant-complete, removal-first fixes.** The fixer states the violated invariant, closes every sibling site in the changed area in one round, prefers removing unrequired paths over hardening them, runs focused verification only, and commits on the feature branch.
- **Forward-only simplify pass.** `fix-review` runs `simplify-code` once after the defect loop finishes. Refactor-only cleanups apply directly; feature/component removals ask first in Default mode and are listed as notes on the card in `--yolo`.
- **Pluggable SDLC.** `implement` builds (with `tdd`), tests, and commits without forcing a review step. `code-review` is removed; `bug-review` remains untouched for fast bug checks; OpenSpec remains optional across plan/align, spec, and build.

## Testing Decisions

Validate through observable interfaces rather than checking prose wording:

1. **JSON validity:** Validate plugin manifests and the `handoff.md` JSON example with `python3 -m json.tool`.
2. **`intent-review review --handoff` on a fixture diff:** Valid JSON on stdout, all verified findings present with `action` and `coverage.reviewed_paths`, no saved Report.
3. **`fix-review` default mode:** Fixes `action: fix` findings, pauses on `action: ask`, records answers in `decisions.md`, passes settled decisions to cold re-reviews, verifies `coverage.reviewed_paths`, and runs `simplify-code` once at the end.
4. **`fix-review --yolo`:** Attempts both `fix` and `ask` locally on a feature branch, notes judgment calls and feature-removal candidates on the card, respects the 2/3 round cap, and never pushes or merges.
5. **Standalone `simplify-code`:** Enforces documented repo standards over Fowler smells, applies refactor-only batches with focused checks, and asks before feature removal.

## Out of Scope

- Rewriting `intent-review` or touching `bug-review`.
- Host-specific CI, GitHub App integration, auto-merge, or remote push.
- A full c-CRAB benchmark implementation and standalone evaluation harness (deferred to a follow-up phase).
- Adding `diagnosing-bugs` (planned as a separate follow-up).
