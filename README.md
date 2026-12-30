# skills

A portable collection of engineering skills that follow the [Agent Skills specification](https://agentskills.io/specification).

## Workflows

Use any skill on its own or combine them with plain prompts, plan mode or [OpenSpec](https://github.com/Fission-AI/OpenSpec).

| Stage | Skill | Purpose |
|---|---|---|
| Setup | `worktree` | Creates or resumes `.worktrees/<slug>` under the main checkout root, adds the worktree folder to the local Git exclude and returns its path; session cwd stays unchanged and skills address it via the shared `run_in_checkout.py` runner plus absolute paths. The first writer skill selects it automatically. |
| Plan | `brainstorming`, `brainstorming-with-docs` | `brainstorming`: relentless interview to stress-test a plan or design; `brainstorming-with-docs`: adds glossary and ADR updates and selects a task checkout only at the first doc write. Alternatives: plan mode, chat, `openspec-explore`. |
| Plan | `to-plan` | Writes `docs/plans/<slug>.md` with observable goals and linked checks, plus optional `--html`. Accepts existing specs; OpenSpec stays native. Use `intent-review plan` for consequential choices. |
| Build | `implement` | Implements requests, plans, specs, tickets or OpenSpec changes. Calls `tdd` before changing behaviour and runs one `simplify-code` pass unless `--no-simplify`. |
| Build + repair | `implement-fix` | Runs `implement`, then `intent-review-fix` on the same checkout after a clean committed feature branch, forwarding the request, named plan/spec and scope instructions. `--yolo` and `--max-rounds` go to `intent-review-fix`; `--no-simplify` skips both cleanups. |
| Field test | `field-test` | Verifies named user goals against a frozen artifact under realistic conditions, including options, lifecycle, limits, mistakes and hostile use. Reports evidence without editing source or protected docs. `--artifact` tests a supplied artifact; `--verify-findings` adds fresh-context confirmation. |
| Field test + repair | `field-test-fix` | Runs `field-test` in a task checkout, repairs Confirmed Defects through `diagnosing-bugs`, simplifies once unless `--no-simplify`, and re-verifies failed and affected cases in fresh context. `--checkout` selects the tested checkout; `--max-rounds` sets the repair budget; `--verify-findings` goes to `field-test`. |
| Diagnose | `diagnosing-bugs` | Starts from the reported symptom: standalone runs select a task checkout and use the short path (`--full` for the full investigation). Embedded calls use the caller checkout and rules. |
| Review | `intent-review`, `bug-review`, `explain-me` | `intent-review`: drift, footprint and review focus, written for human review; `bug-review`: fast report-only bug checks; `explain-me`: visual HTML walkthroughs for code, changes, docs, plans or concepts. In a fresh session, name the task branch or plan to target its checkout. |
| Architecture | `improve-codebase-architecture` | Surveys the codebase or a named area read-only, writes a candidate report to `docs/reviews/`, then runs `brainstorming` and `domain-modeling` on the chosen candidate. Never edits code. |
| Repair | `intent-review-fix` | Validates a v3 handoff from `intent-review` (or runs one), resumes or creates a checkout on an existing feature branch, repairs selected defects through `diagnosing-bugs`, holds Source of Truth changes for human direction and independently reviews the final revision. One round by default, max two. |
| Cleanup | `simplify-code` | Called once by `implement`, `intent-review-fix` and `field-test-fix` before final verification unless `--no-simplify`; none of them calls another entry point. When called by them, cleans only the implementation diff or first repair diff (no repairs, no cleanup), never the whole branch. Standalone edits require a local target branch and reuse or create a task checkout; `--report` gives standalone advice. |
| Any | `token-saver` | Manual-only toggle for session-scoped telegraphic compression on direct chat replies: `status`, `on` or `off`. |

**Tip:** All skills are optional and designed to work together, so use or combine the ones that fit your current task. The OpenSpec skills are interchangeable with the default planning and implementation skills, except that the `to-plan` format is not compatible with `openspec-apply-change`.

Preferred workflow: **brainstorming-with-docs** → [to-plan] → **implement-fix**

Workflow stages: [worktree] → [**brainstorming-with-docs** | brainstorming | domain-modeling | codebase-design | improve-codebase-architecture | openspec-explore] → [**to-plan** | openspec-propose] → [**implement-fix** | **implement** (with tdd) | openspec-apply-change] → [**intent-review-fix**] [intent-review] [bug-review] [explain-me] [field-test | field-test-fix] → [diagnosing-bugs] [simplify-code] → [openspec-archive-change] *(plus manual `token-saver`)*

**Note:** Call skills as `/skills:<name>` with the Claude Code plugin (`/<name>` for directory installs), `/<name>` in Cursor/Grok Build and `@<name>` in OpenCode.

## Install

The helpers use Git 2.30+ and Python 3.9+ (standard library only). See [helper requirements](INSTALL.md#helper-requirements) for macOS, Homebrew, Debian, Ubuntu and NixOS. No third-party Python packages or Docker are required.

To install or update, tell the agent:

```text
Fetch and follow instructions from https://raw.githubusercontent.com/mrckndt/skills/refs/heads/main/INSTALL.md
```

If you installed to `.agents/skills` and the skills can't be found, re-run this prompt and request a flat install.

### `.agents/skills` ([agentskills.io](https://agentskills.io))

Many major agents read `.agents/skills/` (project) and `~/.agents/skills/` (global), including OpenCode, Antigravity, Cursor/Grok Build, oh-my-pi, OpenAI Codex, GitHub Copilot and Gemini CLI.

Clone this repository into a subfolder of the global skills directory:

```sh
git clone https://github.com/mrckndt/skills.git ~/.agents/skills/mrckndt-skills
```

```text
~/.agents/skills/
  mrckndt-skills/                         # single git clone
    skills/
      brainstorming/SKILL.md
      tdd/SKILL.md
      ...
```

Update the clone with:

```sh
git -C ~/.agents/skills/mrckndt-skills pull --ff-only
```

Use the same layout under a repository's `.agents/skills/` for project scope. The nested clone relies on recursive discovery; if an agent does not scan nested `SKILL.md` files, use a flat layout (`~/.agents/skills/<name>/SKILL.md` or `.agents/skills/<name>/SKILL.md`) and see [installation options](INSTALL.md#choose-an-installation) for the copy commands, or re-run the prompt installation and request a flat install.

**Avoid name collisions.** Skills in `.agents/skills` have no namespace. Don't copy this collection and the full [mattpocock/skills](https://github.com/mattpocock/skills) suite into the same folder. Skills with matching names can overwrite one another.

### OpenCode

OpenCode also reads `.opencode/skills/` in a project and `~/.config/opencode/skills/` globally. Copy each `skills/<name>/` folder there if you prefer host-specific directories; the `.agents/skills/` installation above also works.

OpenCode can also load a clone directly through the `skills` array in project `opencode.json` or `opencode.jsonc`, or global `~/.config/opencode/opencode.json` or `~/.config/opencode/opencode.jsonc`. Point it at the clone's `skills/` directory, for example:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["~/Code/skills/skills"]
}
```

See [installation options](INSTALL.md#choose-an-installation).

### Claude Code

Install the plugin in a Claude Code session. Its skills appear as `skills:<name>`:

```text
/plugin marketplace add mrckndt/skills
/plugin install skills@mrckndt-skills
```

In a Claude Code session, `/plugin install` asks for the scope (user, project or local). The CLI equivalents set it explicitly: `claude plugin marketplace add mrckndt/skills` and `claude plugin install skills@mrckndt-skills --scope project` (use `user`, `project` or `local`). The marketplace is registered once per user; with project or local scope the plugin is installed once per clone.

Claude Code also reads skill directories directly: `.claude/skills/` in a project and `~/.claude/skills/` globally. Copy each `skills/<name>/` folder there if you prefer directory installation; see [installation options](INSTALL.md#choose-an-installation) for copy commands.

### Cursor/Grok Build

Cursor/Grok Build also reads its own skill directories: `.cursor/skills/` in a project and `~/.cursor/skills/` globally (Agents Window), and `.grok/skills/` in a project and `~/.grok/skills/` globally (Terminal UI). Copy each `skills/<name>/` folder there if you prefer host-specific directories; the `.agents/skills/` installation above also works.

A marketplace/plugin install also exists in the Agents Window, but it is not documented here because it could not be verified.

## Credits

[mattpocock/skills](https://github.com/mattpocock/skills).
