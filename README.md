# skills

A portable collection of engineering skills that follow the [Agent Skills specification](https://agentskills.io/specification).

## Workflows

Use any stage on its own or combine skills with plain prompts, plan mode or [OpenSpec](https://github.com/Fission-AI/OpenSpec).

- **Plan & align:** Start `brainstorming-with-docs` in the task checkout, or use plan mode, chat or `/opsx:explore`.
- **Write one plan:** `to-plan` produces `docs/plans/<slug>.md` with observable goals and linked acceptance checks, plus an optional `--html` view. Existing specs still work. OpenSpec remains native, without a second plan. Use `intent-review plan` for consequential design choices.
- **Build:** `implement` accepts requests, plans, specs, tickets and OpenSpec changes. It uses TDD unless you explicitly opt out, checks every requirement and commits only permitted, verified work. Opting out changes the order of work, not which tests are required.
- **Diagnose:** `diagnosing-bugs` starts with the reported symptom. Use the short path for obvious causes and the full investigation for hard bugs or performance regressions.
- **Review & understand:** `intent-review review` for intent drift, footprint, and where to focus your review; `explain-me` for a visual HTML walkthrough of code, changes, docs, plans or general concepts; `bug-review` for fast, report-only bug checks.
- **Repair:** `fix-review` validates a new or supplied v3 handoff from `intent-review`, confirms defects before editing and independently reviews the final revision. It runs one repair round by default, with a maximum of two.

`implement` and `fix-review` each run `simplify-code` once before final verification, unless you pass `--no-simplify`. Neither calls the other. `implement` simplifies only what it built; `fix-review` simplifies only its repairs, never the whole branch. No repairs means no cleanup. Use `simplify-code --report` for standalone advice without edits.

## Picking a workflow

- **Small fix:** reproduce the bug → write a failing regression test → fix the bug → rerun the test. Use `bug-review` if useful.
- **Feature:** `worktree <task>` → `brainstorming-with-docs` → `to-plan <task>` → `implement`. Keep the glossary, ADRs and plan in the same checkout. Optionally run `fix-review` once the changes are committed and the feature checkout is clean. Its final summary includes the independent review.
- **Consequential change:** add `intent-review plan` before building and a human-facing `intent-review review` on the final state. Check impact, rollback and required human decisions separately from correctness.
- **OpenSpec:** create the task checkout first, then `/opsx:propose` → `intent-review plan openspec/changes/<id>/` → `implement openspec/changes/<id>/` (or native `/opsx:apply`) → review and verify → `/opsx:archive` when ready. The [change is the plan](skills/to-plan/references/openspec.md). Scenarios define what to verify; tasks track what remains to do.

### Task worktrees

`to-plan` and `implement` run `worktree` before writing. Name the same task or branch to resume it, or pass `--in-place` to stay in the current checkout. If you already drafted a glossary or ADR in the wrong checkout, resolve where to continue before planning. Uncommitted edits won't follow you to a new worktree.

For example, `/to-plan export-history` and `/implement docs/plans/export-history.md` use the same checkout. You can also start with `/worktree export-history`. Unless the project specifies otherwise, this creates an ignored `.worktrees/export-history` directory on branch `feat/export-history`. If `.worktrees/` isn't ignored yet, it asks before adding it to your local Git exclude file.

Run tools and reviews in the selected checkout. Linked worktrees share Git metadata, but Git doesn't copy uncommitted files, installed dependencies or untracked skill folders into a new worktree. These skills never merge or remove worktrees automatically.

### Human review

Reviewers apply the [rules from the base revision](skills/intent-review/references/policy.md). Permission changes, irreversible data changes and breaking changes to public contracts require human review even when tests pass. By default, `fix-review` asks you to make judgment calls. With `--yolo`, it resolves ordinary trade-offs, reports and skips protected repairs and feature or component removals, and continues with independent work. Neither mode approves a merge.

### Calling skills

- Call skills as `/skills:<name>` in Claude Code, `/<name>` in Cursor and `@<name>` in OpenCode. Manual-only discovery depends on the host. Install the complete collection so relative references resolve.
- OpenSpec command names vary by host. Where your host exposes skills instead of `/opsx:*` commands, use `openspec-explore`, `openspec-propose`, `openspec-apply-change` and `openspec-archive-change`.
- `brainstorming` and `brainstorming-with-docs` are aliases for `grilling` and `grill-with-docs`, respectively.

## Install

The helpers use Git 2.30+ and Python 3.9+ (standard library only). `worktree` can also run with Git alone. `fix-review` requires Python and separate reviewer and fixer contexts. See [helper requirements](INSTALL.md#helper-requirements) for macOS, Homebrew, Debian, Ubuntu and NixOS. No third-party Python packages or Docker are required.

### Claude Code

Install the plugin in a Claude Code session. Its skills appear as `skills:<name>`:

```text
/plugin marketplace add mrckndt/skills
/plugin install skills@mrckndt-skills
```

Claude asks for the scope (user, project or local); project is recommended. The CLI equivalents set it directly: `claude plugin marketplace add mrckndt/skills` and `claude plugin install skills@mrckndt-skills --scope project`. The marketplace is registered once per user; with project or local scope the plugin is installed once per clone, and copying `enabledPlugins` into another repo does not install it.

### OpenCode and Cursor

Both hosts read the project's `.agents/skills` folder without a settings file. OpenCode can also load skills from a clone via `opencode.json`. See [installation options](INSTALL.md#choose-an-installation).

**Avoid name collisions.** Skills in `.agents/skills` have no namespace. Don't copy this collection and the full [mattpocock/skills](https://github.com/mattpocock/skills) suite into the same folder. Skills with matching names can overwrite one another.

To install or update, tell the agent:

```text
Fetch and follow instructions from https://raw.githubusercontent.com/mrckndt/skills/refs/heads/main/INSTALL.md
```

Updating a copy leaves skills that were removed upstream on disk. Review stale copies before approving their removal.

### Cursor plugin

In a `cursor-agent` session:

```text
/plugin marketplace add https://github.com/mrckndt/skills
/plugin
```

Install `skills` from the `/plugin` menu. The CLI equivalent of the first step is `cursor-agent plugin marketplace add https://github.com/mrckndt/skills`; update with `cursor-agent plugin marketplace update https://github.com/mrckndt/skills`.

## For maintainers

See [coding standards](CODING_STANDARDS.md) and [tests and workflow evaluations](tests/README.md).

### Releases

Bump `version` in `.claude-plugin/plugin.json` and `.cursor-plugin/plugin.json` together. On `main`, [GitHub Actions](.github/workflows/release.yml) and [Forgejo Actions](.forgejo/workflows/release.yml) each run the tests on their own forge, then publish `vX.Y.Z` at the tested commit. GitHub generates release notes; Forgejo lists commits since the previous version. Edits that leave the version unchanged don't publish.

To retry, run **Actions → Tag and release** on `main`. An existing release is left alone, and a tag pointing to a different commit stops publication. Both workflows use the repository's built-in token. Forgejo needs Actions enabled and a Linux runner labeled `docker` with Node.js, Git 2.30+, Python 3.9+, Bash, `curl` and `jq`.

## Credits

[mattpocock/skills](https://github.com/mattpocock/skills) and [openai/codex](https://github.com/openai/codex).
