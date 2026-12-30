# Install mrckndt/skills

Follow these instructions yourself or give them to an agent. The agent must present the installation menu below and wait for the user's explicit selection before writing anything. Shared `.agents/skills` works across coding agents such as OpenCode, Antigravity, Cursor/Grok Build, oh-my-pi and others. OpenCode, Claude Code and Cursor/Grok Build also have their own skill directories, and Claude Code can be installed as a plugin.

Before installing or updating, inspect the destination directly, including files Git ignores. The copy commands overwrite matching files. Stop if you find unrelated skills, local edits or files whose origin is unclear. Do not overwrite them. For project-scope copies, confirm with the user whether to commit the destination or add it to the local Git exclude so clean-checkout checks are not blocked.

## Choose an installation

Never install automatically or choose an option for the user. Print this menu, then stop and wait for the user's reply. Do not run any install command or write any file until the user selects an option.

```text
Choose an installation. Reply with the agent number and option letter, for example `2a`.

**1. Shared `.agents/skills`**
Works with OpenCode, Antigravity, Cursor/Grok Build, oh-my-pi and other compatible agents.

a) Project `.agents/skills/` (Recommended)
b) Global `~/.agents/skills/` (global clone or flat copy)

---

**2. OpenCode**

Use 1 for the shared `.agents/skills` layout.

a) Project `.opencode/skills/` (Recommended)
b) Global `~/.config/opencode/skills/`
c) Clone and point `opencode.json` or `opencode.jsonc` at it

---

**3. Claude Code**

a) Plugin, project scope (Recommended)
b) Plugin, user scope
c) Plugin, local scope
d) Project `.claude/skills/`
e) Global `~/.claude/skills/`

Note: the plugin options also add this GitHub repository as a local marketplace in Claude Code, registered once per user.

---

**4. Cursor/Grok Build**

Use 1 for the shared `.agents/skills` layout.

a) Project `.cursor/skills/` (Agents Window) or `.grok/skills/` (Terminal UI) (Recommended)
b) Global `~/.cursor/skills/` (Agents Window) or `~/.grok/skills/` (Terminal UI)
```

After the user selects an option, follow the matching section below for that agent and destination. Never write to the user's home directory or another location outside the project unless the user selects a global option and confirms the path. If the user reports that skills installed to `.agents/skills` cannot be found, use a flat install with the matching Project copy or Global copy command below instead of the nested layout.

If the user asks to update, update the existing installation in place instead of creating a new one. Ask which installation to update if it is unclear. For a clone, run its update command. For a flat copy, repeat the checks and copy command for the same destination.

## Upgrading to 0.9.0

`intent-review-fix` and `field-test-fix` no longer call `simplify-code` automatically and no longer accept `--no-simplify`. `implement` remains the only automatic caller, and `implement-fix` forwards `--no-simplify` only to it; run `simplify-code` standalone for an optional final cleanup. The README now leads with the preferred workflow and links to the new skill reference and workflow docs. Refresh copied installs so the updated skill files are present.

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

`explain-me` replaces `intent-review explain` and also covers docs, plans and general concepts. The old command only points to the new skill. For copy installs, `intent-review/references/explain.md` and `intent-review/references/explain.html` are stale; ask before removing them.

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

## `.agents/skills`

This shared installation works with OpenCode, Antigravity, Cursor/Grok Build, oh-my-pi and other compatible coding agents. The project copy (option 1a) is recommended; the global variants are available when the user selects 1b and the skills should be available in all projects.

The nested clone layout relies on recursive discovery. For global scope, use the clone by default; use the flat global copy only when an agent needs a flat layout or the clone was not detected. If an agent does not scan nested `SKILL.md` files, use a flat layout instead with the Project copy or Global copy command below, or re-run the prompt installation and request a flat install.

### Project copy

Run the following from the project root. In a Git checkout, first make sure the installation won't leave untracked files that block `intent-review-fix`:

1. Inspect the destination directly, for example with `ls -la .agents/skills` or `find .agents/skills -maxdepth 2 -name SKILL.md`. Stop if you find unrelated skills, local edits or files whose origin is unclear. Do not rely on `git status` for this check because the directory may already be Git-excluded.
2. Run `git ls-files -- .agents/skills` and `git status --short --untracked-files=all -- .agents/skills`. Stop if any files are tracked or unrelated to this installation.
3. Run `git check-ignore -q .agents/skills/` to check whether Git ignores the entire destination directory.
4. If the directory isn't ignored, ask permission to append only `/.agents/skills/` to the file returned by `git rev-parse --git-path info/exclude`. This file is shared by linked worktrees. Never exclude all of `.agents/`. Rerun the ignore check. If you can't confirm the exclusion, stop and ask for another installation method.

Copy the skills:

```bash
mkdir -p .agents/skills && curl -fsSL https://github.com/mrckndt/skills/archive/refs/heads/main.tar.gz | tar -xz --strip-components=2 -C .agents/skills skills-main/skills
```

In a Git checkout, confirm `git status --short --untracked-files=all -- .agents/skills` produces no output. Never bypass `intent-review-fix`'s clean-checkout requirement.

### Global clone

Only with the user's explicit permission to write to the home directory:

```bash
mkdir -p ~/.agents/skills
git clone --depth 1 https://github.com/mrckndt/skills.git ~/.agents/skills/mrckndt-skills
```

The clone keeps `skills/` inside the repository. Update with:

```bash
git -C ~/.agents/skills/mrckndt-skills pull --ff-only
```

### Global copy

Only with the user's explicit permission to write to the home directory:

```bash
mkdir -p ~/.agents/skills && curl -fsSL https://github.com/mrckndt/skills/archive/refs/heads/main.tar.gz | tar -xz --strip-components=2 -C ~/.agents/skills skills-main/skills
```

## OpenCode

### Skill directories

Copy the skill folders into `.opencode/skills/` for a project or `~/.config/opencode/skills/` globally:

```bash
mkdir -p .opencode/skills && curl -fsSL https://github.com/mrckndt/skills/archive/refs/heads/main.tar.gz | tar -xz --strip-components=2 -C .opencode/skills skills-main/skills
```

For global scope, only with the user's explicit permission to write to the home directory, use `~/.config/opencode/skills` in place of `.opencode/skills`.

### Clone and configure

Scope determines which configuration file points to the clone, not where the clone lives. The clone can live anywhere: use an existing checkout such as `~/Code/skills`, or for project scope clone inside the project. Do not write outside the project unless the user permits it.

Add the clone's `skills/` directory to the `skills` array in the project's `opencode.json` or `opencode.jsonc` by default, or in `~/.config/opencode/opencode.json` or `~/.config/opencode/opencode.jsonc` for global scope. Preserve existing keys and array entries. For example, if the clone is at `~/Code/skills`:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["~/Code/skills/skills"]
}
```

If you need a dedicated clone and the user permits writing to the home directory, clone once outside OpenCode's automatically scanned `plugins/` and `skills/` folders:

```bash
git clone --depth 1 https://github.com/mrckndt/skills.git ~/.config/opencode/skills-user/mrckndt-skills
```

Then point the config at `~/.config/opencode/skills-user/mrckndt-skills/skills`. Update that clone with `git -C ~/.config/opencode/skills-user/mrckndt-skills pull --ff-only`.

## Claude Code

### Skill directory

Copy the skill folders into `.claude/skills/` in a project or `~/.claude/skills/` for all projects:

```bash
mkdir -p .claude/skills && curl -fsSL https://github.com/mrckndt/skills/archive/refs/heads/main.tar.gz | tar -xz --strip-components=2 -C .claude/skills skills-main/skills
```

For global scope, only with the user's explicit permission to write to the home directory, use `~/.claude/skills` in place of `.claude/skills`. Claude Code loads each skill from its own folder containing `SKILL.md`.

### Plugin

Installing the plugin also adds this GitHub repository as a local marketplace in Claude Code, registered once per user. Its skills appear as `skills:<name>`.

For option 3a, 3b or 3c, run from the project root with the scope matching the selection:

```bash
claude plugin marketplace add mrckndt/skills
claude plugin install skills@mrckndt-skills --scope project
```

Use `--scope user` for 3b or `--scope local` for 3c. With project or local scope the plugin is installed once per clone.

In a Claude Code session, the equivalent slash commands are `/plugin marketplace add mrckndt/skills` and `/plugin install skills@mrckndt-skills`; `/plugin install` prompts for the scope (user, project or local).

## Cursor/Grok Build

Copy the skill folders into one of Cursor/Grok Build's own skill directories:

- **Agents Window:** `.cursor/skills/` in a project or `~/.cursor/skills/` for all projects.
- **Terminal UI:** `.grok/skills/` in a project or `~/.grok/skills/` for all projects.

For example, for the Agents Window project directory:

```bash
mkdir -p .cursor/skills && curl -fsSL https://github.com/mrckndt/skills/archive/refs/heads/main.tar.gz | tar -xz --strip-components=2 -C .cursor/skills skills-main/skills
```

For global scope, only with the user's explicit permission to write to the home directory, use `~/.cursor/skills` for global Agents Window skills, or the matching `~/.grok/skills` path for the Terminal UI. Skills in `~/.cursor/skills/` can be synced to Cloud Agents; `~/.agents/skills/` and other local skills are not synced.

## Updating an installation

For a cloned `.agents/skills/mrckndt-skills` installation, run `git -C ~/.agents/skills/mrckndt-skills pull --ff-only` (or `git -C <clone> pull --ff-only` for another clone).

For copied installations, repeat the checks and copy command for the chosen destination to replace matching files with the current version. Skills removed upstream remain on disk. List any stale copies and ask before deleting them.

For the Claude Code plugin, update through Claude Code's plugin marketplace at the same scope; the clone and copy commands above do not update plugin installs.

## Check

Check the installed folders and the host's skill list without running any skills. All skills except manual-only `token-saver` are model-invoked; a manual-only skill may be absent from the model's list, so check the host's manual invocation menu or the installed `SKILL.md` before reporting it missing.
