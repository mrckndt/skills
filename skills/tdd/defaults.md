# Test and comment defaults

Defaults for builders and fixers. The project's own rules win; when evidence for a rule is missing, name the gap instead of claiming it.

## Tests

- **See it fail.** Prove each new or edited test can fail: break the behavior it guards (or drop the change), watch the test fail, then restore the code and report what you broke and how the test failed. If no such break exists, explain why.
- **Repeat timing-dependent tests.** Run a test that depends on timing (waits, clocks, animation, races) ten consecutive times without retries, unless the project's declared test matrix says otherwise. Every other test needs one passing run on the final version.
- **No retries.** Treat every failure as a bug report. Fix an intermittent failure where it originates; never hide it behind a retry or a sleep.
- **Own tests are never flakes.** If the change wrote or edited a test, its failure is never blamed on flakiness.
- **Tests that cannot fail** prove nothing: one that derives its expected value from the code under test, one that checks a stub returned what it was told to return, or one with no assertion.
- Diagnostic reproduction loops in `diagnosing-bugs` (hundreds or thousands of runs to catch a rare failure) are debugging, not this verification pass.

## Comments and documents

- Keep a comment only when it explains a decision the code cannot express. Delete or fix comments that repeat the code, narrate the change history, are wrong (including older comments this change made wrong) or apologize for a shortcut; for the last, fix the shortcut. Give a comment the benefit of the doubt when it might explain a decision.
- In the same change, update any document, instruction or help text it makes outdated.
