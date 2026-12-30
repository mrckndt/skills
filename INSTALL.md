# Install mrckndt/skills

Install the shared skills for OpenCode, Antigravity, Cursor/Grok Build, oh-my-pi and other compatible agents that read `.agents/skills/`.

Ask the user whether to install for this project or globally. Use your question tool if it is available; otherwise ask in plain text and wait for the reply. Only write to the home directory when the user chooses global scope.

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

Update an existing clone with the installed `update-skills` skill, or manually:

```sh
git -C <clone> pull --ff-only
```

If the destination already exists, inspect it first. Update it only if it is a clone of this repository without local edits; otherwise stop and ask the user.

If the project is a Git checkout, ask whether to commit the clone or add `/.agents/skills/` to the local Git exclude.
