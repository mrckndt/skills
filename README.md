# skills

A small, portable set of Agent Skills, following the [Agent Skills specification](https://agentskills.io/specification).

## Install

Don't mix with the full [mattpocock/skills](https://github.com/mattpocock/skills) suite: `implement` will collide.

### Claude Code

Plugin; skills appear as `skills:<name>` and update with the repo:

```bash
claude plugin marketplace add mrckndt/skills
claude plugin install skills@mrckndt --scope project
```

The marketplace is registered once per user; `--scope project` limits the plugin install to this project (without it, user scope).

### OpenCode and Cursor

Skill folders, no settings file: copy the skills into the project's `.agents/skills`, which both read. Tell the agent:

```text
Fetch and follow instructions from https://raw.githubusercontent.com/mrckndt/skills/refs/heads/main/INSTALL.md
```

Or run it yourself (project scope; `INSTALL.md` has the global `~/.agents/skills` variant):

```bash
mkdir -p .agents/skills && curl -fsSL https://github.com/mrckndt/skills/archive/refs/heads/main.tar.gz | tar -xz --strip-components=2 -C .agents/skills skills-main/skills
```

Update by running the same command again. A skill deleted upstream stays behind; remove it by hand.

### OpenCode pointer route

Updates with `git pull`. Clone under the OpenCode config folder (not into `plugins/` or `skills/`, which OpenCode treats specially) and point `opencode.json` at it:

```bash
git clone --depth 1 https://github.com/mrckndt/skills.git ~/.config/opencode/skills-repo
```

```json
{ "$schema": "https://opencode.ai/config.json", "skills": ["~/.config/opencode/skills-repo/skills"] }
```

Use the project's `opencode.json` for project scope or `~/.config/opencode/opencode.json` for global. Call a skill with `@<name>` followed by its arguments, e.g. `@token-saver off`. This also loads manual-only skills (`disable-model-invocation: true` only hides a skill from the model's list).

### Cursor plugin

Untested past the team admin gate on third-party plugin imports; the install step is interactive:

```bash
cursor-agent plugin marketplace add https://github.com/mrckndt/skills
```

Then run `/plugin` inside `cursor-agent`. Update with `cursor-agent plugin marketplace update https://github.com/mrckndt/skills`.

## Workflows

- **Small change:** plan mode (or `brainstorming-with-docs` if the idea is vague) -> `implement`.
- **Long-lived work:** `brainstorming-with-docs` and/or `/openspec-explore` -> `/openspec-propose` -> `implement openspec/changes/<id>/` or `/openspec-apply-change` -> `/openspec-archive-change`.
- **Reviews:** `intent-review plan` before coding; after coding `bug-review` for bugs and `intent-review review` for intent drift and the final human review.

Notes:

- Call skills as `/skills:<name>` in Claude Code and `@<name>` in OpenCode.
- `brainstorming-with-docs` and `/openspec-explore` can be combined in one conversation: both feed the context that `/openspec-propose` turns into the change files. `brainstorming-with-docs` decides itself whether to write docs (ADRs, glossary); `/openspec-propose` writes the OpenSpec files.
- `implement` runs one `code-review` and fix pass; ask for more rounds when you want them.
- OpenSpec is optional: `brainstorming-with-docs` -> `implement` works as well, as does `implement` from a plan file or a plan in the conversation.
- `brainstorming` and `brainstorming-with-docs` alias `grilling` and `grill-with-docs`, so the agent shows both names.

## Credits

Some skills are ported from [mattpocock/skills](https://github.com/mattpocock/skills) and other projects. Each ported skill keeps a `SOURCE.md` (origin, commit, changes) and its upstream `LICENSE` in its folder.
