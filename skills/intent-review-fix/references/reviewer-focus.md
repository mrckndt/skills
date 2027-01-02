# Reviewer focus and outgrowth

## Reviewer brief focus

Add to every fresh reviewer brief, without changing `intent-review`'s steps or Verifier criteria:

- Record over-engineering (machinery the goals do not need), comments that repeat the code, narrate its history or apologize for a shortcut, and non-factual stale documentation as `maintenance` entries, each naming a concrete maintenance cost: a future change made harder or a demonstrated inconsistency. These never block.
- A factual claim in changed documentation or help text that the code contradicts stays a `docs` finding.
- Name each new or edited test that the builder evidence shows without a see-it-fail result in `notes`.

## Outgrowth (main session, Select work)

Facts: at every reviewed head record in `<run-dir>` the added plus deleted lines from the merge base (`git diff --numstat <base> <head>`), counting generated and lock files apart. The first reviewed size is the round-0 head's.

Judge only when the change has grown since its first reviewed round or the plan gives a size estimate. Treat a change as outgrown when it is far beyond the plan's estimate or, without an estimate, when successive rounds answered findings by building machinery the plan never mentioned (extra records, fields, states, recovery paths or subsystems) until the change is several times its first reviewed size and the next fixes would grow that machinery further. Unplanned machinery still counts when it serves a guarantee the goal implies; whether that guarantee justifies the size is for the person to decide. Completing what the plan named is not outgrowth, nor is growth a ledger answer already accepted, unless the change grows past what that answer covered.

When the change has clearly outgrown its plan, present one outgrowth decision with the other `ask` items before dispatch: the first reviewed and current sizes, what it builds that the plan did not name, a quote of the plan's nearest sentence, and three options each with a rough size (a smaller usable step, a simpler design that keeps every guarantee, or going on as built), naming the recommended one. That round, a selected fix that would extend that machinery (another record, field, state, check, rule or code path for it) waits for the answer; a fix that only restores base-branch behavior, rewords text or corrects a comment still proceeds. Record the answer in the ledger: going on as built is an `accepted_exception` whose claim names the accepted size and machinery; a smaller step or simpler design is a `human_direction`.
