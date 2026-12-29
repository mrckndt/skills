# Install mrckndt/skills

Follow these instructions yourself or give them to an agent in OpenCode or Cursor/Grok Build. Route A copies the skill folders without requiring a host configuration file. Route B lets OpenCode load them from a clone.

## Choose an installation

**For agents:** If the user hasn't specified both choices, recommend project scope and route A for any undecided options. Wait for confirmation before running commands. Get explicit permission before writing to the user's home directory.

1. **Scope:** Should the skills be available in this project only (project) or across all projects (global)?
2. **Method:** In Cursor/Grok Build, use route A. In OpenCode, choose route A (copy) or route B (clone and configure). Route B stores the clone in the home directory even for project scope.

## Upgrading to 0.8.0

Skills now share one Checkout scope for commands, paths, local Git excludes and branch or plan lookup, and repository commands run through `worktree`'s `run_in_checkout.py` while session cwd stays unchanged. Skill names and flags are unchanged; `implement` keeps its OpenSpec apply steps in `references/openspec-inputs.md`. Refresh copied installs so the new reference files and helper scripts are present.

## Upgrading to 0.7.0

`fix-review` is renamed to `intent-review-fix`, `fix-test` to `field-test-fix`, and `implement-and-fix` to `implement-fix`. For copy installs, check for stale `fix-review`, `fix-test`, and `implement-and-fix` folders and ask before removing them. Refresh copied installs.

## Upgrading to 0.6.3

`field-test`, `fix-test`, `intent-review` and `fix-review` now accept scope or additional instructions in trailing text, and `implement` calls `tdd` before changing behaviour. Refresh copied installs.

## Upgrading to 0.6.2

`field-test-and-fix` is renamed to `fix-test`; for copy installs, check for a stale `field-test-and-fix` folder and ask before removing. Refresh copied installs.

## Upgrading to 0.6.1

`fix-review` now holds edits to Source of Truth documents (specs, glossary, plans, design files), behavior-versus-document conflicts and standalone doc mismatches for human direction: Normal asks for the exact remedy; `--yolo` records and reports holds. `field-test-and-fix` keeps the same protection with tightened wording. Refresh copied installs.

## Upgrading to 0.6

Add `field-test` for report-only verification against a frozen artifact and `fix-test` for repairing confirmed defects through `diagnosing-bugs` with one `simplify-code` pass. `fix-review` now repairs selected findings through a fresh fixer using `diagnosing-bugs` `Embedded repair`, with main-session commits and proof records. Standalone `diagnosing-bugs` ends with a one-line `simplify-code` cleanup recommendation that model-invoked callers ignore. Refresh copied installs.

## Upgrading to 0.5.1

Task-writing skills no longer accept `--in-place`; ask to stay in the current checkout instead. `diagnosing-bugs` defaults to its short path and takes `--full` for the full investigation, and both `diagnosing-bugs` and standalone `simplify-code` now select or resume a task checkout. `tdd` and `implement` follow upstream prompt wording again. Refresh copied installs.

## Upgrading to 0.5

All skills except `token-saver` are model-invoked; `token-saver` sets `disable-model-invocation` and is manual invocation only. `grilling` and `grill-with-docs` were renamed to `brainstorming` and `brainstorming-with-docs`, and the alias copies were removed. For copy installs, check for stale `grilling` and `grill-with-docs` folders and ask before removing them.

## Upgrading to 0.4

`explain-me` replaces `intent-review explain` and also covers docs, plans and general concepts. The old command only points to the new skill. For copy installs, `intent-review/references/explain.md` and `explain.html` are stale; ask before removing them.

`worktree` adds `/.worktrees/` to the shared local Git exclude automatically when it creates the default checkout directory; custom `--directory` paths still need `--allow-exclude`. `domain-modeling` selects or creates a task checkout before its first glossary or ADR write; `intent-review-fix` resumes the task checkout or creates it on an existing feature branch. Both select or resume the checkout while session cwd stays unchanged.

## Upgrading to 0.3

Install all skill folders together so references between skills work. `to-plan` replaces `to-spec`. Existing files in `docs/specs/` still work as inputs. For copy installs, check for a stale `to-spec` folder and ask before removing it.

Regenerate old review handoffs. Version 3 requires policy information, stable IDs and evidence. Never change a version number to bypass validation.

Git doesn't copy untracked project installations into new worktrees. Resolve installed paths before selecting a checkout. In a new session, check that the skills are available there or install them separately with approval. Do not copy untracked inputs automatically.

## Helper requirements

Task-writing skills select or resume `.worktrees/<slug>` through `worktree` and address it with `run_in_checkout.py` and absolute paths while session cwd stays unchanged. The `worktree` and `intent-review-fix` helpers use Git 2.30+ and Python 3.9+ from the agent's `PATH`. Check `git --version` and `python3 --version` in that environment. The helpers need only the Python standard library and can run from a read-only installation. Never install dependencies automatically.

- **macOS:** use the versions supplied by Apple's Command Line Tools if they meet the requirements, or put Homebrew's Python and Git on `PATH`. Neither helper assumes a specific Homebrew prefix.
- **Debian, Ubuntu and other Linux distributions:** use the distribution's Git and Python 3 packages (`git` and `python3` on Debian/Ubuntu).
- **NixOS:** include `python3` and `gitMinimal` (or `git`) in the agent's environment. For a temporary shell use `nix-shell -p python3 gitMinimal` or `nix shell nixpkgs#python3 nixpkgs#gitMinimal`. Start the agent in that shell.

Without Python, `worktree` stops before creating a checkout. `intent-review-fix` stops before editing if it cannot validate the handoff or run the reviewer and fixer in separate, fresh contexts. Read-only reviews can proceed with reduced isolation if they disclose that limitation.

## Route A: copy (OpenCode and Cursor/Grok Build)

Before installing or updating, inspect the destination directly, including files Git ignores. The copy commands overwrite matching files. Stop if you find unrelated skills, local edits or files whose origin is unclear. Do not overwrite them.

### Project scope

Run the following from the project root. In a Git checkout, first make sure the installation won't leave untracked files that block `intent-review-fix`:

1. Run `git ls-files -- .agents/skills` and `git status --short --untracked-files=all -- .agents/skills`. Stop if any files are tracked or unrelated to this installation.
2. Run `git check-ignore -q .agents/skills/` to check whether Git ignores the entire destination directory.
3. If the directory isn't ignored, ask permission to append only `/.agents/skills/` to the file returned by `git rev-parse --git-path info/exclude`. This file is shared by linked worktrees. Never exclude all of `.agents/`. Rerun the ignore check. If you can't confirm the exclusion, stop and ask for another installation method.

Copy the skills:

```bash
mkdir -p .agents/skills && curl -fsSL https://github.com/mrckndt/skills/archive/refs/heads/main.tar.gz | tar -xz --strip-components=2 -C .agents/skills skills-main/skills
```

In a Git checkout, confirm `git status --short --untracked-files=all -- .agents/skills` produces no output. Never bypass `intent-review-fix`'s clean-checkout requirement.

### Global scope

```bash
mkdir -p ~/.agents/skills && curl -fsSL https://github.com/mrckndt/skills/archive/refs/heads/main.tar.gz | tar -xz --strip-components=2 -C ~/.agents/skills skills-main/skills
```

### Updating a copy

Repeat the checks and copy command for the chosen scope. Skills removed upstream remain on disk. List any stale copies and ask before deleting them.

## Route B: pointer (OpenCode only)

Scope determines which configuration file points to the clone, not where the clone lives. With permission to write to the home directory, clone once outside OpenCode's automatically scanned `plugins/` and `skills/` folders:

```bash
git clone --depth 1 https://github.com/mrckndt/skills.git ~/.config/opencode/skills-user/mrckndt-skills
```

Add the path to the `skills` array in the project's `opencode.json` for project scope or `~/.config/opencode/opencode.json` for global scope. Preserve existing keys and array entries. For a new file:

```json
{ "$schema": "https://opencode.ai/config.json", "skills": ["~/.config/opencode/skills-user/mrckndt-skills/skills"] }
```

Update: `git -C ~/.config/opencode/skills-user/mrckndt-skills pull`.

## Check

Check the installed folders and the host's skill list without running any skills. All skills except manual-only `token-saver` are model-invoked; a manual-only skill may be absent from the model's list, so check the host's manual invocation menu or the installed `SKILL.md` before reporting it missing.
