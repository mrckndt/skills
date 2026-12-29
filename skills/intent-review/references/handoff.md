# Change handoff v3

Return a single JSON object, no fences, commentary, saved report or interactive questions. No reads of previous reviews, scratch or decisions files. Use the caller's frozen intent and explicitly supplied exceptions. Include all verified findings, without human presentation caps.

```json
{
  "schema_version": 3,
  "branch": "feat/export",
  "base": "0123456789abcdef0123456789abcdef01234567",
  "head": "89abcdef0123456789abcdef0123456789abcdef",
  "dirty": false,
  "sources": ["docs/plans/export.md"],
  "out_of_scope": ["Changing the export format"],
  "rules_and_limits": ["Keep export order"],
  "goals": [
    {"id":"G1","text":"Export all rows","trust":"stated","status":"partial","evidence":"Only the first page is exported."}
  ],
  "checks": [
    {"id":"C1","goal_id":"G1","text":"Export 101 rows","trust":"stated","status":"failed","evidence":"The page limit truncates row 101."}
  ],
  "unrequested_changes": [],
  "footprint": ["One database read per export, export.py (write_rows)"],
  "maintenance": [],
  "policy": {"status":"none","reasons":[]},
  "coverage": {"complete":true,"reviewed_paths":["export.py"]},
  "findings": [
    {
      "id":"F1","severity":"high","confidence":"high","category":"correctness",
      "origin":"new","action":"fix","path":"export.py","symbol":"write_rows",
      "claim":"The export stops at one page.","trigger":"More than 100 rows",
      "evidence":"write_rows never requests the next page.",
      "verify":"Export 101 rows and count data rows.","fix":"Follow the existing cursor to exhaustion."
    }
  ],
  "tests": [],
  "notes": [],
  "decision": "Fix first"
}
```

- All keys required. Use full commit IDs and the local branch name (target description for non-branch reports). `dirty` includes staged, unstaged and non-ignored untracked changes. Only clean, complete branch reviews can drive automated edits.
- Use unique IDs across goals, checks and findings. For OpenSpec, carry through the [qualified IDs](../../to-plan/references/openspec.md) from the Goal List, not task numbers or scenario titles alone. Preserve goal/check IDs, text, `stated | inferred` trust, sources and constraints across rounds. Source and constraint lists may reorder, not change. Goals: `met | partial | not_met`. Checks: `verified | failed | unproven | blocked`, with evidence or the specific gap. Every goal needs a check. If none was supplied, derive an observable check and mark it inferred. No trustworthy goal: report inferred intent and uncertainty. No invented confirmation.
- `unrequested_changes`: objects with `text`, `rating` (`beneficial | neutral | harmful`), `evidence`. `footprint`, `maintenance`, `notes` and constraint lists contain strings. Suppress findings covered by caller-confirmed accepted exceptions (never emit a `new` finding with `action: "ignore"`) and record each exception in `notes` without falsifying goal or check status. `tests`: objects with `command`, `result` (`pass | fail | not_run | environment_blocked`), `evidence`. Empty if no commands ran.
- Apply [policy.md](policy.md) to change **and remedies**. `required`: list reasons including rule/fallback, paths, impact and needed decision. Any finding with `action: "protected"` requires `policy.status: "required"` with its trigger in `policy.reasons`. `none`: no triggers, empty reasons. `unknown`: explain missing rules, no automation.
- `coverage.reviewed_paths`: unique repository-relative paths actually inspected, including both sides of renames. For ordinary generated, lock or deleted files, headers and relevant changed entries suffice. For every repair or cleanup inspect its actual diff, even deletions and full reverts. `complete` requires all branch and fix-round paths. Inspected callers or other context files tracked at the reviewed head may also be listed. Every finding must cite a reviewed path. Context is not permission to widen repairs. Coverage is not proof of a repair.
- Findings use lowercase reviewer categories, severity and confidence. Use `symbol: null` for file-level findings. Include confirmed requirement defects as `intent` findings citing their IDs. A verified omission of a stated requirement for this change has `origin: new` even in an unchanged handler. Include its inspected path in `coverage.reviewed_paths`.
- A gap alone never permits editing. If the requirement is only inferred, record the gap on its goal or check and note the scope question. Do not create a finding unless a defect can be verified independently of that assumption.
- **Action by remedy, most restrictive first:** `protected` for policy-sensitive remedies, `remove` for feature/component removal, `ask` for product judgment, additional state/schema/retries or unclear scope, `fix` only for objective minimal new defects within confirmed scope. For `pre-existing` critical/high findings use `protected`, `remove` or otherwise `ask`; all three require human direction. Use `ignore` for other pre-existing findings. Never turn uncertainty or missing access into a defect. Re-evaluate policy before editing regardless of action.
- `decision` follows review step 6. It is never merge approval. Report degraded isolation in `notes`. A caller must validate the object against the selected checkout before using it.
