# Field test execution

These rules keep user-facing tests realistic without touching the host or leaking credentials.

## Write scope and sandbox

Working files, reports and project state stay under the project root (`<checkout>` per Checkout scope): run directory, report, clean source copy, build outputs, redirected caches and sandbox state. Read refs and copy the pinned commit from `<checkout>`'s repository. Never modify the original working tree, user home, host configuration, system services or unrelated repositories. Disposable sandbox guest state and container-engine managed storage are the only exception: keep them run-scoped, list them in the manifest and remove them with the run.
- **Container first.** Run every case in a disposable Podman or Docker container when a runtime is available and the product fits one; use a disposable VM when the product needs a kernel, init system or device a container cannot provide. Give each run its own network, volume, labels and run id, record them in the cleanup manifest, pin images by digest (or tag plus digest), set CPU, memory and process limits, wait on readiness checks rather than sleeps, and capture logs before removal. Default the network to `none` or an internal network; do authorized pulls and builds before the run network closes, and open egress only through an authorized proxy when a case needs live access. Never mount the Podman or Docker socket into a sandbox.
- **Host exception.** Run on the host only when no runtime is available or the product cannot be represented in a container or VM, and record which reason applies. Redirect `HOME`, `TMPDIR`, config, cache, data and install prefixes into the run directory or another project-root path. If a case unavoidably writes outside the project root on the host, mark it `blocked`. Do not fall back to writing on the host.
- Container or VM guest state and container-engine managed storage are disposable sandbox internals. Mount no writable host path outside the project root, and never reuse or delete a pre-existing resource.
- Treat network endpoints, package registries (including image pulls and caches), proxies, DNS and remote services as dependencies: record each one in the Boundary map and the network condition in the case. Record any authorized external access, or use a local cache or mirror under the project root; state what network or cache access was used.
- Build and install from a clean copy of the pinned commit in the sandbox. Copy any supplied artifact into the sandbox and never run it from its original location. Follow the product's documented path and run the installed or packaged artifact through public entrypoints. Do not run the internal test harness as a substitute for installing and using the product.
- If the build or installation fails, record a Failed Case grounded in the documented build/install path, then mark every case that depends on that artifact `blocked`. A failure of the sandbox itself is an environment failure, not a product defect.

## Cleanup manifest

Before starting a sandbox or creating any resource, write a cleanup manifest in the run directory. List every resource the run will create: containers, pods, networks, volumes, images or image tags, temporary directories, sockets, processes, environment or secret files, and injected credentials. Record a baseline when needed so pre-existing resources are identifiable.

- Only remove resources created or claimed by this run. Never remove a pre-existing resource with a similar name.
- Clean up on pass, failure, budget exhaustion and interruption where the host allows. Reserve enough time and capacity for cleanup before starting long cases.
- Remove in reverse dependency order, then verify each resource is gone. Record leftover resources, cleanup failures and skipped cleanup in the report. Run directory evidence and reports stay.
- Treat cleanup itself as a case when removal is a Product Surface; verify the documented state is restored.

## Secrets and redaction

- Use synthetic credentials, keys, tokens and data by default. Use real credentials or external accounts only after explicit preflight authorization and within the recorded scope.
- Keep credentials in environment variables or project-root files, never in command lines, manifest fields or evidence. Redact secrets before writing commands, output, evidence, reports or manifests; record only credential type, location and a short non-secret prefix.
- Do not commit, print or copy secrets. Clean up injected credentials with the manifest. If a real credential may have leaked into output, stop exposing it, redact the artifact and report the incident; do not try to hide it.

## Evidence

Record each executed case in the run directory:

- case id, revision or artifact digest, Boundary map and sandbox details;
- steps or redacted commands, inputs and fixtures;
- exit status, key stdout/stderr, logs or files that prove the result, with paths or hashes;
- expected outcome, Expectation Source, actual outcome and verdict (`pass`, `fail`, `blocked`, `untested`);
- for failures: minimized reproduction, environment differences and triage result.

Capture the user-visible result, not internal function calls. An automated test run may be listed as supporting evidence for a case but does not replace a user-path case. Do not write a verdict without evidence; blocked and untested are legitimate verdicts. Before trusting an automated oracle, calibrate it per [techniques](techniques.md).

## Run record

After execution, write a typed run in `runs.json` in the run directory (prompt-maintained JSON):

```json
{"id": "R1", "head": "<full commit or artifact digest>", "scenarioRevision": "<plan revision>",
 "completion": "complete", "verdict": "inconclusive", "reason": "S4 could not reach the payment sandbox",
 "evidence": [{"id": "E1", "path": "evidence/S1-install.log", "sha256": "..."}],
 "observations": [
   {"scenario": "S1", "result": "pass", "live": true, "actual": "Exit 0, version 2.1.0 printed",
    "evidence": ["E1"], "standIns": [], "unproven": [], "attempted": []},
   {"scenario": "S4", "result": "untested", "live": false, "actual": "No sandbox credentials",
    "evidence": [], "standIns": ["contract twin for payments: leaves provider errors unproven"],
    "unproven": ["provider error handling"], "attempted": ["provider sandbox", "contract twin"],
    "missingCapability": "provider sandbox credentials", "reason": "Not authorized for this run"}
 ]}
```

- `completion`: `complete`, `interrupted` or `unknown`. `result`: `pass`, `fail` or `untested`; a `pass` or `fail` cites evidence IDs from this run. Case verdicts `blocked` and `untested` map to `result: untested`, `live: false`, with `attempted`, `reason` and, when something was missing, `missingCapability`.
- `standIns` name each fake, twin or substitute and what it leaves unproven; `unproven` lists claims the observation did not reach.
- A carried observation is `{"scenario": "S1", "carriedFrom": "R1"}`: its evidence stays on that run and is never restated as observed at the new revision (see the caller's repair rules for when carrying is allowed).
- **Verdict rules:** any `fail` observation, required or supplementary, makes the verdict `no-go`. `go` needs `completion: complete`, a non-empty scenario set and every required scenario passed with `live: true` and empty `unproven`. Otherwise the verdict is `inconclusive`. `no-surface` means the product offered nothing to exercise (not that access was lacking), and contradicts any executed or live observation or any `missingCapability` or `unproven` entry.

## Gaps

A **planned gap** applies solely to a required scenario that has no `observedBy`. A **post-run gap** is recorded only after a run at that head tried the safe alternatives, with the attempted alternatives, missing capability, reason and remedies. Only the person accepts a gap, as a decision on the report after the run, never mid-run and never by a verifier or proof reader. An accepted gap leaves the observation `untested` and the verdict `inconclusive` (or `no-go` if another observation failed), is disclosed as proceeding without live proof, never covers a failing observation, never turns a budget-omitted required case into `go` and never grants resource or persistent-effect consent.

## Triage and optional verification

For every non-pass result:

1. Rerun it. If the test setup was wrong, fix the case and rerun. Record plan changes.
2. If the environment is at fault, mark it `blocked` with the missing prerequisite.
3. If the product differs from the expected outcome and an Expectation Source exists, keep it as a Failed Case. Without an Expectation Source, report it as an exploratory question instead.
4. Minimize the reproduction while keeping it red. Remove steps until every remaining step is needed.

With `--verify-findings`, reproduce each independent candidate failure in a fresh-context verifier subagent. Give the verifier only:

- `<checkout>` (absolute checkout path) and the Checkout scope brief line, plus absolute artifact and run paths;
- the pinned artifact or rebuilt artifact path and digest, plus how to run it in a clean sandbox;
- the Boundary map and any authorization or environment constraints;
- the case fields, including Goal, Surface, Condition, Expectation Source and expected outcome;
- the minimal reproduction steps, inputs and the reported actual result.

Never include the original tester's reasoning, proposed cause or conclusions. Ask the verifier to reproduce independently, return one of `reproduced`, `not reproduced` or `blocked`, and supply its own commands, evidence and environment differences. It must not edit source or fix anything and follows the same write-scope, Boundary, redaction and cleanup rules. If candidates share sandbox state, run verifier subagents sequentially or against separate copies; do not assume independence simply because their code paths differ. A reproduced mismatch becomes a Confirmed Defect; a non-reproduction becomes Unconfirmed; blocked verification leaves the Failed Case with its blocked prerequisite.

Without `--verify-findings`, keep the result as a Failed Case. This skill does not diagnose or fix, so it never converts a Failed Case to a Confirmed Defect on its own. A caller may still diagnose an Unconfirmed case; reproduction then promotes it to Confirmed Defect.

## Proof read

For high-risk work (security, permissions, secrets, data loss or migration, irreversible actions, payments, public contracts or API, user-facing behavior, or caller-designated), once execution, triage and any verification are done, dispatch one fresh read-only proof-reader subagent before the report. Give it the plan, self-check, `scenarios.json`, `runs.json` and evidence paths, and the Checkout scope brief line; withhold the tester's reasoning. It runs nothing, edits nothing, repairs nothing, accepts no gap and calls no skill. It checks coverage against the floor, whether the evidence supports each observation and whether any claim exceeds what was observed, and returns `verdict` (`go`, `no-go`, `inconclusive`, `no-surface`), `coverage` (`complete` or `missing`) and `reason`. When its verdict differs from the run verdict, report both reasons and the verdict `no-go` if either verdict is `no-go`, otherwise `inconclusive`. No report claims `go` or a clean outcome when the proof verdict is not `go` or coverage is `missing` outside gaps the person accepted.

## Report

Write the report to `docs/reviews/YYYY-MM-DD-field-test-<slug>.md`. Never overwrite an existing report; append `-2`, `-3` and so on. Confirm `docs/reviews/` is git-ignored per Checkout scope; if it is not ignored, print the report in chat instead.

Include:

- **Outcome**: scope, tested revision and artifact digest, run verdict and reason, proof-read verdict and coverage when one ran, counts for pass, fail, blocked, untested, Failed Cases, Confirmed Defects, Unconfirmed and exploratory questions;
- **Artifact and provenance**: clean revision, build/install commands and digests, whether a supplied artifact was reproducible, and excluded uncommitted working-tree changes;
- **Coverage**: every in-scope Product Surface with cases, main Goals and Conditions, verdicts per observable surface, the plan self-check, and required cases left `untested` with reasons;
- **Sandbox**: container, VM or host exception with its reason, images and digests, network mode and limits;
- **Boundaries**: dependency-to-Boundary map and what each Boundary did not prove;
- **Findings**: Failed Cases and Confirmed Defects with Expectation Source, minimized reproduction, expected versus actual and evidence paths; separate Unconfirmed and exploratory questions;
- **Safety and cleanup**: authorization scope, resources removed or left, cleanup failures, residual secrets exposure if any;
- **Gaps**: planned and post-run gaps with attempted alternatives and remedies, for the person to accept or reject;
- **Residual risk**: untested planned items, unseen surfaces, blocked conditions and next checks.

Stop only when every planned case has a verdict or the supplied scope or budget is exhausted. Report remaining plan items as untested rather than omitting them.
