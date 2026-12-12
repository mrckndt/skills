# Handoff Contract (`--handoff`)

Machine contract for `intent-review review --handoff`. The fix loop consumes it; humans read the normal Report instead.

## Output rules

- Print exactly one JSON object to stdout. No prose, no fenced block, no trailing text. Put progress on stderr.
- Include every verified finding. The human Spotlight caps do not apply.
- Include intent, out-of-scope, checks, drift, unrequested changes, footprint deltas, coverage, tests and the decision.
- Do not include the ledger, a prior handoff, or anything from `docs/reviews/`.
- Save no Report. `--handoff` is a read-only mode.
- The schema version is `1`.

## Schema

```json
{
  "schema_version": 1,
  "round": 1,
  "target": "branch feat/example",
  "base": "abc1234",
  "head": "def5678",
  "intent": {
    "sources": ["docs/plans/example.md", "commit messages"],
    "goals": [
      {
        "id": "G1",
        "text": "Reject duplicate refunds for the same payment",
        "trust": "stated"
      }
    ],
    "out_of_scope": ["Refund UI changes"],
    "checks": [
      {
        "id": "C1",
        "text": "A second refund for the same payment returns 409",
        "status": "verified"
      }
    ]
  },
  "drift": {
    "goals": [
      {
        "goal_id": "G1",
        "status": "met",
        "evidence": "The refund path now checks the payment's existing refunds."
      }
    ],
    "unrequested_changes": [
      {
        "id": "src/refunds.ts:createRefund:adds-audit-event-every-refund",
        "text": "Adds an audit event for every refund attempt",
        "rating": "beneficial",
        "why": "Makes duplicate attempts observable.",
        "location": {
          "path": "src/refunds.ts",
          "symbol": "createRefund"
        }
      }
    ],
    "label": "Perfect alignment"
  },
  "footprint": [
    {
      "category": "db_schema_writes",
      "delta": "Reads existing refunds before writing a new one",
      "location": {
        "path": "src/refunds.ts",
        "symbol": "createRefund"
      }
    }
  ],
  "coverage": {
    "reviewed_paths": ["src/refunds.ts"],
    "reviewed_symbols": ["src/refunds.ts:createRefund"],
    "complete": true
  },
  "findings": [
    {
      "id": "src/refunds.ts:createRefund:correctness:missing-tenant-filter",
      "severity": "high",
      "confidence": "high",
      "category": "correctness",
      "action": "fix",
      "status": "open",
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
  "decision": "Fix first",
  "round_summary": {
    "critical": 0,
    "high": 1,
    "medium": 0,
    "low": 0,
    "fix": 1,
    "ask": 0,
    "ignore": 0,
    "pre_existing": 0
  }
}
```

## Field rules

**`round`** - starts at 1. The orchestrator increments it.

**`trust`** - `stated` only when the user or a user-named plan states the goal. Everything else is `inferred`. An inferred goal never licenses deleting tests, skipped assertions, or removed runtime or security guards.

**`intent.checks[].status`** - `verified`, `unproven` or `failed`.

**`drift.goals[].status`** - `met`, `partial` or `not_met`.

**`drift.unrequested_changes[].id`** - stable across rounds: `<path>:<symbol>:<slug>` (or `<path>::<slug>` when file-scoped), using lowercase words joined by hyphens, at most six words. Never use positional numbers like `U1` or array position.

**`drift.unrequested_changes[].rating`** - `beneficial`, `neutral` or `harmful`.

**`drift.unrequested_changes[].location`** - `{ "path": "<path>", "symbol": "<symbol or null>" }` naming the file and symbol so coverage checks can verify removal.

**`footprint[].category`** - one of the twelve review categories: `external_http_api`, `auth_permissions_trust`, `db_schema_writes`, `files_storage_subprocesses`, `deps_config_env`, `state_timers_concurrency`, `behavior_shifts`, `observability_diagnostics`, `error_handling_gaps`, `duplication_bypassed_helpers`, `complexity_control_flow`, `performance_scaling`.

**`findings[].action`**

- `fix` - a concrete, minimal remedy exists inside the intent and the out-of-scope boundary. This includes Low and Medium findings when the remedy is mechanical.
- `ask` - intent-sensitive, or the smallest honest remedy adds a new schema, durable state, background work, retries, persistence, a subsystem, removes a feature, or otherwise extends the change.
- `ignore` - informational, duplicate, or no action is needed.

When the action is unclear, use `ask`. Do not let a missing action mean "fix".

**`findings[].id`** - stable across rounds: `<path>:<symbol>:<category>:<claim-slug>`. The claim slug is lowercase words joined by hyphens, at most six words. Never use array position. If a script is available, a short hash of the location and claim is also valid.

**`findings[].status`** - the handoff emits `open`. The ledger owns `fixed`, `verified`, `regressed`, `ignored` and `needs_human`. `new` is derived from `first_seen_round`, never stored as a status.

**`new_or_preexisting`** - `new` or `pre-existing`.

**`coverage.reviewed_paths`** - every path the reviewer actually read in this round. `coverage.reviewed_symbols` lists the symbols it read as `path:symbol`. `coverage.complete` is true only when the reviewer covered every path in its requested scope. A finding may become `verified` only when its path and symbol appear in this coverage.

**`tests[].result`** - `pass`, `fail`, `not_run` or `environment_blocked`.

**`decision`** - `No blocking issues`, `Check before merging` or `Fix first`.

## Validation

The producer must be able to parse its own output. If a host can run a parser, pipe the serialized JSON to it; do not write `handoff.json`:

```bash
python3 -m json.tool >/dev/null
```

The fix loop also parses the handoff with a JSON parser and validates `schema_version` (`1`), every finding having `id`, `severity`, `confidence`, `category`, `action`, `status`, `new_or_preexisting`, `location`, `claim`, `trigger`, `what_can_go_wrong`, `how_to_check`, `fix` and `evidence`, every unrequested change having `id`, `text`, `rating`, `why` and `location`, and `coverage.reviewed_paths` and `coverage.reviewed_symbols` being present.
