# skills

A portable collection of engineering skills that follow the [Agent Skills specification](https://agentskills.io/specification).

## Workflows

Preferred workflow:

```mermaid
flowchart LR
  W["worktree<br/>task checkout"] --> B["brainstorming-with-docs<br/>decisions, glossary, ADRs"]
  B --> P["to-plan<br/>reviewable plan"]
  P --> I["implement-fix<br/>build, review, repair"]
  I -.-> S["simplify-code<br/>optional final cleanup"]
```

`brainstorming-with-docs` settles the design and records domain decisions, `to-plan` writes a plan with observable goals and checks, and `implement-fix` runs `implement` to build it with TDD and clean up the implementation diff once with `simplify-code`, then `intent-review-fix` to review the branch independently, repair findings and re-review. `worktree` selects the task checkout automatically and the same checkout is reused throughout. The preferred workflow ends there; after it, run `simplify-code` on its own for an optional final cleanup, or continue with `bug-review`, `field-test[-fix]`, `diagnosing-bugs` or `explain-me` when needed.

| Stage | Skill | Purpose |
|---|---|---|
| Setup | [`worktree`](docs/skills.md#worktree) | Isolated per-task Git checkout |
| Design | [`codebase-design`](docs/skills.md#codebase-design) | Shared deep-module design vocabulary |
| Plan | [`brainstorming`](docs/skills.md#brainstorming) | Stress-test a design by interview |
| Plan | [`brainstorming-with-docs`](docs/skills.md#brainstorming-with-docs) | Interview plus glossary and ADRs |
| Plan | [`domain-modeling`](docs/skills.md#domain-modeling) | Sharpen glossary and ADRs |
| Plan | [`to-plan`](docs/skills.md#to-plan) | Reviewable plan with testable checks |
| Build | [`implement`](docs/skills.md#implement) | Build defined work with TDD |
| Build | [`tdd`](docs/skills.md#tdd) | Test-first red-green loop |
| Build + repair | [`implement-fix`](docs/skills.md#implement-fix) | Implement, review and repair |
| Field test | [`field-test`](docs/skills.md#field-test) | Field-test artifact as a user |
| Field test + repair | [`field-test-fix`](docs/skills.md#field-test-fix) | Field-test, then repair defects |
| Diagnose | [`diagnosing-bugs`](docs/skills.md#diagnosing-bugs) | Find root cause from symptom |
| Review | [`intent-review`](docs/skills.md#intent-review) | Critique plans and changes |
| Review | [`bug-review`](docs/skills.md#bug-review) | Quick report-only bug check |
| Review | [`explain-me`](docs/skills.md#explain-me) | Visual walkthrough for humans |
| Architecture | [`improve-codebase-architecture`](docs/skills.md#improve-codebase-architecture) | Survey architecture, propose deepening |
| Repair | [`intent-review-fix`](docs/skills.md#intent-review-fix) | Repair review findings on branch |
| Cleanup | [`simplify-code`](docs/skills.md#simplify-code) | Behavior-preserving cleanup |
| Any | [`token-saver`](docs/skills.md#token-saver) | Toggle telegraphic chat replies |

All skills are optional and designed to work together, so use or combine the ones that fit your current task. OpenSpec skills can replace the planning and build stages, except that the `to-plan` format is not compatible with `openspec-apply-change`. See the [skill reference](docs/skills.md) for arguments and options and [workflows](docs/workflows.md) for the full stage map, automatic skill calls and OpenSpec alternatives.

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
