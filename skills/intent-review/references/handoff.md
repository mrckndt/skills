# Handoff Contract (`--handoff`)

Machine contract for `intent-review review --handoff`. `fix-review` consumes it; humans read the normal Report instead.

## Output rules

- Print one JSON object to stdout (no prose, no fenced block, no trailing text). Put progress on stderr.
- Include every verified finding; the human Spotlight caps do not apply.
- Save no Report and never read `docs/reviews/`, `scratch/fix-review/`, or `tmp/fix-review/`.
- Never ask interactive questions; when no intent source states a goal, proceed with inferred goals and note it in `notes`.
- Schema version is `2`.

## Schema

```json
{
  "schema_version": 2,
  "target": "branch feat/example",
  "base": "0123456789abcdef0123456789abcdef01234567",
  "head": "89abcdef0123456789abcdef0123456789abcdef",
  "dirty": false,
  "intent": {
    "sources": ["docs/plans/example.md"],
    "goals": [
      {
        "id": "G1",
        "text": "Reject duplicate refunds for the same payment",
        "trust": "stated"
      }
    ],
    "out_of_scope": ["Refund UI changes"],
    "rules_and_limits": ["At most 1 DB query per refund check"],
    "checks": [
      {
        "text": "A second refund for the same payment returns 409",
        "trust": "stated",
        "status": "verified"
      }
    ]
  },
  "drift": {
    "goals": [
      {
        "goal_id": "G1",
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
  "notes": [],
  "decision": "Fix first"
}
```

## Field rules

- **`base`, `head`, `dirty`** - full commit SHAs as printed by `git rev-parse` (supports SHA-1 and SHA-256). Set `dirty: true` for staged or unstaged tracked changes, or non-ignored untracked files (`head` alone does not capture them).
- **`intent.goals[].id` & `drift.goals[].goal_id`** - stable, unique, non-empty IDs (`G1`, `G2`, ...) with an exact 1-to-1 link between `intent.goals[]` and `drift.goals[]`. For `trust` (`stated | inferred`) on goals and `intent.checks[]`, follow `review.md` Step 1.
- **`intent.rules_and_limits`** - list of `Rules and Scaling Limits` constraints loaded from the plan or OpenSpec change (`[]` when none).
- **`intent.checks[].status`** - `verified | unproven | failed`; each check carries `trust`: `stated | inferred` and optional `settled: true` (default `false`).
- **`drift.goals[].status`** - `met | partial | not_met`, with optional `settled: true` (default `false`).
- **`drift.unrequested_changes[].rating`** - `beneficial | neutral | harmful`, with optional `settled: true` (default `false`).
- **`settled` (optional boolean on `drift.goals[]`, `intent.checks[]`, `drift.unrequested_changes[]`)** - set `true` only when matching a caller-supplied human exception (never autonomously). Preserves factual `status`/`rating` while excluding the item from selection and its goal/check/UC Decision trigger (real test-failure and test-integrity rules still apply).
- **`drift.label`** - `Perfect alignment | Minor drift | Moderate drift | Significant drift | Major drift`.
- **`footprint[].category`** - one of the twelve review categories: `external_http_api`, `auth_permissions_trust`, `db_schema_writes`, `files_storage_subprocesses`, `deps_config_env`, `state_timers_concurrency`, `behavior_shifts`, `observability_diagnostics`, `error_handling_gaps`, `duplication_bypassed_helpers`, `complexity_control_flow`, `performance_scaling`.
- **`findings[]` enums** - lowercase: `severity` (`critical | high | medium | low`), `confidence` (`high | medium | low`), `category` (`correctness | security | performance | intent | test-integrity | docs`), `new_or_preexisting` (`new | pre-existing`). `location.symbol`, `start_line`, and `end_line` may be `null` for file-level findings.
- **`findings[].action`** (assigned at Reconcile by both topic and remedy; deduplicate before emitting):
  - `fix` - objective, non-user-visible `new` defect (`correctness`, `security`, `performance`, `test-integrity`, `docs`) whose minimal remedy stays inside stated intent and out-of-scope.
  - `ask` - touches product behavior, author intent, or access-policy ambiguity; OR the smallest honest remedy adds durable state, a schema change, background/retry/persistence machinery, a new subsystem, or otherwise extends the change beyond stated intent; OR a Critical/High `pre-existing` hazard on touched paths; OR an unrequired component whose recommended remedy is removal. When unclear or omitted, default to `ask`.
  - `ignore` - informational or other `pre-existing` findings outside change scope. Never mark `pre-existing` as `fix`.
- **`coverage.reviewed_paths`** - every changed file actually read and judged in this round. For ordinary scope accounting, lockfiles, generated files, and deleted files inspected via `--stat` and diff headers (`review.md` Step 2B) count as covered and are listed in `coverage.reviewed_paths`; any file edited, deleted, or reverted by a fixer round (even if resulting in an empty net branch diff) requires inspecting the fix diff / relevant changed entries and listing its path in `coverage.reviewed_paths`. Set `complete: true` only when every file in the requested scope (and every fix-round edited path on re-review) is covered.
- **`tests`** - `[]` when `--with-tests` was not passed; otherwise one entry per command with `result`: `pass | fail | not_run | environment_blocked`.
- **`notes`** - short strings for Verdict notes (for example: inferred intent, accepted exceptions applied at Reconcile, `"isolation degraded"` if nested subagents were unavailable, unverified `"tests pass"` claims).
- **`decision`** - `No blocking issues | Check before merging | Fix first`, computed by the Decision rules in `review.md` Step 5. Judges the change only; `pre-existing` `ask` items do not alter `decision`.

## Validation

Pipe serialized JSON through `python3 -m json.tool >/dev/null` (or `jq . >/dev/null`) before printing or consuming it.
