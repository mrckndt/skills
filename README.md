# skills

A small, portable set of Agent Skills, following the [Agent Skills specification](https://agentskills.io/specification). Ported skills keep a `SOURCE.md` (origin, commit, changes) and their upstream `LICENSE` in their folder.

## Install

Install per project. Don't mix with the full [mattpocock/skills](https://github.com/mattpocock/skills) suite unless the host namespaces plugin skills (`implement`, `tdd` and `code-review` clash).

**Claude Code** (plugin; skills appear as `skills:<name>`, updates with the repo):

```bash
claude plugin marketplace add mrckndt/skills
claude plugin install skills@mrckndt --scope project
```

The marketplace is registered once per user; `--scope project` limits the plugin install to this project (without it, user scope).

**opencode and Cursor** (skill folders, no settings file): copy the skills into the project's `.agents/skills`, which both read. Tell the agent:

```text
Fetch and follow instructions from https://raw.githubusercontent.com/mrckndt/skills/refs/heads/main/INSTALL.md
```

Or run it yourself (project scope; `INSTALL.md` has the global `~/.agents/skills` variant):

```bash
mkdir -p .agents/skills && curl -fsSL https://github.com/mrckndt/skills/archive/refs/heads/main.tar.gz | tar -xz --strip-components=2 -C .agents/skills skills-main/skills
```

Update by running the same command again. A skill deleted upstream stays behind; remove it by hand.

**opencode, pointer route** (updates with `git pull`): clone under the opencode config folder (not into `plugins/` or `skills/`, which opencode treats specially) and point `opencode.json` at it:

```bash
git clone --depth 1 https://github.com/mrckndt/skills.git ~/.config/opencode/skills-repo
```

```json
{ "$schema": "https://opencode.ai/config.json", "skills": ["~/.config/opencode/skills-repo/skills"] }
```

Use the project's `opencode.json` for project scope or `~/.config/opencode/opencode.json` for global. Call a skill with `@<name>` followed by its arguments, e.g. `@token-saver off`. This also loads manual-only skills (`disable-model-invocation: true` only hides a skill from the model's list).

**Cursor plugin** (untested past the team admin gate on third-party plugin imports; the install step is interactive):

```bash
cursor-agent plugin marketplace add https://github.com/mrckndt/skills
```

Then run `/plugin` inside `cursor-agent`. Update with `cursor-agent plugin marketplace update https://github.com/mrckndt/skills`.

## Workflows

Skill names below are written bare. Call them as `/skills:<name>` in Claude Code and `@<name>` in opencode.

- **Small change:** plan mode (or `brainstorming-with-docs` if the idea is vague) -> `implement`.
- **Long-lived work:** `brainstorming-with-docs` and/or `/openspec-explore` -> `/openspec-propose` (OpenSpec) -> `implement openspec/changes/<id>/` or `/openspec-apply-change` -> `/openspec-archive-change`.
- **Reviews (run by hand):** `intent-review plan` before coding; after coding `bug-review` for bugs and `intent-review review` for intent drift and the final human review.

Notes:

- `brainstorming-with-docs` and `/openspec-explore` can be combined in one conversation: both feed the context that `/openspec-propose` turns into the change files. `brainstorming-with-docs` decides itself whether to write docs (ADRs, glossary); `/openspec-propose` writes the OpenSpec files.
- Ask the plan or `/openspec-propose` for a "Test seams" section; `tdd` uses it instead of asking you.
- `implement` runs one `code-review` and fix pass; ask for more rounds when you want them.
- OpenSpec is optional: `brainstorming-with-docs` -> `implement` works as well, as does `implement` from a plan file or a plan in the conversation.
- `brainstorming` and `brainstorming-with-docs` are alias skills for the ported `grilling` and `grill-with-docs`, which keep their upstream names.
