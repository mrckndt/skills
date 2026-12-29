# Source

Adapted from OpenAI Codex's review rubric.

- Repository: https://github.com/openai/codex
- Commit: `62bd9916cb9a1a576ad7a69e3cd6047a4d6d92d1` (the rubric last changed in `81de4f251c`, "Attribute review findings to repository rules")
- Path: `codex-rs/prompts/templates/review/rubric.md` (loaded by Codex as `REVIEW_PROMPT` in `codex-rs/prompts/src/review_request.rs`)
- License: Apache-2.0 (see `LICENSE`), Copyright 2025 OpenAI

## Intentional deviations

- `SKILL.md` is new text by this repo. The local wrapper retains independent review and target selection, adds ranges, specs and project policy, and renders findings as readable Markdown. It no longer reproduces Codex's CLI, banners or strict priority parser. Restrictions are instructions unless enforced by the host. Address the selected or active checkout through the shared Checkout scope and `run_in_checkout.py` with absolute paths, keeping session cwd unchanged.

## Unmodified files

`references/rubric.md` is a byte-identical copy of the upstream rubric. `LICENSE` and `NOTICE` are copied from the Codex repository.
