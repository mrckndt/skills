# Handoff Contract (`--handoff`)

Machine contract for `intent-review review --handoff`. `fix-review` consumes it; humans read the normal Report instead.

## Output rules

- Print one JSON object to stdout (no prose, no fenced block, no trailing text). Put progress on stderr.
- Include every verified finding; the human Spotlight caps do not apply.
- Save no Report and never read `docs/reviews/`, `scratch/fix-review/`, or `tmp/fix-review/`.
- Schema version is `1`.

## Schema

```json
{
  "schema_version": 1,
  "target": "branch feat/example",
  "base": "abc1234",
  "head": "def5678",
  "intent": {
    "sources": ["docs/plans/example.md"],
    "goals": [
      {
        "text": "Reject duplicate refunds for the same payment",
        "trust": "stated"
      }
    ],
    "out_of_scope": ["Refund UI changes"],
    "checks": [
      {
        "text": "A second refund for the same payment returns 409",
        "status": "verified"
      }
    ]
  },
  "drift": {
    "goals": [
      {
        "goal": "Reject duplicate refunds for the same payment",
        "status": "met",
        "evidence": "The refund path checks existing refunds for the payment."
      }
    ],
    "unrequested_changes": [
      {
        "text": "Adds an audit event for every refund attempt",
        "rating": "beneficial",
        "why": "Makes duplicate attempts observable.",
        "location": { "path": "src/refunds.ts", "symbol": "createRefund" }
      }
    ],
    "label": "Perfect alignment"
  },
  "footprint": [
    {
      "category": "db_schema_writes",
      "delta": "Reads existing refunds before writing a new one",
      "location": { "path": "src/refunds.ts", "symbol": "createRefund" }
    }
  ],
  "coverage": {
    "reviewed_paths": ["src/refunds.ts"],
    "complete": true
  },
  "findings": [
    {
      "severity": "high",
      "confidence": "high",
      "category": "correctness",
      "action": "fix",
      "new_or_preexisting": "new",
      "location": {
        "path": "src/refunds.ts",
        "symbol": "createRefund",
        "start_line": 42,
        "end_line": 58
      },
      "claim": "The duplicate check reads refunds without a tenant filter, so one tenant can block another tenant's refund.",
      "trigger": "Tenant A refunds payment p1, then Tenant B refunds the same payment id.",
      "what_can_go_wrong": "One tenant's history changes another tenant's result.",
      "how_to_check": "Create the same payment id in two tenants and refund it in both.",
      "fix": "Scope the duplicate lookup to the caller's tenant.",
      "evidence": [
        "src/refunds.ts (createRefund) reads refunds by payment id only."
      ]
    }
  ],
  "tests": [
    {
      "command": "pnpm test refunds",
      "result": "pass",
      "notes": "Focused suite."
    }
  ],
  "decision": "Fix first"
}
```

## Field rules

- **`trust`** - `stated` only when the user or a user-named plan states the goal; otherwise `inferred`. An inferred goal never licenses deleting tests, weakening assertions, or removing guards.
- **`intent.checks[].status`** - `verified | unproven | failed`.
- **`drift.goals[].status`** - `met | partial | not_met`.
- **`drift.unrequested_changes[].rating`** - `beneficial | neutral | harmful`.
- **`footprint[].category`** - one of the twelve review categories: `external_http_api`, `auth_permissions_trust`, `db_schema_writes`, `files_storage_subprocesses`, `deps_config_env`, `state_timers_concurrency`, `behavior_shifts`, `observability_diagnostics`, `error_handling_gaps`, `duplication_bypassed_helpers`, `complexity_control_flow`, `performance_scaling`.
- **`findings[].action`** (classify by both topic and remedy):
  - `fix` - objective, non-user-visible defect (`new` only) whose minimal remedy stays inside stated intent and out-of-scope (correctness, error handling, security, performance).
  - `ask` - touches product behavior, author intent, or access-policy ambiguity; OR the smallest honest remedy adds durable state, a schema change, background/retry/persistence machinery, a new subsystem, or otherwise extends the change beyond stated intent; OR an unrequired component whose recommended remedy is removal. When unclear or omitted, default to `ask`.
  - `ignore` - informational, duplicate, or `pre-existing` outside change scope. Never mark `pre-existing` as `fix` (use `ask` only for Critical/High pre-existing hazards on touched paths).
- **`new_or_preexisting`** - `new | pre-existing`.
- **`coverage.reviewed_paths`** - every changed file the reviewer actually read and judged in this round. Set `complete: true` only when every file in the requested scope was read.
- **`tests[].result`** - `pass | fail | not_run | environment_blocked`.
- **`decision`** - `No blocking issues | Check before merging | Fix first`.

## Validation

Pipe serialized JSON through `python3 -m json.tool >/dev/null` (or `jq . >/dev/null`) before printing or consuming it.
