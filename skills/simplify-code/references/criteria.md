# Shared maintainability criteria

Search the repo for every file that documents how code should be written. When `CODING_STANDARDS.md` or `CONTRIBUTING.md` exists, it must be on the list.

Apply only standards in scope for the target change, from the base revision per [policy](../../intent-review/references/policy.md). Read the relevant `GLOSSARY.md` when present (follow `GLOSSARY-MAP.md` for multiple contexts). Use its domain vocabulary in findings and proposed names. Respect relevant ADRs; cite the exact rule for a documented breach. Skip what tooling already enforces. Project conventions override heuristics.

Look for unnecessary complexity, bypassed helpers, duplicated decisions likely to diverge, and abstractions that add work without a current use. Keep only improvements that demonstrably reduce a concrete maintenance burden; similar syntax alone does not justify abstraction. For each candidate, name the location, a concrete future change made harder or a demonstrated inconsistency, and the smallest behavior-preserving alternative. Different business rules can deserve separate implementations.

Separate hard standard violations from judgment calls. Omit taste, speculative future uses and smell names without consequences. Report an actual behavioral defect once as a defect, not again as maintenance advice. These criteria identify candidates; the calling skill decides whether a candidate may be edited.
