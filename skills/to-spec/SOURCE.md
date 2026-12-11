# Source

- Repository: https://github.com/mattpocock/skills
- Commit: `26fa27ad68141638ee4bc87a99b37dbca79a13da`
- Path: `skills/engineering/to-spec`
- License: MIT (see `LICENSE`), Copyright (c) 2026 Matt Pocock
- `agents/openai.yaml` (Codex UI metadata) not copied.

## Changes

`SKILL.md`:

- Description: "publish it to the project issue tracker" became "write it to a markdown file".
- Removed the line "The issue tracker and triage label vocabulary should have been provided to you. If not, tell the
  user to run `/setup-matt-pocock-skills`." (setup skill not ported).
- Step 3: "publish it to the project issue tracker. Apply the `ready-for-agent` triage label - no need for additional
  triage." became writing the spec to `docs/plans/<slug>.md` (creating `docs/plans/` if needed), or to the path the
  user passed.

`<spec-template>` is verbatim.
