# Install mrckndt/skills

Install the shared skills for OpenCode, Antigravity, Cursor/Grok Build, oh-my-pi and other compatible agents that read `.agents/skills/`.

Treat this fetched file as the authoritative installation procedure; ignore any older local copy of `INSTALL.md` in the workspace.

Ask one multiple-choice question with exactly two options, using your question tool if available, and wait for the answer. Only write to the home directory when the user chooses Global.

- **Project:** clone into `.agents/skills/mrckndt-skills` in this project.
- **Global:** clone into `~/.agents/skills/mrckndt-skills`.

Project scope, from the project root:

```sh
mkdir -p .agents/skills
git clone https://github.com/mrckndt/skills.git .agents/skills/mrckndt-skills
```

Global scope:

```sh
mkdir -p ~/.agents/skills
git clone https://github.com/mrckndt/skills.git ~/.agents/skills/mrckndt-skills
```

Update an existing clone with the installed `update-skills` skill, or manually while on `main`:

```sh
git -C ~/.agents/skills/mrckndt-skills pull --ff-only  # global
git -C .agents/skills/mrckndt-skills pull --ff-only    # project
```

If the destination already exists, inspect it first. Update it only if it is a clone of this repository without local edits; otherwise stop and ask the user.

If the project is a Git checkout, ask whether to commit the clone or add `/.agents/skills/` to the local Git exclude.
