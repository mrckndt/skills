---
name: update-skills
description: Update the shared .agents/skills clone to the latest released tag or a named tag. Use when the user asks to update the mrckndt skills or switch to a release tag.
argument-hint: "[--tag <tag>]"
---

# Update Skills

Input: `$ARGUMENTS`

Read `Input` above if substituted; otherwise take the text after `update-skills` in the user message. `<skill-dir>` is the installed directory of this `SKILL.md`.

Run the updater from the clone containing this skill with Git 2.30+ and Python 3.9+ on `PATH`:

```sh
python3 -I -S -B -X utf8 "<skill-dir>/scripts/update_skills.py"
```

Append `--tag <tag>` when the user names a released tag. Report the script's output and exit status.
