# Operational checks

Check every row below before marking a category empty. Record only actual deltas and frequency, not inventories; omit empty categories from the final output.

| Key | What to look for | How to check |
|---|---|---|
| `external_http_api` | inbound routes, webhooks, consumers; outbound calls; timeouts, retries, credentials, rate limits, payload contracts | list every new or changed entry point and outbound client in the diff |
| `auth_permissions_trust` | auth checks, permission guards, tenant scoping, public allowlists, CORS/CSP, session/cookie policy, secret handling; data newly exposed to whoever receives an output (responses, exports, reports, messages) | for each new field or response, ask who can see it now |
| `db_schema_writes` | migrations, columns, indexes, write volume, transaction or lock scope, backfills, reversibility | read migrations and every new write path |
| `files_storage_subprocesses` | filesystem reads and writes, object storage, archive extraction, temp files, shell or subprocess calls, syscalls | list each new path or call and when it runs |
| `deps_config_env` | packages and lockfiles, feature flags, environment variables (newly read or reused), config defaults, CI/build/deploy config | grep the diff for env and config reads, and compare manifests with the base |
| `state_timers_concurrency` | caches and invalidation, background jobs, queues, timers, locks, concurrency, module-level or global mutable state (including test seams) | look for new top-level mutable state, background tasks or threads, timers and locks |
| `behavior_shifts` | changed defaults (especially when a new flag is unset), response contracts and output formats, permission semantics, removals, deprecations; compatibility with older readers and clients; recurring errors or warnings in environments where a new check or fallback fails | for each new output, check older consumers; for each new error path, name the environments that hit it |
| `observability_diagnostics` | logs, metrics, traces, audit events, health checks added, changed or removed; new error messages and where they surface | follow each new error to where a user or operator sees it |
| `error_handling_gaps` | swallowed errors, partial writes, missing retries or fallbacks, silent failures, default or definite answers returned when a lookup failed or could not tell | for each new error branch, check what is returned and recorded |
| `duplication_bypassed_helpers` | duplicated logic paths, the same file, query or data read or computed twice, divergent error or guard handling, hardcoded operational values (URLs, timeouts, limits), shared safe helpers bypassed | search sibling modules for code that already reads the same source or does the same job |
| `complexity_control_flow` | deeply nested loops or branches, ordered decision cascades, platform-specific branches or build variants | describe the shape of each new decision path in one line |
| `performance_scaling` | superlinear paths (when scaling is non-linear or risky, use plain-text Big-O like `O(n^2)` and say what `n` counts), N+1 queries, unbounded memory, cache, payload or egress growth; on paths that run per request, per item or at startup: extra network, DB or cache round trips, blocking I/O on a request path or event loop, parallel work made sequential, locks held across I/O, caches bypassed or cleared more often, added startup work, copies or serialization inside loops | state what grows and how often the path runs; describe cost as counts ("one extra DB round trip per login"), never as estimated time |

Exclude test-only mocks and fixtures from the production network, database, state and behavior categories. Keep structural and duplication footprint entries out of Spotlight unless backed by a verified defect, bypassed guard, or hot-path cost.
