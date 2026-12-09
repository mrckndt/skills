# skills

A small, portable set of Agent Skills, following the [Agent Skills specification](https://agentskills.io/specification). Most are ported with minimal changes from [mattpocock/skills](https://github.com/mattpocock/skills) and the [OpenAI Codex](https://github.com/openai/codex) review rubric; each skill folder has a `SOURCE.md` (origin, commit, changes) and its upstream `LICENSE`.

## Skills

| Skill | What it does | Source |
|---|---|---|
| `grilling` | Interviews you about a plan until the design tree is settled. | Pocock, verbatim |
| `grill-with-docs` | `grilling` plus `domain-modeling`: updates `GLOSSARY.md` and ADRs as decisions land. | Pocock, verbatim |
| `domain-modeling` | Builds the project's domain language (`GLOSSARY.md`) and ADRs (`docs/adr/`). | Pocock, verbatim |
| `codebase-design` | Vocabulary for modules, interfaces, depth and seams; used by `tdd`. | Pocock, verbatim |
| `tdd` | Red-green loop, tests at agreed seams. | Pocock, seams taken from the plan/spec |
| `implement` | Implements a spec, plan, ticket or OpenSpec change with `tdd`, commits, then runs `code-review` once. | Pocock, adapted |
| `code-review` | Standards and Spec review in two parallel subagents. | Pocock, adapted |
| `bug-review` | Codex `/review`: unchanged rubric in a fresh-context subagent, Codex target prompts and output. | Codex rubric + own wrapper |
| `intent-review` | Intent, system-footprint, defect and security critique (`plan`, `review`, `explain`). | Own |
| `token-saver` | Session-scoped compressed chat replies (on, off, status). | Own |

## Workflows

- **Small tool:** plan mode (or `grilling` if the idea is vague) -> `implement` -> optional `bug-review`.
- **Long-lived work:** `grill-with-docs` -> `/opsx:propose` (OpenSpec) -> `implement openspec/changes/<id>/` -> optional `bug-review` -> `/opsx:archive`.
- **Plan review and final human review:** `intent-review plan` / `intent-review review`, run by hand.
- Ask the plan or `/opsx:propose` for a "Test seams" section; `tdd` uses it instead of asking you.
- `implement` runs one review/fix pass; ask for more rounds when you want them.
- OpenSpec is optional: `implement`, `tdd` and `code-review` work the same from a plan file or a plan in the conversation.

## Install

Install per project. Don't mix with the full Pocock suite unless the host namespaces plugin skills (`implement`, `tdd` and `code-review` clash).

**Claude Code** (plugin; skills appear as `skills:<name>`, updates with the repo):

```bash
claude plugin marketplace add mrckndt/skills --scope project
claude plugin install skills@mrckndt --scope project
```

Without `--scope project` both default to user scope.

**Cursor / cursor-agent** (plugin): in the editor, open **Customize**, choose **From GitHub Repository**, enter `https://github.com/mrckndt/skills`, then **Install** the `skills` plugin with project scope. cursor-agent loads installed plugins; it has no install command of its own. Untested: the repo is its own plugin (`"source": "./"` in `.cursor-plugin/marketplace.json`), which Cursor's docs don't show. If the import fails, use the copy route below.

**opencode** (no plugin format for skills): clone this repo once and list its `skills/` folder in the project's `opencode.json`; `git pull` updates it:

```json
{ "$schema": "https://opencode.ai/config.json", "skills": ["~/src/skills/skills"] }
```

Call a skill with `@<name>` followed by its arguments, e.g. `@token-saver off`. This also loads manual-only skills (`disable-model-invocation: true` only hides a skill from the model's list).

**Copy route** (any host): `mkdir -p <project>/.agents/skills && cp -R skills/* <project>/.agents/skills/`. opencode and Cursor read `.agents/skills/`; Claude Code reads `.claude/skills/`.

## Use

`/bug-review [--uncommitted | --base <branch> | --commit <sha> [--title <title>] | --range <A..B> | <instructions>] [--spec <path>]` runs Codex's `/review` outside Codex: the unchanged rubric in a fresh-context subagent, Codex's prompts, options (as in `codex exec review`) and output format. Additions: `--range`, `--spec` (judge intent against a plan or OpenSpec change), and `CLAUDE.md` / `.cursor/rules/` as rule files. Without a target it asks for a preset. Report only.

`/token-saver` starts token saver. Arguments: `on` or `start` start it, `off` or `stop` stop it, `status` reports the mode. Plain `token-saver on`, `token-saver start`, `token-saver off`, `token-saver stop`, "stop token saver", and "turn off token saver" also work. A bare "token saver" does not start it.

`/intent-review` runs intent, system-footprint, defect, and security critique (`plan`, `review`, `explain`), based on [Maddila et al., 2026](https://arxiv.org/abs/2607.29516v2) (Intent, Drift, Spotlight): a blind backtranslator and a cold verifier run as fresh-context subagents, everything else in one pass. Name a plan or spec in plain words in the request; flags: `--save` (plan mode) and `--with-tests` (review mode).

## Layout

```
.claude-plugin/       # Claude Code: plugin.json + marketplace.json (this repo as a one-plugin marketplace)
.cursor-plugin/       # Cursor: same, in Cursor's format
skills/
└── <skill-name>/
    ├── SKILL.md      # Required: YAML frontmatter + instructions
    ├── SOURCE.md     # Ported skills: origin, commit, changes
    ├── LICENSE       # Ported skills: upstream license
    └── references/   # Optional: documentation
```

Each skill is a directory whose name matches the `name` field in its `SKILL.md` frontmatter. See the specification for required fields (`name`, `description`) and optional ones (`license`, `compatibility`, `metadata`, `allowed-tools`); skills may also include host-specific frontmatter fields (`argument-hint`, `disable-model-invocation`).

## Validate

```bash
claude plugin validate . --strict
skills-ref validate ./skills/<skill-name>
```

For skills that declare host-specific frontmatter extensions (`argument-hint`, `disable-model-invocation`), strip only those two keys in a temporary copy before running strict `skills-ref validate`.
