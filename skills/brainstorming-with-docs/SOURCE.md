# Source

Adapted from Matt Pocock's `grill-with-docs`.

- Repository: https://github.com/mattpocock/skills
- Commit: `1fffdf0c54d934d4cde43044cdf7477ec5284dfd`
- Path: `skills/engineering/grill-with-docs`
- License: MIT (see `LICENSE`), Copyright (c) 2026 Matt Pocock
- Local rename: this skill is `brainstorming-with-docs` instead of upstream `grill-with-docs`.

## Intentional deviations

- Rename the skill and update `name` and `description` to a trigger-based description.
- Remove `disable-model-invocation: true` so agents can autoload it.
- Call `brainstorming` and `domain-modeling` sequentially through the Skill tool and apply both throughout the interview, instead of upstream's single sentence calling the Skill tool twice for `grilling` and `domain-modeling`.
- Give fact-finding sub-agents the active checkout so they read this task's docs.

## Unmodified files

`LICENSE` is copied verbatim.
