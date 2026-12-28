---
name: diagnosing-bugs
description: Diagnosis loop for hard bugs and performance regressions. Use when the user says "diagnose"/"debug this", or reports something broken/throwing/failing/slow.
argument-hint: "[--full] [bug description]"
---

# Diagnosing Bugs

A discipline for hard bugs. Skip phases only when explicitly justified.

## Embedded repair

When another skill calls this skill, apply this section instead of standalone rules below for checkout selection, user questions, HITL scripts, loop/minimise stop gates, hypothesis display, commit-message authoring and Phase 7. Standalone runs skip this section.

- **Caller gates win:** follow the brief's reproduction, protection and stop rules; this section never relaxes them. Brief fields: checkout, branch, expected HEAD, one item or cluster, item IDs, symptom/evidence and expected outcome, scope/authorized paths, repository rules, holds/decisions, proof rules and a git-excluded `patch_dir` for unverified patches. Briefs do not pass `--full`.
- **In place and unattended:** use the given checkout, branch and expected HEAD without calling `worktree`, creating/switching branches or checkouts, committing, pushing, merging or rewriting history. Edit only authorized paths; a new protected remedy stays unedited and returns `blocked` with `proposed_remedy`. Obey the brief's redaction format if given. Never ask the user or show hypothesis checkpoints, and never use `scripts/hitl-loop.template.sh` (human-only reproduction is `blocked`). Follow the caller's stop rules when returning `blocked` on scope, policy, checkout/HEAD or contradictory evidence.
- **Runnable defects:** short path for an obvious cause, full investigation only when the cause is uncertain, intermittent, performance-related or contradicted. Reproduce with a tight pass/fail loop and state the confirmed hypothesis. A missing test seam alone is not static: use a non-test loop (curl, CLI, script or harness) and Phase 5's missing-seam rule. Rerun the original scenario and clean probes. An unreproduced runtime defect returns `not reproduced` with no repair; a missing prerequisite returns `blocked`.
- **Authorized static fallback:** only when the brief explicitly authorizes static proof AND the item has no executable runtime symptom loop, record why no loop exists and use the brief's proof rule with `reproduction` = `not applicable`. Never fabricate red evidence. Leave the caller's existing gates for missing requirements and reversals intact.
- **Clean exit:** leave verified changes uncommitted for the caller. On a non-repair result, save only your edits (including new files) to a patch in `patch_dir`, then undo only those edits and remove only files you created to return to clean expected HEAD; if clean expected HEAD cannot be confirmed, report it immediately. Remove all `[DEBUG-...]` logs, probes, temporary mutations and throwaway files.
- **Return:** `reproduction` (`reproduced`, `not reproduced`, `blocked` or `not applicable`), `hypothesis`, `changed_paths`, `tests` (commands and results), `regression_test` (path or missing seam), `evidence` (redacted commands/output or static proof), `cleanup_status` and `residual_risks`; when blocked, also `blocked_reason` and `proposed_remedy`, and `patch_path` when edits were saved.

Use `$ARGUMENTS` or the words following `diagnosing-bugs`. Strip `--full` before deriving the task slug. `--full` skips the short path and runs the full investigation.

**Select the task checkout before writing.** Call the Skill tool with "worktree" for this task. Derive the task slug from the bug or branch; use a branch named by the user when present. Pass the task slug and any named branch. Reuse a matching checkout or existing branch before creating a new one. Scope all tools and children to the selected checkout.

Read and apply the [technical decision principles](../codebase-design/references/technical-decisions.md).

**Short path:** for an obvious cause, reproduce the exact symptom and confirm the cause with a focused check. Add a failing regression test at a meaningful interface, apply the smallest fix and rerun both checks (Phase 5). Clean up probes. Escalate to the full investigation below if the explanation is uncertain, intermittent, performance-related or the check contradicts it.

When exploring the codebase, read `GLOSSARY.md` (if it exists) to get a clear mental model of the relevant modules, and check ADRs in the area you're touching.

## Redact

This skill has you show commands, outputs and captured artifacts. **Redact every secret first**: write `<REDACTED>` in its place. Build loops against env vars, so the credential stays in the environment rather than in what you show. Captured artifacts carry auth headers: quote only the lines that carry the signal.

If the redacted output is not enough to diagnose the bug, say so and ask the user.

## Phase 1: Build a feedback loop

**This is the skill.** Everything else is mechanical. If you have a **tight** pass/fail signal for the bug (one that goes red on _this_ bug), you will find the cause; bisection, hypothesis-testing, and instrumentation all just consume it. If you don't have one, no amount of staring at code will save you.

Spend disproportionate effort here. **Be aggressive. Be creative. Refuse to give up.**

### Ways to construct one, in roughly this order

1. **Failing test** at whatever seam reaches the bug: unit, integration, e2e.
2. **Curl / HTTP script** against a running dev server.
3. **CLI invocation** with a fixture input, diffing stdout against a known-good snapshot.
4. **Headless browser script** (Playwright / Puppeteer) that drives the UI and asserts on DOM/console/network.
5. **Replay a captured trace.** Save a real network request / payload / event log to disk; replay it through the code path in isolation.
6. **Throwaway harness.** Spin up a minimal subset of the system (one service, mocked deps) that exercises the bug code path with a single function call.
7. **Property / fuzz loop.** If the bug is "sometimes wrong output", run 1000 random inputs and look for the failure mode.
8. **Bisection harness.** If the bug appeared between two known states (commit, dataset, version), automate "boot at state X, check, repeat" so you can `git bisect run` it.
9. **Differential loop.** Run the same input through old-version vs new-version (or two configs) and diff outputs.
10. **HITL bash script.** Last resort. If a human must click, drive _them_ with `scripts/hitl-loop.template.sh` so the loop is still structured. Captured output feeds back to you.

Build the right feedback loop, and the bug is 90% fixed.

### Tighten the loop

Treat the loop as a product. Once you have _a_ loop, **tighten** it:

- Can I make it faster? (Cache setup, skip unrelated init, narrow the test scope.)
- Can I make the signal sharper? (Assert on the specific symptom, not "didn't crash".)
- Can I make it more deterministic? (Pin time, seed RNG, isolate filesystem, freeze network.)

A 30-second flaky loop is barely better than no loop; a 2-second deterministic one is tight, a debugging superpower.

### Non-deterministic bugs

The goal is not a clean repro but a **higher reproduction rate**. Loop the trigger 100×, parallelise, add stress, narrow timing windows, inject sleeps. A 50%-flake bug is debuggable; 1% is not, so keep raising the rate until it's debuggable.

### When you genuinely cannot build a loop

Stop and say so explicitly. List what you tried. Ask the user for: (a) access to whatever environment reproduces it, (b) a redacted captured artifact (HAR file, log dump, core dump, screen recording with timestamps), or (c) permission to add temporary production instrumentation. Do **not** proceed to hypothesise without a loop.

### Completion criterion: a tight loop that goes red

Phase 1 is done when the loop is **tight** and **red-capable**: you can name **one command** (a script path, a test invocation, a curl) that you have **already run at least once** (show the invocation and its output, redacted), and that is:

- [ ] **Red-capable**: it drives the actual bug code path and asserts the **user's exact symptom**, so it can go red on this bug and green once fixed. Not "runs without erroring"; it must be able to _catch this specific bug_.
- [ ] **Deterministic**: same verdict every run (flaky bugs: a pinned, high reproduction rate, per above).
- [ ] **Fast**: seconds, not minutes.
- [ ] **Agent-runnable**: you can run it unattended; a human in the loop only via `scripts/hitl-loop.template.sh`.

If you catch yourself reading code to build a theory before this command exists, **stop: jumping straight to a hypothesis is the exact failure this skill prevents.** No red-capable command, no Phase 2.

## Phase 2: Reproduce + minimise

Run the loop. Watch it go red as the bug appears.

Confirm:

- [ ] The loop produces the failure mode the **user** described, not a different failure that happens to be nearby. Wrong bug = wrong fix.
- [ ] The failure is reproducible across multiple runs (or, for non-deterministic bugs, reproducible at a high enough rate to debug against).
- [ ] You have captured the exact symptom (error message, wrong output, slow timing) so later phases can verify the fix actually addresses it.

### Minimise

Once it's red, shrink the repro to the **smallest scenario that still goes red**. Cut inputs, callers, config, data, and steps **one at a time**, re-running the loop after each cut, and keep only what's load-bearing for the failure.

Why bother: a minimal repro shrinks the hypothesis space in Phase 3 (fewer moving parts left to suspect) and becomes the clean regression test in Phase 5.

Done when **every remaining element is load-bearing**: removing any one of them makes the loop go green.

Do not proceed until you have reproduced **and** minimised.

## Phase 3: Hypothesise

Generate **3–5 ranked hypotheses** before testing any of them. Single-hypothesis generation anchors on the first plausible idea.

Each hypothesis must be **falsifiable**: state the prediction it makes.

> Format: "If <X> is the cause, then <changing Y> will make the bug disappear / <changing Z> will make it worse."

If you cannot state the prediction, the hypothesis is a vibe: discard or sharpen it.

**Show the ranked list to the user before testing.** They often have domain knowledge that re-ranks instantly ("we just deployed a change to #3"), or know hypotheses they've already ruled out. Cheap checkpoint, big time saver. Don't block on it; proceed with your ranking if the user is AFK.

## Phase 4: Instrument

Each probe must map to a specific prediction from Phase 3. **Change one variable at a time.**

Tool preference:

1. **Debugger / REPL inspection** if the env supports it. One breakpoint beats ten logs.
2. **Targeted logs** at the boundaries that distinguish hypotheses.
3. Never "log everything and grep".

**Tag every debug log** with a unique prefix, e.g. `[DEBUG-a4f2]`. Cleanup at the end becomes a single grep. Untagged logs survive; tagged logs die.

**Perf branch.** For performance regressions, logs are usually wrong. Instead: establish a baseline measurement (timing harness, `performance.now()`, profiler, query plan), then bisect. Measure first, fix second.

## Phase 5: Fix + regression test

Write the regression test **before the fix**, but only if there is a **correct seam** for it.

A correct seam is one where the test exercises the **real bug pattern** as it occurs at the call site. If the only available seam is too shallow (single-caller test when the bug needs multiple callers, unit test that can't replicate the chain that triggered the bug), a regression test there gives false confidence.

**If no correct seam exists, that itself is the finding.** Note it. The codebase architecture is preventing the bug from being locked down. Flag this for the next phase.

If a correct seam exists:

1. Turn the minimised repro into a failing test at that seam.
2. Watch it fail. If you forced the red by mutating code or a fixture, `diff` against a pristine copy to prove the mutation landed before you trust it.
3. Apply the fix.
4. Watch it pass.
5. Re-run the Phase 1 feedback loop against the original (un-minimised) scenario.

## Phase 6: Cleanup

Required before declaring done:

- [ ] Original repro no longer reproduces (re-run the Phase 1 loop)
- [ ] Regression test passes (or absence of seam is documented)
- [ ] All `[DEBUG-...]` instrumentation removed (`grep` the prefix)
- [ ] Throwaway prototypes deleted (or moved to a clearly-marked debug location)
- [ ] The hypothesis that turned out correct is stated in the commit / PR message, so the next debugger learns

## Phase 7: Recommend cleanup

End your final response with exactly one line in one of these forms, keeping the reason to one sentence and keeping the parenthetical:

```text
**Cleanup:** **Recommended** - <one-sentence reason> (ignore if model-invoked by another skill)
**Cleanup:** **Optional** - <one-sentence reason> (ignore if model-invoked by another skill)
**Cleanup:** **Not needed** - <one-sentence reason> (ignore if model-invoked by another skill)
```

Always print the line; the parenthetical tells model-invoked callers to ignore it. Base the verdict on the size and shape of the diff, for example several files, new indirection or duplication; a small localized fix is usually not needed, and no edit uses **Not needed**.
