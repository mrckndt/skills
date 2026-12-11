# Fix Loop

The main agent is the orchestrator. Review and fix run in fresh subagents. The ledger is the only shared memory. The reviewer never sees it.

## Paths

Use `scratch/fix-review/<slug>/` when `scratch/` exists, otherwise `tmp/fix-review/<slug>/`. Create it lazily.

- `handoff-<n>.json` - the review output for round `n`
- `ledger.json` - the state across rounds

`max_rounds` defaults to 2. Values above 3 are clamped to 3. Never use `docs/reviews/`; it is for human Reports and is never read by a later review.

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

### Coverage rule

A fixed finding does not become verified because the next review is silent. It becomes verified only when the new handoff shows the finding's file in coverage and the finding is absent. If the file is not covered, it stays `open` or `fixed`. If it is reported again, it becomes `regressed`.

## Round

1. **Review.** Spawn a fresh reviewer subagent. Give it the target, the base and the playbook. It returns handoff JSON only.
2. **Load or initialize.** On round 1, create the ledger from the handoff. On later rounds, compare by stable ID.
3. **Select.** Balanced: all Critical/High, all `action: fix`, goal gaps, harmful unrequested changes and failed checks. Unattended: also `action: ask` when the remedy is local and reversible.
4. **Fix.** Spawn a fixer subagent with the selected findings, intent, out-of-scope, footprint and the ledger history for those findings. The fixer commits on the current branch. No push.
5. **Re-review.** Spawn a fresh reviewer subagent on the fix diff plus every file named by a selected finding and its sibling sites. It must not read the ledger, the prior handoff or `docs/reviews/`.
6. **Compare.** Update the ledger. Mark new IDs, verified IDs and regressed IDs. Record the test evidence.
7. **Card and stop.** Print the card. Stop or continue by the rules below.

## Reviewer prompt

```text
Role: independent reviewer. Read-only: change no files, git state or branches.
Target: <target, base and head>
Scope: the fix diff, plus these files and their sibling sites: <paths>
Do not read scratch/fix-review, docs/reviews, or any prior handoff.
Follow the intent-review review playbook and emit the handoff contract as one JSON object on stdout.
Progress goes to stderr. No prose, no fenced block.
```

Give the reviewer `<skill-dir>/../intent-review/references/review.md` and `<skill-dir>/../intent-review/references/handoff.md`, where `<skill-dir>` is this skill's directory. If the host cannot pass files, give it their contents.

## Fixer prompt

```text
Role: fixer. Fix the selected findings on the current branch. Do not push, merge or rewrite history.
Findings: <ids, claims, evidence, actions>
Intent: <goals, trust, out-of-scope, checks>
Footprint: <non-empty deltas>
For each finding: state the invariant, enumerate every sibling site in the changed area, and close the class in one round with the smallest correction or one shared boundary.
Use removal-first. Do not add state, fallbacks, retries or a subsystem for a symptom.
Do not touch out-of-scope or remove a feature. Do not change auth, permissions, data, dependencies or configuration.
Run focused verification for the changed area. Do not run the full repository suite.
Commit only the fix round's changes, with a clear message. Do not commit unrelated work. Report fixed IDs, changed files, tests and anything blocked.
```

The fixer sees only the selected findings and the intent contract. It does not see the reviewer's reasoning or the full prior handoff.

## Round card

```text
Round 2/3 · 3 open · 2 verified · 1 new
Next: continue | stop | ask
Ask: 1 finding needs your decision
Tests: pnpm test refunds (pass)
Ledger: scratch/fix-review/feat-example/ledger.json
```

The human reads the card, not the ledger.

## Stop conditions

- No Critical/High and no `action: fix` findings remain.
- The fixer produced no changes in a round, after one retry while rounds remain.
- The round cap is reached. Park with the remaining findings.
- The same finding set appears twice with no progress.
- Balanced mode has `ask` findings left. Park for the human.
- Unattended mode has only `ask` findings that are not local and reversible. Park with `needs_human`.

Never auto-approve, lower severity or drop a finding. A clean round is not a merge approval.

## Modes

**Balanced** is the default. It fixes mechanical findings and pauses on `ask`.

**Unattended** is `--auto`; `--yolo` is an alias. It attempts `ask` findings only when the remedy is local and reversible. It leaves the hard ones as `needs_human`. It never pushes, opens a PR, merges, removes a feature, or changes auth, permissions, data, dependencies or configuration. The human returns to a diff and a card.
