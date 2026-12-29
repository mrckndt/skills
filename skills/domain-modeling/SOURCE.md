# Source

Adapted from Matt Pocock's `domain-modeling`.

- Repository: https://github.com/mattpocock/skills
- Commit: `688f28b1fffc493a91d0d92f4a41ec1a8a853194`
- Path: `skills/engineering/domain-modeling`
- License: MIT (see `LICENSE`), Copyright (c) 2026 Matt Pocock

## Intentional deviations

- Reference the shared technical decision principles. The ADR criteria are unchanged.
- Read existing glossary and ADR files from the active `<checkout>` when already selected (otherwise the session checkout), select or create a task checkout through the `worktree` skill before the first glossary or ADR write (passing a known branch and edited doc inputs), use the `<checkout>` versions, and skip checkout selection when writing no docs. Address the checkout through the shared Checkout scope and `run_in_checkout.py` with absolute paths, keeping session cwd unchanged.

## Unmodified files

`ADR-FORMAT.md`, `GLOSSARY-FORMAT.md` and `LICENSE` are unchanged from the local import (`3d7fc0e`).
