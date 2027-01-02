# Field test planning

Use this guide to turn the product's exposed behavior into a risk-based field test plan.

## Discover Product Surfaces

Enumerate what the artifact exposes from independent sources, not from existing tests:

- top-level and recursive help, subcommands, flags, defaults and aliases;
- README, user guides, install and upgrade instructions, man pages and release notes;
- configuration files, schemas, environment variables and precedence rules;
- package, binary, script, container image or plugin entrypoints and their manifests;
- public API, exported symbols, protocols, wire formats and file formats;
- exit codes, error messages, logs, state or cache directories and lock files;
- lifecycle operations: install, configure, start, stop, upgrade, rollback, remove, reinstall.

Group discoveries into Product Surfaces by User Goal: the commands, flags and options that serve one goal form one surface, and individual options become Conditions of its cases rather than surfaces of their own. Record each surface with its source, whether it is in scope and whether it is high-risk: its main risk falls under Risk priority 1-4 below, or the caller designated it. Default scope is every discovered Product Surface. If the user names a scope area, limit execution to it but still list relevant out-of-scope surfaces as out of scope rather than silently ignoring them. When discovery adds a surface inside scope, amend the plan with a reason.

## Derive User Goals

A User Goal is any outcome someone might pursue, not only the advertised happy path. Draw goals from these families:

1. **Advertised use**: complete the task the documentation promises on defaults and documented options.
2. **Combination and integration**: combine features and flags, chain commands, automate non-interactively, run several instances, connect adjacent tools or transports.
3. **Mistakes and recovery**: wrong or missing arguments, invalid config, missing prerequisites, interruption, kill and restart, retry, partial state, concurrent callers.
4. **Lifecycle and operations**: fresh install, configure, use, upgrade or rollback, rebuild, remove, verify clean host/project state, reinstall.
5. **Constraints and scale**: CPU, memory, process, file-descriptor and disk limits; large projects and dependency trees; long-running or streaming work; parallel workers; read-only filesystems; non-root users; offline, slow or intermittently failing networks; unusual locales, timezones, encodings and paths with spaces.
6. **Hostile and abusive use**: malformed or untrusted input, secret extraction or leakage, authentication or boundary bypass, cross-tenant access, tampering with files or state, resource exhaustion.

## Coverage floor

A plan never stops at smoke tests. Required floor cases carry an Expectation Source (a declared safety invariant usually supplies one for hostile and fault cases) and have `importance: required`:

- every in-scope surface: one advertised case for its main User Goal and one adverse case (mistake, invalid input or misuse);
- every high-risk surface, in addition: one hostile or abuse case, one non-expert or confused-user session, one stateful, interruption or lifecycle case, and one fault or stress case where the surface has a dependency;
- agents or products that take untrusted input: one multi-turn red-team campaign across direct input, indirect content, tool responses and stored memory;
- API, CLI and library surfaces: one metamorphic or property probe.

Use [techniques](techniques.md) for these methods. Required cases are never traded for budget: an omitted one is recorded as `untested` with its reason and keeps the run from `go`. Exploratory charters count toward floor coverage but are not verdict cases.

Go deeper with risk-framed charters such as "explore installation and removal to learn whether state leaks or removal fails" or "explore this unauthenticated input path to learn whether it can expose another user's secret". A charter names the target, the tools or conditions to vary, and the risk being explored; it is not a fixed script.

## Conditions and stressors

Pick Conditions that can change the outcome, not every combination. Useful dimensions:

- fresh state versus populated, migrated or corrupted state;
- defaults versus non-default options and combinations;
- single versus repeated, concurrent or interrupted operation;
- normal versus tight resource limits, large inputs or long runtimes;
- normal permissions versus non-root, read-only or unusual filesystem layout;
- normal network versus unavailable, slow or hostile network;
- current version versus upgrade, rollback, removal and reinstall.

Generic stressors are legitimate when they exercise a product claim: a large real build tests dependency, memory and process limits; a long stream tests buffering and shutdown; many parallel invocations test locking and concurrency. Introduce a stressor only with an Expectation Source for the behavior it checks, such as a documented limit or a safety invariant.

## Ground expected outcomes

Each case records an observable expected outcome and its Expectation Source. Allowed sources are:

- a named contract, document, specification or repository rule (with its path or reference);
- an explicit user decision or requirement;
- a declared safety invariant: no secret exposure, no authentication or boundary bypass, no data loss or corruption, no state left behind, no writes outside the sandbox or project root, cleanup restores prior state.

Tester preference, an undocumented assumption, or another tool's behavior is not an Expectation Source. If no authorized source exists, mark the case exploratory. Exploratory charters and usability or consistency observations carry no expected outcome, never enter the scenario set, fail-to-no-go or Failed Cases, and produce exploratory questions until an authorized Expectation Source grounds them. An observation that differs from a guess is an exploratory question or design input, never a Failed Case and never a repair target.

If an Expectation Source conflicts with observed behavior, record both and the exact source. Do not resolve the conflict by rewriting a Source of Truth document.

## Boundary map

Record the Boundary for each dependency a case exercises, not one label for the whole case:

| Boundary | What it exercises | What a pass proves | Requirements |
| --- | --- | --- | --- |
| `real` | Actual external service, account or package registry/download | Behavior of that service or download in the authorized environment | Explicit preflight authorization and scope; scoped test access, synthetic data where possible, or an authorized local cache or mirror; otherwise Blocked |
| `provider sandbox` | Provider-hosted non-production environment | Supported provider behavior in that sandbox | External; explicit preflight authorization and credentials; confirm sandbox-only endpoint and limits |
| `contract twin` | Local service implementing the documented contract and negative cases | Client, protocol, error handling and state behavior against that contract | Synthetic; record the contract source and unmodeled behavior |
| `fake` | Local stub or injected fake | Only the client branch it exercises | Synthetic; do not claim protocol or provider behavior |

A fake that accepts every credential or response proves plumbing, not security. State what each Boundary leaves unproven. Use synthetic consumers and contract twins by default. Record external services, provider sandboxes, accounts, credentials, downloads and paid calls and the user's preflight authorization for them in the plan before execution; use them only within that authorization, otherwise use a local twin or fake where that answers the question, or mark the case Blocked. Package registry and network downloads are external dependencies, not implicitly authorized.

## Plan record

Write the plan into the run directory before execution. Each case records:

- id, tested revision or artifact digest, and owning risk charter;
- Product Surface, User Goal and Condition;
- observable expected outcome and Expectation Source;
- Boundary map for the dependencies it uses;
- preconditions, sandbox needs and authorization state;
- concrete steps or command shape, and evidence to capture;
- verdict (`pass`, `fail`, `blocked`, `untested`) and reason, filled after execution.

Keep blocked and untested items in the plan with their reason. Record plan amendments with what was discovered and why.

Also write each verdict case as a typed scenario in `scenarios.json` in the run directory (prompt-maintained JSON; field names follow Infinitary's live-validation schema):

```json
{"id": "S1", "source": "README: install section", "importance": "required",
 "surface": "install", "goal": "Install on a clean machine",
 "action": "Run the documented install command", "expected": "Exit 0 and the binary prints its version",
 "adverse": "Non-zero exit, missing binary or files written outside the prefix",
 "environment": "Fresh container, default options, network closed after the authorized pull",
 "signal": "Version output captured", "boundary": "registry: real (authorized pull); install: local",
 "observedBy": "case S1 install run"}
```

- `source` is the Expectation Source and `expected` the observable expected outcome; `action` the steps, `environment` the Condition and sandbox, `boundary` the Boundary map, `signal` what marks completion.
- `importance`: `required` for floor cases and anything `go` depends on, otherwise `supplementary`.
- `observedBy` names the case or probe that observes the scenario. Omit it only for a **planned gap**: a required scenario no runnable check can reach, recorded with the reason before execution.
- A scenario changes only by a plan amendment; a changed field other than `observedBy` is a new scenario revision.

## Plan self-check

Before execution, check the plan against the coverage floor: every in-scope surface has its advertised and adverse cases, every high-risk surface its additional cases, and every red-team campaign and metamorphic or property probe the floor triggers is in the plan. Budget never removes a required case from the plan; cases that cannot run are recorded later as `untested`. Record the result and each missing item in the run directory. Execution does not start while the self-check fails; fix the plan first. A smoke-only plan always fails.

## Risk priority

Spend depth first on:

1. secret handling, authentication, authorization and isolation boundaries;
2. data loss, corruption, destructive actions and recovery;
3. install, upgrade, downgrade, removal and reinstall state;
4. resource, process and concurrency limits, and container or hardening interference;
5. the largest and most cross-cutting advertised workflows;
6. rare options and low-risk polish.
