# skills

A small, portable set of Agent Skills, following the [Agent Skills specification](https://agentskills.io/specification).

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

## Workflows

- **Small change:** plan mode (or `brainstorming-with-docs`, optionally followed by `to-spec` to write a plan file) -> `implement`.
- **Long-lived work:** `brainstorming-with-docs` and/or `/openspec-explore` -> `/openspec-propose` -> `implement openspec/changes/<id>/` or `/openspec-apply-change` -> `/openspec-archive-change`.
- **Reviews:** `intent-review plan` before coding; after coding `bug-review` for bugs and `intent-review review` for intent drift and the final human review.

Notes:

- Call skills as `/skills:<name>` in Claude Code, `/<name>` in Cursor and `@<name>` in OpenCode. Manual-only skills (`disable-model-invocation: true`) are hidden from the model's list but can still be called this way.
- `brainstorming-with-docs` and `/openspec-explore` can be combined in one conversation: both feed the context that `/openspec-propose` turns into the change files. `brainstorming-with-docs` decides itself whether to write docs (ADRs, glossary); `/openspec-propose` writes the OpenSpec files.
- `implement` runs one `code-review` and fix pass; ask for more rounds when you want them.
- OpenSpec is optional: `brainstorming-with-docs` -> `to-spec` (writes `docs/plans/<slug>.md`, or a path you pass) -> `implement` works without it, as does `brainstorming-with-docs` -> `implement` directly or `implement` from any plan file.
- `brainstorming` and `brainstorming-with-docs` alias `grilling` and `grill-with-docs`, so the agent shows both names.

## Where skills save files

Skills write into fixed folders of the repo they run in ([ADR 0001](docs/adr/0001-skill-output-directories.md)):

| Path | Written by | Tracked |
|---|---|---|
| `docs/plans/<slug>.md` | `to-spec`; the prompt that ends an `intent-review plan` run | yes |
| `docs/adr/NNNN-<slug>.md` | `domain-modeling` | yes |
| `GLOSSARY.md` | `domain-modeling` | yes |
| `docs/reviews/<YYYY-MM-DD>-<skill>-<slug>.{md,html}` | `intent-review review` | no: added to `.git/info/exclude`, never read by later reviews |

## Credits

Some skills are ported from [mattpocock/skills](https://github.com/mattpocock/skills) and other projects. Each ported skill keeps a `SOURCE.md` (origin, commit, changes) and its upstream `LICENSE` in its folder.
