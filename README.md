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

**Note:** Call skills as `/skills:<name>` in Claude Code, `/<name>` in Cursor/Grok Build and `@<name>` in OpenCode.

## Install

The helpers use Git 2.30+ and Python 3.9+ (standard library only). See [helper requirements](INSTALL.md#helper-requirements) for macOS, Homebrew, Debian, Ubuntu and NixOS. No third-party Python packages or Docker are required.

### Claude Code

Install the plugin in a Claude Code session. Its skills appear as `skills:<name>`:

```text
/plugin marketplace add mrckndt/skills
/plugin install skills@mrckndt-skills
```

Claude asks for the scope (user, project or local); project is recommended. The CLI equivalents set it directly: `claude plugin marketplace add mrckndt/skills` and `claude plugin install skills@mrckndt-skills --scope project`. The marketplace is registered once per user; with project or local scope the plugin is installed once per clone, and copying `enabledPlugins` into another repo does not install it.

### OpenCode and Cursor/Grok Build

Both hosts read the project's `.agents/skills` folder without a settings file. OpenCode can also load skills from a clone via `opencode.json`. See [installation options](INSTALL.md#choose-an-installation).

**Avoid name collisions.** Skills in `.agents/skills` have no namespace. Don't copy this collection and the full [mattpocock/skills](https://github.com/mattpocock/skills) suite into the same folder. Skills with matching names can overwrite one another.

To install or update, tell the agent:

```text
Fetch and follow instructions from https://raw.githubusercontent.com/mrckndt/skills/refs/heads/main/INSTALL.md
```

Updating a copy leaves skills that were removed upstream on disk. Review stale copies before approving their removal.

### Cursor/Grok Build plugin

In a `cursor-agent` session:

```text
/plugin marketplace add https://github.com/mrckndt/skills
/plugin
```

Install `skills` from the `/plugin` menu. The CLI equivalent of the first step is `cursor-agent plugin marketplace add https://github.com/mrckndt/skills`; update with `cursor-agent plugin marketplace update https://github.com/mrckndt/skills`.

## Credits

[mattpocock/skills](https://github.com/mattpocock/skills).
