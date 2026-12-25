# Additional checks for sensitive changes

1. **Repo patterns:** find how the repo already protects the changed surface:
   - authentication, session or token checks, permission guards and tenant or ownership filters on routes, jobs and queries;
   - input validation, output encoding or sanitizing, parameterized queries, safe path resolution, restricted parsers;
   - crypto primitives, secret handling, webhook signature and replay checks, outbound allowlists, redirect policies and timeouts;
   - CI/CD workflow permissions and trigger isolation; manifest install scripts and registry sources; migration constraints, row-level security and grants; build, lint, test and agent rule configs.
2. **Deviations:** compare each changed route, handler, query, client, workflow, manifest, config and migration with those patterns and with `git show <base>:<path>`:
   - a protection the siblings or the previous version have is missing, bypassed or weakened (missing auth or tenant filter, a raw call that skips the safe wrapper, a broadened public allowlist, loosened CORS, CSP or cookie flags, swallowed auth or validation errors);
   - CI/CD workflows: untrusted PR/MR or branch metadata interpolated into shell steps, privileged triggers running untrusted code (for example `pull_request_target`), widened token permissions, unpinned third-party actions or steps in privileged workflows;
   - manifests and lockfiles: new install hooks, tarball or git sources, lookalike package names (inspect these entries, don't read every lockfile hunk);
   - migrations dropping integrity or tenant constraints, disabling row-level security, widening grants or building SQL from strings; test, lint, build or rule changes that run shell hooks on untrusted input or weaken enforcement.
3. **Source to sink:** trace untrusted or lower-privilege input (request params, headers, cookies, bodies, upload names and archives, webhook, RPC and WebSocket payloads, deserialized blobs, records from another tenant, CI event metadata) to:
   - command or code execution (shell, `eval`, CI scripts, server-side templates);
   - query injection (string-built SQL, NoSQL, LDAP or raw ORM clauses);
   - path traversal, symlink escape or archive extraction outside the intended root (Zip Slip);
   - unescaped HTML (XSS), open redirects in auth or token flows, credentials exposed cross-origin;
   - outbound requests where the attacker controls scheme, host, port or redirect target (SSRF into internal services or cloud metadata);
   - unsafe deserialization or prototype pollution;
   - cross-tenant access (IDOR), client-supplied roles or IDs trusted over the session, secrets in responses, check-then-act races on auth, billing or quota;
   - committed live secrets, keys or production PII (including in tests); redact them to type, first 4 characters and location.
4. **Judging hits:** check middleware, type coercion and framework defaults first, and drop a path an active guard already blocks. Emit a candidate when there is a concrete source (or a committed secret), an unguarded sink or missing protection, and a concrete impact. Don't suppress a conditional but real path; the verifier decides, and severity reflects how exploitable it is.

**Drop these outright** (noise):
1. unproven DoS, missing rate limits that never existed (a removed or weakened existing limit still counts), or theoretical ReDoS without bounded-input exploitability on an exposed path;
2. memory-safety claims in memory-safe languages outside `unsafe` or FFI/native-extension boundaries;
3. log spoofing or newline injection with no secret leak or downstream execution sink;
4. SSRF where scheme, host and port are fixed and the path can't escape to another host;
5. timing or race claims without a concrete, reproducible trigger;
6. pre-existing or transitive dependency CVEs when the diff adds no new flawed entry, install hook, unpinned source or lookalike package;
7. findings confined to test files or fixtures, except live secrets, CI or test-runner hooks that execute untrusted input, and test-integrity defects.
