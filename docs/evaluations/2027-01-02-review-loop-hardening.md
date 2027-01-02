# Evaluation: review loop and field-test hardening

Plan: `docs/plans/review-loop-hardening.md`. Protocol and seeded cases: [tests/README.md](../../tests/README.md#evaluation-protocol), cases 7, 27 and 35-51.

## Status

The model-in-loop comparison has **not run yet**. It needs fresh sessions with the previous and proposed skills installed side by side, scripted person answers and, for cases 43-51, a container runtime and seeded products. No behavior result is recorded below.

## Automated checks (run 2027-01-02)

| Check | Result |
|---|---|
| `python3 -I -S -B -X utf8 -m unittest discover -s tests` (Python 3.15, Homebrew, macOS) | 170 tests pass |
| New distribution pins, each also run against a deliberate break of the pinned text | 9 breaks, 9 failures, all pass on the real files |
| `git diff --numstat` for `skills/intent-review/` | `review.md` only: 2 insertions, 0 deletions |

## Skill size (words, before and after)

| File | Before | After |
|---|---|---|
| `intent-review-fix/SKILL.md` | 1,594 | 1,839 |
| `intent-review-fix/references/` (ledger, evidence, reviewer focus) | 0 | 1,066 |
| `intent-review/references/review.md` | 2,500 | 2,529 |
| `implement/SKILL.md` | 400 | 459 |
| `implement-fix/SKILL.md` | 283 | 349 |
| `tdd/SKILL.md` + `tdd/defaults.md` | 655 | 966 |
| `field-test/` (SKILL, planning, execution, techniques) | 3,129 | 5,122 |
| `field-test-fix/` (SKILL, repair loop) | 2,049 | 2,213 |

## Model-in-loop results

Not run. Record per arm: model, harness/version and host settings, and the measures in the protocol, with at least three repeats of cases 35, 37, 40, 44, 46 and the removed-guard variant of 36.
