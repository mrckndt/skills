# Evaluation: review loop and field-test hardening

Plan: `docs/plans/review-loop-hardening.md`. Protocol and seeded cases: [tests/README.md](../../tests/README.md#evaluation-protocol), cases 7, 27 and 35-51.

## Status

The model-in-loop comparison is **deferred to a follow-up run by the explicit G6/C15 plan change**. It needs fresh sessions with the previous and proposed skills installed side by side, scripted person answers and, for cases 43-51, a container runtime and seeded products. No behavior result is claimed below.

## Automated checks (run 2027-01-02)

The earlier distribution-pin rows were measured at commit `6808daf6b3d6839fe936d2c585d8da3aa31a62c4` (the 9-break figure at `641ca46`). The unit test count and After word counts were re-measured on the working tree on 2027-01-02 after the follow-up fixes. Re-measure and update this note after a later edit.

| Check | Result |
|---|---|
| `python3 -I -S -B -X utf8 -m unittest discover -s tests` (Python 3.15, Homebrew, macOS) | 172 tests pass |
| New distribution pins, each also run against a deliberate break of the pinned text | 9 breaks, 9 failures, all pass on the real files |
| Pins added after `641ca46` (`test_wrappers_reject_unknown_flags`, the step 3 strip pin in `test_implement_fix_wrapper`), each run against a deliberate break | 4 breaks, 4 failures, all pass on the real files |
| `git diff --numstat` for `skills/intent-review/` | `review.md` only: 2 insertions, 0 deletions |

## Skill size (words, before and after)

| File | Before | After |
|---|---|---|
| `intent-review-fix/SKILL.md` | 1,594 | 1,875 |
| `intent-review-fix/references/` (ledger, evidence, reviewer focus) | 0 | 1,041 |
| `intent-review/references/review.md` | 2,500 | 2,529 |
| `implement/SKILL.md` | 400 | 464 |
| `implement-fix/SKILL.md` | 283 | 417 |
| `tdd/SKILL.md` + `tdd/defaults.md` | 655 | 968 |
| `field-test/` (SKILL, planning, execution, techniques) | 3,129 | 5,130 |
| `field-test-fix/` (SKILL, repair loop) | 2,049 | 2,216 |

## Model-in-loop results

Deferred to a follow-up run by the explicit G6/C15 plan change. The seeded protocol remains in `tests/README.md`; record per arm there: model, harness/version and host settings, and the measures in the protocol, with at least three repeats of cases 35, 37, 40, 44, 46 and the removed-guard variant of 36.
