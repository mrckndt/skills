---
name: bug-review
description: "Review code changes for bugs with the OpenAI Codex /review rubric, run in a fresh-context subagent. Targets: uncommitted changes, a base branch, a commit, a range, or custom instructions; an optional spec or plan gives the author's intent. Report only. Use when the user asks for a bug review, a Codex-style review, or a correctness check of a diff."
argument-hint: "[--uncommitted | --base <branch> | --commit <sha> [--title <title>] | --range <A..B> | <instructions>] [--spec <path>]"
disable-model-invocation: true
---

# Bug Review

Input: `$ARGUMENTS`

Read `Input` above if substituted; otherwise take the text after `bug-review` in the user message. `<skill-dir>` is the absolute path of the directory of this loaded `SKILL.md`.

This skill reproduces OpenAI Codex `/review` and `codex exec review`: the same rubric (`<skill-dir>/references/rubric.md`, unchanged), target options, prompts, reviewer restrictions, output parsing and rendering. Everything that differs from Codex is listed under "Differences from Codex" at the end.

All quoted text below (fenced blocks and quoted sentences) is used character for character; only the `{{...}}` values are filled in.

## 1. Pick the target

Stop with git's error if the working directory is not in a git repository.

Read the options in `Input` (same as `codex exec review`; at most one target):

- `--uncommitted`: uncommitted changes.
- `--base <branch>`: base branch.
- `--commit <sha>`, optionally with `--title <title>`: that commit (`<sha>` used as given).
- `--range <A..B>` or `--range <A...B>`: range (Difference 1).
- `--spec <path>`: spec or plan (Difference 3). Combines with any target.
- Any remaining text, trimmed: custom instructions. Custom text together with a target option is an error.

If two targets are given, stop and say so. If no target and no custom text is given, ask the user to "Select a review preset":

1. Review against a base branch (PR Style): then ask for the branch (list local branches; show "Current branch: <name>").
2. Review uncommitted changes
3. Review a commit: then ask for the commit (list recent commits by subject line); use its full SHA (`git rev-parse <commit>`) and its subject line as the title.
4. Custom review instructions: then ask for the text. If the answer is empty, stop without reviewing.
5. Review a range (Difference 1): then ask for `A..B`.

## 2. Build the review prompt

**Uncommitted:**

```text
Review the current code changes (staged, unstaged, and untracked files) and provide prioritized findings.
```

**Base branch.** If `HEAD` or the branch doesn't resolve (`git rev-parse --verify`), use the backup prompt. Otherwise:

- `<ref>` is the branch, unless `git rev-parse --abbrev-ref --symbolic-full-name <branch>@{upstream}` names an upstream and `git rev-list --left-right --count <branch>...<upstream>` gives a right-hand count above 0; then `<ref>` is the upstream.
- `{{merge_base_sha}}` is the output of `git merge-base HEAD <ref>`. If that command fails, stop and show its error.

```text
Review the code changes against the base branch '{{base_branch}}'. The merge base commit for this comparison is {{merge_base_sha}}. Run `git diff {{merge_base_sha}}` to inspect the changes relative to {{base_branch}}. Provide prioritized, actionable findings.
```

Backup:

```text
Review the code changes against the base branch '{{branch}}'. Start by finding the merge diff between the current branch and {{branch}}'s upstream e.g. (`git merge-base HEAD "$(git rev-parse --abbrev-ref "{{branch}}@{upstream}")"`), then run `git diff` against that SHA to see what changes we would merge into the {{branch}} branch. Provide prioritized, actionable findings.
```

**Commit** with a title:

```text
Review the code changes introduced by commit {{sha}} ("{{title}}"). Provide prioritized, actionable findings.
```

Without a title:

```text
Review the code changes introduced by commit {{sha}}. Provide prioritized, actionable findings.
```

**Custom:** the trimmed text. If it is empty, stop with `Review prompt cannot be empty`.

**Range:** see Difference 1.

Do not paste the diff into the prompt; the reviewer runs git itself.

## 3. Run the reviewer

The hint `{{hint}}` is `current changes`, `changes against '<branch>'`, `commit <first 7 chars of sha>: <title>` (or `commit <first 7 chars of sha>` without a title), or the custom text.

Print ``` `>> Code review started: {{hint}} <<` ``` as an inline code span (backticks included), so markdown does not turn the leading `>>` into a nested blockquote.

Start one subagent with a fresh context. Its prompt, in this order, as separate paragraphs:

1. "Your instructions for this task are in `<skill-dir>/references/rubric.md`. Read the whole file first and follow it as your system instructions."
2. "Do not search the web, do not start subagents, and do not ask the user anything."
3. The Difference 2 sentence (rule files), and the Difference 3 sentence if `--spec` was given.
4. The review prompt from step 2.

Wait for it to finish.

## 4. Parse and print the result

The reviewer answers in the rubric's JSON. A valid result is a JSON object with all of `findings` (array), `overall_correctness` (string), `overall_explanation` (string), `overall_confidence_score` (number), where every finding has `title` (string), `body` (string), `confidence_score` (number), `priority` (integer, not null), and `code_location` with `absolute_file_path` (string) and `line_range.start` and `line_range.end` (integers). Check it with a JSON parser (for example `python3 -c 'import json,sys; json.load(sys.stdin)'` or `jq`), not by eye. Parse the reviewer's final message:

1. As a valid result.
2. Failing that, the text from the first `{` to the last `}` as a valid result.
3. Failing that, treat the whole message as `overall_explanation` with no findings.

Print ``` `<< Code review finished >>` ``` as an inline code span, then the review text, inside one fenced `text` block:

- `overall_explanation`, trimmed, if not empty.
- If there are findings: (after a blank line, if an explanation was printed) the header `Full review comments:` (more than one finding) or `Review comment:` (one), then for each finding a blank line, the line `- <title> — <absolute_file_path>:<start>-<end>`, and each line of `body` indented two spaces.
- If both are empty: `Reviewer failed to output a response.`

If the subagent failed or was interrupted, print ``` `<< Code review finished >>` ``` as an inline code span, then `Review was interrupted. Please re-run /bug-review and wait for it to complete.`

`overall_correctness` and the confidence scores are not printed (Codex does not show them either). Do not fix anything; the user picks which findings to resolve.

## Differences from Codex

Additions:

1. **Range `--range <A..B>` / `--range <A...B>`.** Three-dot semantics: the changes on B since it split from A. `{{from}}` is A, `{{to}}` is B, `{{merge_base_sha}}` is `git merge-base <A> <B>`; if either side doesn't resolve or the merge base fails, stop and show the error. Hint: `changes in '<B>' against '<A>'`. Prompt:

   ```text
   Review the code changes in '{{to}}' against '{{from}}'. The merge base commit for this comparison is {{merge_base_sha}}. Run `git diff {{merge_base_sha}} {{to}}` to inspect the changes. Provide prioritized, actionable findings.
   ```

   If B does not resolve to the same commit as `HEAD`, add this as a new paragraph:

   ```text
   Read files as of {{to}} with `git show {{to}}:<path>`, not from the working tree.
   ```

2. **Rule files.** Add to the reviewer prompt: "Rule files: in a directory without `AGENTS.override.md` or `AGENTS.md`, use `CLAUDE.md` as the configured fallback filename. Rules in `.cursor/rules/` are project instructions too; apply each one only to the files its own scope covers." This fills in the rubric's "configured fallback filenames" for hosts other than Codex.
3. **Spec or plan `--spec <path>`.** Add to the reviewer prompt: "The intended behavior is described in `<path>` (for an OpenSpec change folder: `proposal.md`, `design.md` and `specs/`); read it to judge the author's intent. Behavior that contradicts it counts as a bug; do not report requirements that are missing or extra."

Necessary on hosts other than Codex:

- The rubric is read by a subagent as its instructions; Codex sets it as the reviewer's system prompt.
- The reviewer restrictions are prompt text; Codex enforces them in configuration (web search and collaboration tools disabled, approval policy "never", also goals and cached web search turned off). Codex also streams the reviewer's intermediate activity; here only the final result is shown.
- Branch and commit are asked for in plain text instead of an interactive picker.
- The interrupt message names `/bug-review` instead of `/review`.
- The rendered review is put in a fenced `text` block so chat markdown doesn't reformat it.
- Not ported: the `review_model` setting and reading custom instructions from stdin (`-`).
