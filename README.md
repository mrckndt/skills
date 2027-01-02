# skills

A portable collection of engineering skills that follow the [Agent Skills specification](https://agentskills.io/specification).

## Workflows

Preferred workflow:

```mermaid
flowchart LR
  W["worktree<br/>task checkout"] --> B["brainstorming-with-docs<br/>decisions, glossary, ADRs"]
  B --> P["to-plan<br/>reviewable plan"]
  P --> I["implement-fix<br/>build, review, repair"]
  I -.-> F["field-test[-fix]<br/>high-risk proof"]
```

`brainstorming-with-docs` settles the design and records domain decisions, `to-plan` writes a plan with observable goals and checks, and `implement-fix` runs `implement` to build it with TDD and clean up the implementation diff once with `simplify-code`, then `intent-review-fix` to review the branch independently, repair findings and re-review. `implement-fix` is the model-invoked default for defined work; use `implement` directly only when the user explicitly asks for a build without review and bounded repairs. `worktree` selects the task checkout automatically and the same checkout is reused throughout. The preferred workflow ends there, with the reviewed head as the delivered head; any later edit needs another review round. High-risk work continues with `field-test[-fix]` and a final review (see [Workflow tiers](docs/workflows.md#workflow-tiers)); `diagnosing-bugs` and `explain-me` are there when needed.

| Stage | Skill | Purpose |
|---|---|---|
| Setup | [`worktree`](docs/skills.md#worktree) | Isolated per-task Git checkout |
| Design | [`codebase-design`](docs/skills.md#codebase-design) | Shared deep-module design vocabulary |
| Plan | [`brainstorming`](docs/skills.md#brainstorming) | Stress-test a design by interview |
| Plan | [`brainstorming-with-docs`](docs/skills.md#brainstorming-with-docs) | Interview plus glossary and ADRs |
| Plan | [`domain-modeling`](docs/skills.md#domain-modeling) | Sharpen glossary and ADRs |
| Plan | [`to-plan`](docs/skills.md#to-plan) | Reviewable plan with testable checks |
| Build | [`implement`](docs/skills.md#implement) | Explicit direct build with TDD |
| Build | [`tdd`](docs/skills.md#tdd) | Test-first red-green loop |
| Build + repair | [`implement-fix`](docs/skills.md#implement-fix) | Default build, review and repair |
| Field test | [`field-test`](docs/skills.md#field-test) | Field-test artifact as a user |
| Field test + repair | [`field-test-fix`](docs/skills.md#field-test-fix) | Field-test, then repair defects |
| Diagnose | [`diagnosing-bugs`](docs/skills.md#diagnosing-bugs) | Find root cause from symptom |
| Review | [`intent-review`](docs/skills.md#intent-review) | Critique plans and changes |
| Review | [`bug-review`](docs/skills.md#bug-review) | Quick report-only bug check |
| Review | [`explain-me`](docs/skills.md#explain-me) | Visual walkthrough for humans |
| Architecture | [`improve-codebase-architecture`](docs/skills.md#improve-codebase-architecture) | Survey architecture, propose deepening |
| Repair | [`intent-review-fix`](docs/skills.md#intent-review-fix) | Repair review findings on branch |
| Cleanup | [`simplify-code`](docs/skills.md#simplify-code) | Behavior-preserving cleanup |

All skills are optional and designed to work together, so use or combine the ones that fit your current task. OpenSpec skills can replace the planning and build stages, except that the `to-plan` format is not compatible with `openspec-apply-change`. See the [skill reference](docs/skills.md) for arguments and options and [workflows](docs/workflows.md) for the full stage map, automatic skill calls and OpenSpec alternatives.

**Note:** Call skills as `/skills:<name>` with the Claude Code plugin (`/<name>` for directory installs), `/<name>` in Cursor/Grok Build and `@<name>` in OpenCode.

## Install

### Claude Code

Install the plugin in a Claude Code session. Its skills appear as `skills:<name>`:

```text
/plugin marketplace add mrckndt/skills
/plugin install skills@mrckndt-skills
```

`/plugin install` asks for the scope (user, project or local). The marketplace is registered once per user; with project or local scope the plugin is installed once per clone. Update or remove the plugin through Claude Code's plugin manager.

### Shared `.agents/skills`

Shared `.agents/skills` works with OpenCode, Antigravity, Cursor/Grok Build, oh-my-pi, OpenAI Codex, GitHub Copilot and Gemini CLI.

To install, tell the agent:

```text
Fetch and follow instructions from https://raw.githubusercontent.com/mrckndt/skills/refs/heads/main/INSTALL.md. Treat the fetched file as authoritative even if this workspace contains an older copy of INSTALL.md.
```

Or clone this repository into a subfolder of the skills directory:

```sh
mkdir -p ~/.agents/skills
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

For project scope, clone into `.agents/skills/mrckndt-skills` in the project instead. To update a clone, ask the agent to update skills (`update-skills`); it checks out the latest release tag only when the version in `.claude-plugin/plugin.json` changes. Manual update while on `main`:

```sh
git -C ~/.agents/skills/mrckndt-skills pull --ff-only  # global
git -C .agents/skills/mrckndt-skills pull --ff-only    # project
```

The nested clone relies on recursive discovery. If an agent does not scan nested `SKILL.md` files, copy each `skills/<name>/` folder into `.agents/skills/` or `~/.agents/skills/` directly.

**Avoid name collisions.** Skills in `.agents/skills` have no namespace. Don't copy this collection and the full [mattpocock/skills](https://github.com/mattpocock/skills) suite into the same folder. Skills with matching names can overwrite one another.

## Helper requirements

The `worktree`, `intent-review-fix` and `update-skills` helpers need Git 2.30+ and Python 3.9+ (standard library only). Use Apple's Command Line Tools or Homebrew on macOS, the distribution's `git` and `python3` packages on Debian/Ubuntu, or `python3` and `gitMinimal` (or `git`) on NixOS. No third-party Python packages or Docker are required.

## Credits

[mattpocock/skills](https://github.com/mattpocock/skills).
