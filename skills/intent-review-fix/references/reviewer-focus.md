# Reviewer focus and outgrowth

## Reviewer brief focus

Add to every fresh reviewer brief, without changing `intent-review`'s steps or Verifier criteria:

- Record over-engineering (machinery the goals do not need), comments that repeat the code, narrate its history or apologize for a shortcut, and non-factual stale documentation as `maintenance` entries, each naming a concrete maintenance cost: a future change made harder or a demonstrated inconsistency. These never block.
- A factual claim in changed documentation or help text that the code contradicts stays a `docs` finding.
- Name each new or edited test that the builder evidence shows without a see-it-fail result in `notes`.
- When no builder evidence was supplied, record that omission in `notes`.

## Outgrowth (main session, Select work)

Facts: at every reviewed head record in `<run-dir>` the added plus deleted lines from the merge base (`git diff --numstat <base> <head>`), counting generated and lock files apart. The first reviewed size is the round-0 head's.

Make this judgment only if the plan estimates a size or the change is larger now than at round 0. Treat a change as outgrown when it is far beyond the plan's estimate or, without an estimate, when successive rounds answered findings by building machinery the plan never mentioned (new data records, extra states or fallback logic, whole new components) until it has multiplied in size since round 0 and further fixes would only enlarge that machinery. Unplanned machinery still counts when it serves a guarantee the goal implies; whether that guarantee justifies the size is for the person to decide. Finishing work the plan already describes is not outgrowth, nor is growth a ledger answer already accepted, unless the change grows past what that answer covered.

If the change is outgrown, raise a single outgrowth decision before dispatch, alongside the other `ask` items. Give the size at the first review and now, list the machinery the plan never asked for, and quote the plan sentence closest to it. Offer three sized options and recommend one: scale back to a reduced but usable increment, redesign more simply without losing any guarantee, or keep the current design. Until the person answers, hold any selected fix that would add to that machinery, such as another data structure, validation or branch serving it; fixes that only bring back base-branch behavior, change wording or correct a comment go ahead this round. Log the answer in the ledger: keeping the current design is an `accepted_exception` naming the size and machinery accepted, and either alternative is a `human_direction`.
