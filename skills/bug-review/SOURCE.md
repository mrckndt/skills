# Source

`SKILL.md` is new text by this repo. `references/rubric.md` is vendored.

- Repository: https://github.com/openai/codex
- Commit: `62bd9916cb9a1a576ad7a69e3cd6047a4d6d92d1` (the rubric last changed in `81de4f251c`, "Attribute review
  findings to repository rules")
- `references/rubric.md`: byte-identical copy of `codex-rs/prompts/templates/review/rubric.md` (loaded by Codex as
  `REVIEW_PROMPT` in `codex-rs/prompts/src/review_request.rs`).
- License: Apache-2.0 (see `LICENSE`); `NOTICE` copied from the Codex repository. Copyright 2025 OpenAI.

## What `SKILL.md` reproduces from Codex `/review`

- Target prompts and hints: `review_prompt` and `user_facing_hint` in `codex-rs/prompts/src/review_request.rs`
  (strings copied unchanged).
- Merge base with upstream preference: `merge_base_with_head` and `resolve_upstream_if_remote_ahead` in
  `codex-rs/git-utils/src/branch.rs`.
- Target options: `ReviewArgs` in `codex-rs/exec/src/cli.rs` and `build_review_request` in `codex-rs/exec/src/lib.rs`
  (`codex exec review --uncommitted | --base | --commit [--title] | <prompt>`).
- Preset menu: `open_review_popup` and the pickers in `codex-rs/tui/src/chatwidget/review_popups.rs`; inline text as
  custom instructions in `codex-rs/tui/src/chatwidget/slash_dispatch.rs`.
- Start/finish banners and their order: `codex-rs/tui/src/chatwidget.rs`; `exit_review_mode` in
  `codex-rs/core/src/tasks/review.rs` (finish item before the review text, also on interrupt).
- Reviewer setup (rubric as instructions, no web search, no sub-agents, never ask for approval):
  `start_review_conversation` in `codex-rs/core/src/tasks/review.rs` and `spawn_review_thread` in
  `codex-rs/core/src/session/review.rs`.
- Output parsing (strict: all fields required): `parse_review_output_event` in `codex-rs/core/src/tasks/review.rs`,
  structs `ReviewOutputEvent` and `ReviewFinding` in `codex-rs/protocol/src/protocol.rs`.
- Rendering: `render_review_output_text` and `format_review_findings_block` in `codex-rs/protocol/src/review_format.rs`.

## Differences from Codex

Listed in full in the "Differences from Codex" section of `SKILL.md`:

- Additions: `--range <A..B>`; `CLAUDE.md` and `.cursor/rules/` as rule files; `--spec <path>`.
- Necessary on other hosts: rubric read by a subagent instead of set as its system prompt; restrictions as prompt
  text instead of configuration; no streaming of intermediate activity; plain-text questions instead of pickers;
  `/bug-review` in the interrupt message; output in a fenced text block.
- Not ported: the `review_model` setting; custom instructions from stdin.
