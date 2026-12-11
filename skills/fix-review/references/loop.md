# Fix Loop

The main agent is the orchestrator. Review and fix run in fresh subagents. The ledger is the only shared memory. The reviewer never sees it.

## Paths

Use `scratch/fix-review/<slug>/` when `scratch/` exists, otherwise `tmp/fix-review/<slug>/`. Create it lazily.

Before the first write, add that directory to the target repo's local exclude with `git rev-parse --git-path info/exclude`. Never stage it, and never use `docs/reviews/`; that directory is for human Reports and is never read by a later review.

- `handoff-<n>.json` - the review output for round `n`
- `ledger.json` - the state across rounds

`max_rounds` defaults to 2. Values above 3 are clamped to 3.

## Ledger

```json
{
  "schema_version": 1,
  "slug": "feat-example",
  "target": "branch feat/example",
  "base": "abc1234",
  "head": "def5678",
  "round": 2,
  "max_rounds": 2,
  "mode": "balanced",
  "intent_items": {
    "G1": {
      "kind": "goal",
      "status": "open",
      "first_seen_round": 1,
      "last_seen_round": 1,
      "covered_by_round": null,
      "note": "Partial: duplicate check added but tenant scope missing."
    },
    "C1": {
      "kind": "check",
      "status": "open",
      "first_seen_round": 1,
      "last_seen_round": 1,
      "covered_by_round": null,
      "note": "Unproven: no negative test yet."
    },
    "U1": {
      "kind": "unrequested_change",
      "status": "open",
      "first_seen_round": 1,
      "last_seen_round": 1,
      "covered_by_round": null,
      "note": "Harmful: removes the existing audit guard."
    }
  },
  "findings": {
    "src/refunds.ts:createRefund:correctness:missing-tenant-filter": {
      "severity": "high",
      "action": "fix",
      "status": "verified",
      "first_seen_round": 1,
      "last_seen_round": 1,
      "covered_by_round": 2,
      "needs_human": false,
      "note": ""
    }
  },
  "history": [
    {
      "round": 1,
      "handoff": "handoff-1.json",
      "fixed_ids": ["src/refunds.ts:createRefund:correctness:missing-tenant-filter"],
      "asked_ids": [],
      "new_ids": ["src/refunds.ts:createRefund:correctness:missing-tenant-filter"],
      "verified_ids": [],
      "fixed_intent_ids": ["G1", "C1"],
      "verified_intent_ids": [],
      "coverage": {
        "reviewed_paths": ["src/refunds.ts"],
        "reviewed_symbols": ["src/refunds.ts:createRefund"]
      },
      "tests": ["pnpm test refunds: pass"]
    }
  ],
  "last_decision": "Fix first",
  "next_action": "continue"
}
```

### Statuses

- `open` - known, not fixed.
- `fixed` - a fix was applied, not yet verified.
- `verified` - a later review covered the finding's file and no longer reports it.
- `needs_human` - an `ask` finding, or an unattended attempt that needs review.
- `regressed` - a verified or fixed finding is reported again.
- `ignored` - explicitly declined by the user.

`new` is not a status. A finding is new when `first_seen_round == round`.

### Intent item statuses

Goals, plan checks and unrequested changes use the same status words as findings:

- `open` - a partial or unmet goal, an unproven or failed check, or a harmful unrequested change.
- `fixed` - the fixer addressed it, not yet verified.
- `verified` - the next handoff marks the goal met, the check verified, or the unrequested change resolved or removed.
- `needs_human` - an intent decision, or an unattended attempt that needs review.
- `ignored` - the user explicitly accepted or declined it.

A goal ID comes from `intent.goals[].id`, a check ID from `intent.checks[].id`, and an unrequested-change ID from `drift.unrequested_changes[].id`.

On round 1, a met goal or verified check starts as `verified`; a partial or unmet goal, unproven or failed check, and harmful unrequested change start as `open`; a beneficial or neutral unrequested change starts as `ignored`.

### Coverage rule

A fixed finding does not become verified because the next review is silent. It becomes verified only when `handoff.coverage.reviewed_paths` contains the finding's path, `handoff.coverage.reviewed_symbols` contains `path:symbol` when the finding has a symbol, and the finding is absent. If the location is not covered, it stays `open` or `fixed`. If it is reported again, it becomes `regressed`.

A goal, check or unrequested change becomes verified only when the new handoff marks it met, verified or resolved, or the user explicitly approves it. A partial goal, unproven or failed check, or harmful unrequested change does not clear because the next review is silent.

## Round

1. **Review.** Spawn a fresh reviewer subagent. Give it the target, the base and the playbook. It returns handoff JSON only, including coverage.
2. **Load or initialize.** On round 1, create the ledger from the handoff: every finding and every goal, check and unrequested change. On later rounds, compare by stable ID.
3. **Select.** Balanced: all Critical/High, all `action: fix`, partial or unmet goals, harmful unrequested changes and unproven or failed checks. Unattended: also `action: ask` when the remedy is local and reversible.
4. **Fix.** Spawn a fixer subagent with the selected findings, intent items, intent contract, out-of-scope, footprint and the relevant ledger history. The fixer commits on the current branch. No push and no staging of the ledger.
5. **Re-review.** Spawn a fresh reviewer subagent on the fix diff plus every file named by a selected finding or intent item and its sibling sites. It must not read the ledger, the prior handoff or `docs/reviews/`.
6. **Compare.** Update the ledger from the new coverage and drift. Mark new IDs, verified IDs, verified intent IDs and regressed IDs. Record the test evidence.
7. **Card and stop.** Print the card. Stop or continue by the rules below.

## Reviewer prompt

```text
Role: independent reviewer. Read-only: change no files, git state or branches.
Target: <target, base and head>
Scope: the fix diff, plus these files and their sibling sites: <paths>
Do not read scratch/fix-review, docs/reviews, or any prior handoff.
Follow the intent-review review playbook and emit the handoff contract as one JSON object on stdout.
List every path and symbol you actually read in coverage.reviewed_paths and coverage.reviewed_symbols.
Progress goes to stderr. No prose, no fenced block.
```

Give the reviewer `<skill-dir>/../intent-review/references/review.md` and `<skill-dir>/../intent-review/references/handoff.md`, where `<skill-dir>` is this skill's directory. If the host cannot pass files, give it their contents.

## Fixer prompt

```text
Role: fixer. Fix the selected findings on the current branch. Do not push, merge or rewrite history.
Findings: <ids, claims, evidence, actions>
Intent items: <goal, check and unrequested-change IDs and statuses>
Intent: <goals, trust, out-of-scope, checks>
Footprint: <non-empty deltas>
For each finding: state the invariant, enumerate every sibling site in the changed area, and close the class in one round with the smallest correction or one shared boundary.
Use removal-first. Do not add state, fallbacks, retries or a subsystem for a symptom.
Do not touch out-of-scope or remove a feature. Do not change auth, permissions, data, dependencies or configuration.
Run focused verification for the changed area. Do not run the full repository suite.
Commit only the fix round's changes, with a clear message. Do not commit unrelated work or the ledger and handoff files. Report fixed IDs, changed files, tests and anything blocked.
```

The fixer sees only the selected findings, the selected intent items and the intent contract. It does not see the reviewer's reasoning or the full prior handoff.

## Round card

```text
Round 2/3 · 3 findings open · 2 verified · 1 new
Intent: 1 goal open · 1 check open · 1 UC open
Next: continue | stop | ask
Ask: 1 finding needs your decision
Tests: pnpm test refunds (pass)
Ledger: scratch/fix-review/feat-example/ledger.json
```

The human reads the card, not the ledger.

## Stop conditions

- No Critical/High and no `action: fix` findings remain, and no open partial goal, unproven or failed check, or harmful unrequested change remains.
- The fixer produced no changes in a round, after one retry while rounds remain.
- The round cap is reached. Park with the remaining findings and intent items.
- The same finding or intent-item set appears twice with no progress.
- Balanced mode has `ask` findings or `needs_human` intent items left. Park for the human.
- Unattended mode has only `ask` findings or intent items that are not local and reversible. Park with `needs_human`.

Never auto-approve, lower severity or drop a finding. A clean round is not a merge approval.

## Modes

**Balanced** is the default. It fixes mechanical findings and pauses on `ask`.

**Unattended** is `--auto`; `--yolo` is an alias. It attempts `ask` findings only when the remedy is local and reversible. It leaves the hard ones as `needs_human`. It never pushes, opens a PR, merges, removes a feature, or changes auth, permissions, data, dependencies or configuration. The human returns to a diff and a card.
