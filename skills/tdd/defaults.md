# Test and comment defaults

Defaults for builders and fixers, adapted from Infinitary's delivery rules. The project's own rules win; when evidence for a rule is missing, name the gap instead of claiming it.

## Tests

- **See it fail.** Run each test the change adds or edits once against code it should reject (without the change, or with the guarded behavior broken), see it fail, restore the code and report the break and the failure. When no break is possible, say why.
- **Repeat timing-dependent tests.** A test whose result depends on timing (waits, clocks, animation, races) runs ten times in a row with no retries, or as the project's declared test matrix says. Other tests need one pass at the final version.
- **No retries.** An intermittent failure is fixed at its owner, never with a retry or a sleep. A failure is a bug report first.
- **Own tests are never flakes.** A test whose own code the change adds or edits is never a suspected flake.
- **Tests that cannot fail** prove nothing: the expected value is computed by the code under test, the test asserts what a stand-in was set to return, or it asserts nothing.
- Diagnostic reproduction loops in `diagnosing-bugs` (hundreds or thousands of runs to catch a rare failure) are debugging, not this verification pass.

## Comments and documents

- A comment records a decision the code cannot show. Remove or correct a comment that restates the code, excuses a shortcut (fix the shortcut instead), tells how the code came to be or is untrue, including an existing comment the change made untrue. When unsure whether a comment records a decision, it does.
- Update every document, instruction or help text the change makes stale, in the same change.
