---
name: diagnosing-bugs
description: Diagnosis loop for hard bugs and performance regressions. Use when the user says "diagnose"/"debug this", or reports something broken/throwing/failing/slow.
argument-hint: "[--full] [bug description]"
---

# Diagnosing Bugs

A discipline for hard bugs. Skip phases only when explicitly justified.

Read and apply the [technical decision principles](../codebase-design/references/technical-decisions.md).

## Embedded repair

When another skill calls this skill, use this section in place of `Standalone setup`, user prompts and hypothesis checkpoints, HITL scripts, loop stop gates, commit messages, redaction and Phase 7. Standalone runs skip this section and start at `Standalone setup`.

- **Brief and gates:** Follow the brief's checkout, branch, expected HEAD, Checkout scope brief line, items or clusters, item IDs, symptom and evidence, expected outcome, authorized paths, rules, holds, decisions, proof rules, redaction format and optional git-excluded `patch_dir`. Apply [Checkout scope](../worktree/references/checkout-scope.md) with `<checkout>` set to the brief's checkout root and enforce the brief's reproduction, protection and stop gates. Take the brief as input; use `--full` only in standalone runs.
- **In place, unattended:** Work in `<checkout>` on its supplied branch and HEAD. Leave `worktree`, branch/checkout changes, commits, pushes, merges and history edits to the caller. Edit only authorized paths; return a new protected remedy unedited as `blocked` with `proposed_remedy`. Work unattended: skip the Phase 3 checkpoint and `scripts/hitl-loop.template.sh`, return the hypothesis in the result, and return `blocked` with `blocked_reason` when a human-only reproduction, redaction gap or missing prerequisite prevents progress. Use the brief's redaction format, or the Redact section when none is given. Apply the brief's stop rules to blocked scope, policy, checkout/HEAD or contradictory evidence.
- **Runnable defects:** Follow the diagnosis method below (`Short path and context` by default, full investigation under its escalation conditions). Reproduce with a tight loop and state the hypothesis. A missing test seam still needs a runtime loop (curl, CLI, script or harness), then Phase 5's missing-seam rule. Return `not reproduced` without edits when the defect does not reproduce, and `blocked` for a missing prerequisite.
- **Static proof:** Use the brief's static proof rule only when it explicitly authorizes an item with no executable runtime loop; record why and return `reproduction: not applicable`. Record red only from observed output; prove any forced mutation against a pristine copy and clean it before return.
- **Clean exit:** Leave verified changes uncommitted. Remove every `[DEBUG-...]` log, probe, temporary mutation and throwaway file in `<checkout>`. On `not reproduced` or `blocked`, save only your edits (including new files) as a patch in `patch_dir` when supplied, restore clean expected HEAD in `<checkout>` and remove only files you created, reporting any mismatch immediately.
- **Result:** Return `reproduction` (`reproduced`, `not reproduced`, `blocked` or `not applicable`), `hypothesis`, `changed_paths`, `tests` (commands/results), `regression_test` (path or missing seam), `evidence`, `cleanup_status` and `residual_risks`; add `blocked_reason` and `proposed_remedy` when blocked and `patch_path` when a patch was saved. End with these fields in place of the Phase 7 cleanup line.

## Standalone setup

Input: `$ARGUMENTS`

Read `Input` above if substituted; otherwise use the caller-supplied arguments or user request. Strip `--full` before deriving the task slug. `--full` skips the short path and runs the full investigation.

**Select the task checkout before writing.** Call the Skill tool with "worktree" for this task. Derive the task slug from the bug or branch; pass `--branch` for a user-named branch or an active task branch already selected in this session. Reuse a matching checkout or existing branch before creating a new one. Set `<checkout>` to the selected path and apply [Checkout scope](../worktree/references/checkout-scope.md) for every command and file path in `<checkout>` (loops, probes, bisects, tests and scripts included), giving children `<checkout>` and the Checkout scope brief line.

## Short path and context

**Short path:** For an obvious cause, build and run a focused check that goes red on the exact symptom and confirms the cause. Add a failing regression test at a correct seam (observed red before the fix), or record the missing seam and use the runtime check (Phase 5). Apply the smallest fix, rerun the reproduction and any regression test to confirm green, and clean up probes. Escalate to the full investigation below if the cause is uncertain, the bug is intermittent or performance-related, the first focused check misses the exact symptom or contradicts the cause, or the first fix leaves either check red (undo the failed candidate fix without disturbing unrelated work so the full investigation starts from the original failing baseline).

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

In standalone runs, always print the line; the parenthetical tells model-invoked callers to ignore it if emitted outside `Embedded repair`. Base the verdict on the size and shape of the diff, for example several files, new indirection or duplication; a small localized fix is usually not needed, and no edit uses **Not needed**.
