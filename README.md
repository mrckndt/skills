# skills

A portable collection of engineering skills that follow the [Agent Skills specification](https://agentskills.io/specification).

## Workflows

Use any stage on its own or combine skills with plain prompts, plan mode or [OpenSpec](https://github.com/Fission-AI/OpenSpec).

- **Plan & align:** Start `brainstorming-with-docs`; it creates or switches to a task checkout only when it first writes a glossary or ADR entry. You can also use plan mode, chat or `openspec-explore`.
- **Write one plan:** `to-plan` produces `docs/plans/<slug>.md` with observable goals and linked acceptance checks, plus an optional `--html` view. Existing specs still work. OpenSpec remains native, without a second plan. Use `intent-review plan` for consequential design choices.
- **Build:** `implement` accepts requests, plans, specs, tickets and OpenSpec changes. It uses TDD unless you explicitly opt out, checks every requirement and commits only permitted, verified work. Opting out changes the order of work, not which tests are required.
- **Diagnose:** `diagnosing-bugs` starts with the reported symptom. Use the short path for obvious causes and the full investigation for hard bugs or performance regressions.
- **Review & understand:** `intent-review review` for intent drift, footprint, and where to focus your review; `explain-me` for a visual HTML walkthrough of code, changes, docs, plans or general concepts; `bug-review` for fast, report-only bug checks.
- **Repair:** `fix-review` validates a new or supplied v3 handoff from `intent-review`, resumes the task checkout or creates it on the existing feature branch, confirms defects before editing and independently reviews the final revision. It runs one repair round by default, with a maximum of two.

`implement` and `fix-review` each run `simplify-code` once before final verification, unless you pass `--no-simplify`. Neither calls the other. `implement` simplifies only what it built; `fix-review` simplifies only its repairs, never the whole branch. No repairs means no cleanup. Use `simplify-code --report` for standalone advice without edits.

Common paths:

- **Small fix:** reproduce the bug → write a failing regression test → fix the bug → rerun the test. Use `bug-review` if useful.
- **Feature:** `brainstorming-with-docs` → `to-plan <task>` → `implement`. The first skill that writes creates or resumes `.worktrees/<slug>`, adds `/.worktrees/` to the clone's local Git exclude and switches there when the host supports it; run `worktree <task>` first to select it early. Keep the glossary, ADRs and plan in the same checkout. Optionally run `fix-review` once the changes are committed and the feature checkout is clean. Its final summary includes the independent review.
- **Consequential change:** add `intent-review plan` before building and a human-facing `intent-review review` on the final state. Check impact, rollback and required human decisions separately from correctness.
- **OpenSpec:** select the task checkout with `worktree <task>` first, then `openspec-propose` → `intent-review plan openspec/changes/<id>/` → `implement openspec/changes/<id>/` (or native `openspec-apply-change`) → review and verify → `openspec-archive-change` when ready. The [change is the plan](skills/to-plan/references/openspec.md). Scenarios define what to verify; tasks track what remains to do.

### Calling skills

- Call skills as `/skills:<name>` in Claude Code, `/<name>` in Cursor and `@<name>` in OpenCode. Manual-only discovery depends on the host. Install the complete collection so relative references resolve.
- OpenSpec skills are `openspec-explore`, `openspec-propose`, `openspec-apply-change` and `openspec-archive-change`; invoke them like any other skill.
- `brainstorming` and `brainstorming-with-docs` are aliases for `grilling` and `grill-with-docs`, respectively.

## Install

The helpers use Git 2.30+ and Python 3.9+ (standard library only). See [helper requirements](INSTALL.md#helper-requirements) for macOS, Homebrew, Debian, Ubuntu and NixOS. No third-party Python packages or Docker are required.

### Claude Code

Install the plugin in a Claude Code session. Its skills appear as `skills:<name>`:

```text
/plugin marketplace add mrckndt/skills
/plugin install skills@mrckndt-skills
```

Claude asks for the scope (user, project or local); project is recommended. The CLI equivalents set it directly: `claude plugin marketplace add mrckndt/skills` and `claude plugin install skills@mrckndt-skills --scope project`. The marketplace is registered once per user; with project or local scope the plugin is installed once per clone, and copying `enabledPlugins` into another repo does not install it.

### OpenCode and Cursor

Both hosts read the project's `.agents/skills` folder without a settings file. OpenCode can also load skills from a clone via `opencode.json`. See [installation options](INSTALL.md#choose-an-installation).

**Avoid name collisions.** Skills in `.agents/skills` have no namespace. Don't copy this collection and the full [mattpocock/skills](https://github.com/mattpocock/skills) suite into the same folder. Skills with matching names can overwrite one another.

To install or update, tell the agent:

```text
Fetch and follow instructions from https://raw.githubusercontent.com/mrckndt/skills/refs/heads/main/INSTALL.md
```

Updating a copy leaves skills that were removed upstream on disk. Review stale copies before approving their removal.

### Cursor plugin

In a `cursor-agent` session:

```text
/plugin marketplace add https://github.com/mrckndt/skills
/plugin
```

Install `skills` from the `/plugin` menu. The CLI equivalent of the first step is `cursor-agent plugin marketplace add https://github.com/mrckndt/skills`; update with `cursor-agent plugin marketplace update https://github.com/mrckndt/skills`.

## Credits

[mattpocock/skills](https://github.com/mattpocock/skills).
