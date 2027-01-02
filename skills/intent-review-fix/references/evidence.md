# Builder evidence v1

A compact record of what the builder ran at one commit, so a fresh reviewer can spot discrepancies and focus on gaps. It is unverified builder context, never proof.

```json
{
  "schema_version": 1,
  "head": "89abcdef0123456789abcdef0123456789abcdef",
  "commands": [
    {"command": "python3 -m unittest tests/test_export.py", "runs": 10, "passed": 9, "failed": 1,
     "exit_codes": [0, 1], "failure_excerpt": "AssertionError: 100 != 101"}
  ],
  "red_checks": [
    {"test": "test_export_101_rows", "break": "forced the page limit back to 100", "failure": "AssertionError: 100 != 101"},
    {"test": "test_empty_export", "reason": "The guarded branch did not exist before this change."}
  ],
  "gaps": ["No timing fixture for the ten-second export limit."],
  "addresses": ["G1", "C1"]
}
```

- `head`: the full commit the record describes, after the builder's commit.
- `commands`: one entry per command; repeated runs are summarized as run count, pass and fail tallies, distinct exit codes and, only when a run failed, a short `failure_excerpt`. No raw logs.
- `red_checks`: every test the change adds or edits, either with the `break` applied and the `failure` seen (see it fail), or with the `reason` none was possible.
- `gaps`: requirements or checks left unverified or blocked, with the missing prerequisite.
- `addresses`: the requirement, goal or check IDs the work accounts for.

Storage: `implement` writes `scratch/implement/<task>/<run>/evidence.json` under `<checkout>` (or `tmp/...` when `scratch/` is absent) after its commit, once the shared folder is confirmed git-ignored per Checkout scope, and reports the absolute path or the omission.

Use: `validate.py --evidence` checks the schema every round and, without `--previous`, that `head` equals the reviewed baseline head; it exits 4 on either failure. Paste the record inline in reviewer briefs, labelled baseline-only on later rounds; `intent-review` treats it as unverified context and the [reviewer focus](reviewer-focus.md) asks for missing see-it-fail results. A missing record is disclosed in the reviewer handoff `notes` and the run summary only.
