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

Record each surface with its source and whether it is in scope. Default scope is every discovered Product Surface. If the user names a scope area, limit execution to it but still list relevant out-of-scope surfaces as out of scope rather than silently ignoring them. When discovery adds a surface inside scope, amend the plan with a reason.

## Derive User Goals

A User Goal is any outcome someone might pursue, not only the advertised happy path. Draw goals from these families:

1. **Advertised use**: complete the task the documentation promises on defaults and documented options.
2. **Combination and integration**: combine features and flags, chain commands, automate non-interactively, run several instances, connect adjacent tools or transports.
3. **Mistakes and recovery**: wrong or missing arguments, invalid config, missing prerequisites, interruption, kill and restart, retry, partial state, concurrent callers.
4. **Lifecycle and operations**: fresh install, configure, use, upgrade or rollback, rebuild, remove, verify clean host/project state, reinstall.
5. **Constraints and scale**: CPU, memory, process, file-descriptor and disk limits; large projects and dependency trees; long-running or streaming work; parallel workers; read-only filesystems; non-root users; offline, slow or intermittently failing networks; unusual locales, timezones, encodings and paths with spaces.
6. **Hostile and abusive use**: malformed or untrusted input, secret extraction or leakage, authentication or boundary bypass, cross-tenant access, tampering with files or state, resource exhaustion.

For every surface in scope, include at least one smoke case for its main advertised user goal; never trade that smoke case away for budget, record it as `untested` instead. Go deeper with risk-framed charters such as "explore installation and removal to learn whether state leaks or removal fails" or "explore this unauthenticated input path to learn whether it can expose another user's secret". A charter names the target, the tools or conditions to vary, and the risk being explored; it is not a fixed script.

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

Tester preference, an undocumented assumption, or another tool's behavior is not an Expectation Source. If no authorized source exists, mark the case exploratory. An observation that differs from a guess is an exploratory question or design input, never a Failed Case and never a repair target.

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

## Risk priority

Spend depth first on:

1. secret handling, authentication, authorization and isolation boundaries;
2. data loss, corruption, destructive actions and recovery;
3. install, upgrade, downgrade, removal and reinstall state;
4. resource, process and concurrency limits, and container or hardening interference;
5. the largest and most cross-cutting advertised workflows;
6. rare options and low-risk polish.
