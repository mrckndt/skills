# Install mrckndt/skills

Instructions for an agent (OpenCode, cursor-agent) and for humans. Skills are installed as plain folders; no settings file is needed for route A.

Before running anything, stop and ask the user these questions, then wait for the answers. If the user gives no answer, use project scope and route A; never write to the home directory without an explicit answer.

1. Scope: **project** (`.agents/skills` in the current project, the default) or **global** (`~/.agents/skills`, all projects)?
2. Only if the host is OpenCode: **route A** (copy, the shared route, works in OpenCode and Cursor) or **route B** (pointer, OpenCode only, updates with `git pull`)? In Cursor, always use route A.

## Route A: copy (OpenCode and Cursor)

Project scope:

```bash
mkdir -p .agents/skills && curl -fsSL https://github.com/mrckndt/skills/archive/refs/heads/main.tar.gz | tar -xz --strip-components=2 -C .agents/skills skills-main/skills
```

Global scope:

```bash
mkdir -p ~/.agents/skills && curl -fsSL https://github.com/mrckndt/skills/archive/refs/heads/main.tar.gz | tar -xz --strip-components=2 -C ~/.agents/skills skills-main/skills
```

Update: run the same command again; it overwrites the files. A skill deleted upstream stays behind locally, so remove it by hand.

## Route B: pointer (OpenCode only)

Clone once under the OpenCode config folder. Do not name the folder `plugins` or `skills`: OpenCode loads every folder in `plugins/` as a plugin and scans `skills/` itself.

```bash
git clone --depth 1 https://github.com/mrckndt/skills.git ~/.config/opencode/skills-user/mrckndt-skills
```

Add the skills folder to `opencode.json` (project file for project scope, `~/.config/opencode/opencode.json` for global). Keep existing keys:

```json
{ "$schema": "https://opencode.ai/config.json", "skills": ["~/.config/opencode/skills-user/mrckndt-skills/skills"] }
```

Update: `git -C ~/.config/opencode/skills-user/mrckndt-skills pull`.

## Check

List the installed skills (do not run any of them) and confirm the skills from this repo are among them. Skills marked `disable-model-invocation: true` (for example `grill-with-docs`) are hidden from the model's list but can be called by hand.
