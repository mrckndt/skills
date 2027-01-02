# Decision ledger v1

`<run-dir>/ledger.json` keeps the person's settled decisions for one run and branch. Copy a caller-supplied `--ledger` file there unchanged, never edit the caller's file, and append each human answer to an `ask` item or outgrowth decision as a new entry.

```json
{
  "schema_version": 1,
  "entries": [
    {
      "id": "D1",
      "decision": "declined",
      "reason": "Keep the 100-row page size for this release.",
      "source": "person, answer to round 0 ask F2",
      "claim": "The export stops at one page.",
      "scope": {"paths": ["export.py"], "symbols": ["write_rows"]},
      "head": "89abcdef0123456789abcdef0123456789abcdef"
    }
  ]
}
```

- `id`: unique in the ledger. Never reuse a finding ID as the match key; a fresh reviewer numbers its findings anew.
- `decision`:
  - `declined`: the person declined this finding or remedy.
  - `accepted_exception`: the person accepted this behavior or risk. When the person keeps the current design after an outgrowth decision, `claim` names the accepted size and machinery.
  - `human_direction`: an explicit scope or remedy instruction, such as a smaller step or simpler design.
- `reason`, `source`: the person's reason and where the decision was given.
- `claim`: the exact agreed issue or instruction, usually the finding's claim at decision time.
- `scope.paths`: repository paths the decision covers; `scope.symbols` narrows it when present.
- `head`: full commit reviewed when the decision was made. It is provenance only and is never compared with `HEAD`.

Transport: give `declined` and `accepted_exception` entries to the fresh reviewer as `Accepted exceptions` (reason, scope and claim) and `human_direction` entries with the human instructions, in reviewer and fixer briefs. An exception covers only its exact claim; a materially different defect in the same scope stays reviewable, and a direction never hides an unrelated defect. Paste entries inline; never ask the reviewer to read the file or list it in `coverage.reviewed_paths`.

`validate.py --ledger` checks this shape and that every `head` is a known commit. It changes no route and exits 4 when the ledger is unusable.
