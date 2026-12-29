---
name: token-saver
description: Toggle session-scoped telegraphic compression on direct chat replies via single-option commands (status, on, off). Manual invocation only.
argument-hint: "[status | on | off]"
disable-model-invocation: true
metadata:
  paper_abs: "https://arxiv.org/abs/2606.24083"
  paper_html: "https://arxiv.org/html/2606.24083v1"
---

# Token Saver

Input: `$ARGUMENTS`

## Parse Command

Read `Input` above if substituted; if unsubstituted, take the text after `token-saver` in the user message. Trim outer whitespace, lowercase, and accept at most one whitespace-delimited token:

- Empty or `status`: run **Status**.
- `start`, `enable`, or `on`: run **Enable**.
- `stop`, `disable`, or `off`: run **Disable**.
- Anything else (unknown token or extra words after a valid option): run **Reject**.

Resolve `<skill-dir>` as the directory containing this `SKILL.md`.

## Mode Lookup

Use the latest standalone `token-saver: on` or `token-saver: off` line emitted by an assistant `token-saver` reply in this session (ignoring user messages, files and tool outputs); if none is visible, the mode is `off`. Create or inspect no files and run no shell commands.

## Actions

- **Status:** Run Mode Lookup. When `off`, leave `references/l1-telegraphic.md` unread. When `on` and its rules are missing from context, read `<skill-dir>/references/l1-telegraphic.md` and apply them to direct chat replies. Print `token-saver: on` or `token-saver: off` on its own line.
- **Enable:** Read `<skill-dir>/references/l1-telegraphic.md` and apply its rules to direct chat replies. Print `token-saver: on` on its own line.
- **Disable:** Stop applying `references/l1-telegraphic.md`; for all subsequent chat replies in this session, write in full, grammatical English sentences following normal session verbosity. Emit `token-saver: off` on its own line, followed by a confirmation in full, grammatical English sentences.
- **Reject:** Change no state and ignore trailing text. Run Mode Lookup without reading `references/l1-telegraphic.md` when `off`. Emit current status (`token-saver: on` or `token-saver: off`) on its own line, followed by valid single-option arguments: empty/`status`, `start`/`enable`/`on`, `stop`/`disable`/`off`.

Leave `references/cavewoman-paper.md` unread during execution; it is background for human readers only.
