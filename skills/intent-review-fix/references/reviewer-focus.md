# Reviewer focus and outgrowth

Adapted from Infinitary's served review guidance (https://github.com/infinitary-labs/infinitary-apps at `3cf95ba1d2099cdc22649c752d497d16dbd1cba9`, MIT, Copyright (c) 2026 Infinitary Labs, Inc.): the comment focus from `resources/runbooks/care/review.md`, the rest of the quality focus and the outgrowth wording from `src/core/orchestrator/reviewBrief.ts`.

## Reviewer brief focus

Add to every fresh reviewer brief, without changing `intent-review`'s steps or Verifier criteria:

- Record over-engineering (machinery the goals do not need), comments that restate the code, excuse a shortcut or tell how the code came to be, and non-factual stale documentation as `maintenance` entries, each naming a concrete maintenance cost: a future change made harder or a demonstrated inconsistency. These never block.
- A factual claim in changed documentation or help text that the code contradicts stays a `docs` finding.
- Name each new or edited test that the builder evidence shows without a see-it-fail result in `notes`.

## Outgrowth (main session, Select work)

Facts: at every reviewed head record in `<run-dir>` the added plus deleted lines from the merge base (`git diff --numstat <base> <head>`), counting generated and lock files apart. The first reviewed size is the round-0 head's.

Judge only when the change has grown since its first reviewed round or the plan gives a size estimate. A change has clearly outgrown its plan when it is well past the plan's estimate, or, where the plan gives none, when review rounds have kept adding machinery the plan never named (new records, fields, states, recovery paths or subsystems) to answer findings, so that it is now several times its first reviewed size and the next fixes would extend that same machinery. Machinery that serves a guarantee the plan's goal implies still counts when the plan did not name it: whether the guarantee is worth that size is the person's call. Growth that only finishes what the plan named is not outgrowing it, and neither is growth an answer in the ledger already accepted, until the change outgrows what that answer accepted.

When the change has clearly outgrown its plan, present one outgrowth decision with the other `ask` items before dispatch: the first reviewed and current sizes, what it builds that the plan did not name, a quote of the plan's nearest sentence, and three options each with a rough size (a smaller usable step, a simpler design that keeps every guarantee, or going on as built), naming the recommended one. That round, a selected fix that would extend that machinery (another record, field, state, check, rule or code path for it) waits for the answer; a fix that only restores base-branch behavior, rewords text or corrects a comment still proceeds. Record the answer in the ledger: going on as built is an `accepted_exception` whose claim names the accepted size and machinery; a smaller step or simpler design is a `human_direction`.
