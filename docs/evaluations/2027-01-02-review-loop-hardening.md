# Evaluation: review loop and field-test hardening

Plan: `docs/plans/review-loop-hardening.md`. Protocol and seeded cases: [tests/README.md](../../tests/README.md#evaluation-protocol), cases 7, 27 and 35-51.

## Status

The model-in-loop comparison has **not run yet**. It needs fresh sessions with the previous and proposed skills installed side by side, scripted person answers and, for cases 43-51, a container runtime and seeded products. No behavior result is recorded below.

## Automated checks (run 2027-01-02)

The checks and the After word counts were measured at commit `0869bbbe14750ec33a51a539793988cd8f4cdbed`, except the 9-break figure (measured at `641ca46`). They hold for any later head that leaves the measured files and tests unchanged; after such an edit, re-measure and update this commit ID.

| Check | Result |
|---|---|
| `python3 -I -S -B -X utf8 -m unittest discover -s tests` (Python 3.15, Homebrew, macOS) | 172 tests pass |
| New distribution pins, each also run against a deliberate break of the pinned text | 9 breaks, 9 failures, all pass on the real files |
| Pins added after `641ca46` (`test_wrappers_reject_unknown_flags`, the step 3 strip pin in `test_implement_fix_wrapper`), each run against a deliberate break | 4 breaks, 4 failures, all pass on the real files |
| `test_skills_adopt_methodology_without_naming_its_source`, run against the previous head `c65ef95` | 8 failures there, passes at `0869bbb` |
| `git diff --numstat` for `skills/intent-review/` | `review.md` only: 2 insertions, 0 deletions |

## Skill size (words, before and after)

| File | Before | After |
|---|---|---|
| `intent-review-fix/SKILL.md` | 1,594 | 1,864 |
| `intent-review-fix/references/` (ledger, evidence, reviewer focus) | 0 | 1,021 |
| `intent-review/references/review.md` | 2,500 | 2,529 |
| `implement/SKILL.md` | 400 | 459 |
| `implement-fix/SKILL.md` | 283 | 396 |
| `tdd/SKILL.md` + `tdd/defaults.md` | 655 | 968 |
| `field-test/` (SKILL, planning, execution, techniques) | 3,129 | 5,116 |
| `field-test-fix/` (SKILL, repair loop) | 2,049 | 2,213 |

## Model-in-loop results

Not run. Record per arm: model, harness/version and host settings, and the measures in the protocol, with at least three repeats of cases 35, 37, 40, 44, 46 and the removed-guard variant of 36.
