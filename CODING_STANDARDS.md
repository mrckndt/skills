# Coding standards

Use these standards when reviewing skills, references and runtime helpers. Reserve review for judgment calls. If a check can decide a rule reliably, add it to the [test suite](tests/README.md) instead of asking reviewers to repeat it.

## Writing skills

Be specific about outcomes, evidence, permissions and human decisions. Leave implementation choices open unless a method or a known failure warrants a rule.

- State the trigger, required behavior and observable stopping condition together. Distinguish optional work from conditional obligations: when the test seam is unresolved, TDD **must** consult the design vocabulary.
- Say what to do. Reserve prohibitions for hard guardrails and pair them with the action to take instead.
- Keep steps common to every path inline. Link branch-specific material where the choice occurs. If agents miss a required reference, sharpen its trigger before duplicating the content.
- Keep one source for shared rules. Put runtime references inside a shipped skill and resolve them from the installed location. Load another skill by calling the Skill tool with "<name>". Keep human presentation out of machine-only paths.
- Keep opinions that define the method. Repeat the same domain term rather than restating its definition or substituting synonyms. A list of code smells suggests where to look, not permission to refactor.
- Follow [ADR 0003](docs/adr/0003-skill-authoring-middle-ground.md): preserve guardrails that weaker models need. Before weakening a rule, identify the failure it prevents and test a counterexample across models. Generalize the failure rather than copying a single project's symptoms into the skill.
- Optimize the whole path: loaded references, repeated passes, tool calls, output and human time. Line count is a review prompt, not a quota. Keep a fresh context where independence matters.

## Updating upstream skills

- Compare against the commit and path recorded in `SOURCE.md`. Preserve upstream terminology, wording and behavior unless a local requirement justifies a change. Avoid unrelated rewrites so future updates are easy to compare.
- Keep upstream licenses and notices intact. In `SOURCE.md`, distinguish direct ports, adaptations and original skills that borrow material. Record intentional differences, why they matter and which files remain unchanged.

## Portable runtime helpers

- The installed `worktree` and `intent-review-fix` helpers target Git 2.30+ and Python 3.9+ with the standard library only. Find `git` and `python3` on the agent's `PATH`, independent of personal paths and package manager prefixes.
- Support read-only installations and paths with spaces. Check portability on [macOS with Apple and Homebrew tools, Debian, Ubuntu and NixOS](INSTALL.md#helper-requirements) when changing platform-dependent behavior.

## Validation

For changes to skill behavior, use the relevant [workflow evaluations](tests/README.md#small-comparison-set) alongside automated checks. A passing validator establishes neither model adherence nor human approval.

## After a useful or disappointing run

Pick one task. Did the agent reach the right instructions, follow the necessary steps, and verify **all** requirements? Which check would have caught a miss? What work changed nothing? Capture a compact, non-sensitive example, compare one change at a time and retain the change only if it improves outcomes or enforces an explicit policy.

Inspiration: Matt Pocock's [writing-for-agents](https://github.com/mattpocock/skills/tree/main/skills/productivity/writing-for-agents), [retro](https://github.com/mattpocock/skills/tree/main/skills/engineering/retro) and [code-review](https://github.com/mattpocock/skills/tree/main/skills/engineering/code-review), and [When Skill Libraries Help Coding Agents](https://arxiv.org/abs/2612.26833). These are guidance, not measured results for this collection.
