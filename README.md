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

**Cursor / cursor-agent** (plugin): in the editor, open **Customize**, choose **From GitHub Repository**, enter `https://github.com/mrckndt/skills`, then **Install** the `skills` plugin with project scope. cursor-agent loads installed plugins; it has no install command of its own. Untested: the repo is its own plugin (`"source": "./"` in `.cursor-plugin/marketplace.json`), which Cursor's docs don't show. If the import fails, use the copy route below.

**opencode** (no plugin format for skills): clone this repo once (the example uses `~/src/skills`) and list its `skills/` folder in the project's `opencode.json`; `git pull` updates it:

```json
{ "$schema": "https://opencode.ai/config.json", "skills": ["~/src/skills/skills"] }
```

Call a skill with `@<name>` followed by its arguments, e.g. `@token-saver off`. This also loads manual-only skills (`disable-model-invocation: true` only hides a skill from the model's list).

**Copy route** (any host, no updates): copy `skills/*` into the project's skill folder.

```bash
cp -R skills/* <project>/.agents/skills/   # opencode, Cursor
cp -R skills/* <project>/.claude/skills/   # Claude Code (opencode reads this too)
```

Create the target folder first (`mkdir -p`).

## Workflows

Skill names below are written bare. Call them as `/skills:<name>` in Claude Code and `@<name>` in opencode.

- **Small change:** plan mode (or `grill-with-docs` if the idea is vague) -> `implement`.
- **Long-lived work:** `grill-with-docs` and/or `/openspec-explore` -> `/openspec-propose` (OpenSpec) -> `implement openspec/changes/<id>/` or `/openspec-apply-change` -> `/openspec-archive-change`.
- **Reviews (run by hand):** `intent-review plan` before coding; after coding `bug-review` for bugs and `intent-review review` for intent drift and the final human review.

Notes:

- `grill-with-docs` and `/openspec-explore` can be combined in one conversation: both feed the context that `/openspec-propose` turns into the change files. `grill-with-docs` decides itself whether to write docs (ADRs, glossary); `/openspec-propose` writes the OpenSpec files.
- Ask the plan or `/openspec-propose` for a "Test seams" section; `tdd` uses it instead of asking you.
- `implement` runs one `code-review` and fix pass; ask for more rounds when you want them.
- OpenSpec is optional: `grill-with-docs` -> `implement` works as well, as does `implement` from a plan file or a plan in the conversation.
