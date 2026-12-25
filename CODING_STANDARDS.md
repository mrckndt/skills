# Coding standards

These standards apply to the skills, references and helper scripts in this repository.

## Writing skills

Be specific about outcomes, evidence, permissions and human decisions. Leave implementation choices open unless a method or a known failure warrants a rule.

- State the trigger, required behavior and observable stopping condition together. Distinguish optional work from conditional obligations: when the test seam is unresolved, TDD **must** consult the design vocabulary.
- Keep one source for shared rules. Put runtime references inside a shipped skill, resolve them from the installed location and support hosts without a skill loader. Keep human presentation out of machine-only paths.
- Keep opinions that define the method. A shared vocabulary prevents ambiguous decisions. A list of code smells suggests where to look, not permission to refactor. Before weakening a rule, identify the failure it prevents and add a counterexample.
- Optimize the whole path: loaded references, repeated passes, tool calls, output and human time. Line count is a review prompt, not a quota. Keep a fresh context where independence matters.

## Updating upstream skills

- Compare against the commit and path recorded in `SOURCE.md`. Preserve upstream terminology, wording and behavior unless a local requirement justifies a change. Avoid unrelated rewrites so future updates are easy to compare.
- Keep upstream licenses and notices intact. In `SOURCE.md`, distinguish direct ports, adaptations and original skills that borrow material. Record intentional differences, why they matter and which files remain unchanged.

## Portable helpers

- Support Git 2.30+ and Python 3.9+ using only the Python standard library. Find `git` and `python3` on the agent's `PATH`. Never hardcode personal paths or package manager prefixes.
- Support read-only installations and paths with spaces. Check portability on [macOS with Apple and Homebrew tools, Debian, Ubuntu and NixOS](INSTALL.md#helper-requirements) when changing platform-dependent behavior.

## Validation

Use executable checks for mechanical invariants. The model interprets policy, tests behavior and explains uncertainty. Never infer approval from a validator passing.

Run `python3 -I -S -B -X utf8 -m unittest discover -s tests` from the repository root. Check that references resolve in a copied installation. For changes to skill behavior, use the [workflow evaluations](tests/README.md) as well. Passing the automated suite does not establish model adherence.

## After a useful or disappointing run

Pick one task. Did the agent reach the right instructions, follow the necessary steps, and verify **all** requirements? Which check would have caught a miss? What work changed nothing? Capture a compact, non-sensitive example, compare one change at a time and retain the change only if it improves outcomes or enforces an explicit policy.

Inspiration: Matt Pocock's [writing-for-agents](https://github.com/mattpocock/skills/tree/main/skills/productivity/writing-for-agents) and [retro](https://github.com/mattpocock/skills/tree/main/skills/engineering/retro), and [When Skill Libraries Help Coding Agents](https://arxiv.org/abs/2612.26833). These are guidance, not measured results for this collection.
