# skills

A small, portable set of Agent Skills, following the [Agent Skills specification](https://agentskills.io/specification).

## Workflows

Every stage is optional and pluggable - mix skills, plain prompts, plan mode, or [OpenSpec](https://github.com/Fission-AI/OpenSpec) as the task needs:

- **Plan & align:** `brainstorming-with-docs` (or plan mode, chat, or `/openspec-explore`).
- **Write spec / plan:** `to-spec` (exhaustive spec in `docs/specs/<slug>.md`), `to-plan` (concise human-reviewable & buildable plan in `docs/plans/<slug>.md`, optional `--html`), or `/openspec-propose`, plus optional `intent-review plan` before coding.
- **Build:** `implement` (accepts any plan/spec file), a plain prompt, or `/openspec-apply-change`.
- **Diagnose:** `diagnosing-bugs` for hard bugs and performance regressions: red-capable repro first, then minimise, rank hypotheses, fix with a regression test, and clean up.
- **Review & understand:** `intent-review review` for intent drift, footprint, and where to focus your review; `intent-review explain` for runtime walkthroughs; `bug-review` for fast, report-only bug checks.
- **Fix & clean:** `fix-review` runs a bounded review-fix loop that fixes what it can and pauses where a fix needs a judgment call (`--yolo` decides those itself except feature/component removals, hands-off, on the local branch), then one `simplify-code` pass. `simplify-code` also runs standalone for repo standards and smell cleanup (`--report` lists candidates without editing). (OpenSpec: close with `/openspec-archive-change`.)

Notes:

- Call skills as `/skills:<name>` in Claude Code, `/<name>` in Cursor and `@<name>` in OpenCode. Manual-only skills (`disable-model-invocation: true`) are hidden from the model's list so they add zero context load, and can still be called this way.
- `brainstorming` and `brainstorming-with-docs` alias `grilling` and `grill-with-docs`, so the agent shows both names.

## Install

### Claude Code

Plugin; skills appear as `skills:<name>` and update with the repo. In a session:

```text
/plugin marketplace add mrckndt/skills
/plugin install skills@mrckndt-skills
```

Claude asks for the scope (user, project or local); project is recommended. The CLI equivalents set it directly: `claude plugin marketplace add mrckndt/skills` and `claude plugin install skills@mrckndt-skills --scope project`. The marketplace is registered once per user; with project or local scope the plugin is installed once per clone, and copying `enabledPlugins` into another repo does not install it.

### OpenCode and Cursor

Skill folders, no settings file: copy the skills into the project's `.agents/skills`, which both read (OpenCode can instead point `opencode.json` at a clone; `INSTALL.md` asks). Tell the agent:

```text
Fetch and follow instructions from https://raw.githubusercontent.com/mrckndt/skills/refs/heads/main/INSTALL.md
```

Update by asking the agent to follow it again. A skill deleted upstream stays behind; remove it by hand.

Skills in `.agents/skills` have no namespace: don't mix with the full [mattpocock/skills](https://github.com/mattpocock/skills) suite there, same-named skills overwrite each other.

### Cursor plugin

In a `cursor-agent` session:

```text
/plugin marketplace add https://github.com/mrckndt/skills
/plugin
```

Install `skills` from the `/plugin` menu. The CLI equivalent of the first step is `cursor-agent plugin marketplace add https://github.com/mrckndt/skills`; update with `cursor-agent plugin marketplace update https://github.com/mrckndt/skills`.

## Credits

Some skills are ported from [mattpocock/skills](https://github.com/mattpocock/skills) and other projects. Each ported skill keeps a `SOURCE.md` (origin, commit, changes) and its upstream `LICENSE` in its folder.
