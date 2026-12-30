---
name: update-skills
description: Update the shared .agents/skills clone to the latest released tag or a named tag. Use when the user asks to update the mrckndt skills or switch to a release tag.
argument-hint: "[--tag <tag>]"
---

# Update Skills

Input: `$ARGUMENTS`

Read `Input` above if substituted; otherwise take the text after `update-skills` in the user message. `<skill-dir>` is the installed directory of this `SKILL.md`.

Run the updater from the clone containing this skill:

```sh
python3 "<skill-dir>/scripts/update_skills.py"
```

Pass `--tag <tag>` only when the user names a specific released tag. Do not edit the clone or choose a tag yourself. Report the script's output and stop on a nonzero exit.

The script requires Git 2.30+ and Python 3.9+ on `PATH`. It refuses local changes or untracked files, fetches tags, compares `.claude-plugin/plugin.json` versions, and checks out the target tag only when the version differs. It never resets, stashes or deletes files.
