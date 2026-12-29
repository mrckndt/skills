# Skill authoring middle ground for model portability

Skills in this repo must run reliably across both frontier and weaker models, across any language, host system, or project, and as predictable building blocks for downstream workflows such as `intent-review-fix`. We author skill prompts in a deliberate middle ground: keep high-leverage checklists, anti-noise exclusions, and a few generic examples where weaker models otherwise lose recall or emit false positives, while keeping rubrics language- and host-agnostic and stating each specialized rule once, only where it belongs.

## Considered Options

- **Minimal, high-trust prompts ("the model already knows this"):** rejected. Trimming security sweeps, hot-path failure cues, or explicit noise exclusions causes weaker models to miss real defects or emit noisy findings that destabilize downstream loops like `intent-review-fix`.
- **Over-specified or benchmark-fitted rubrics:** rejected. Baking symptoms from a single test PR (specific language runtimes, OS details, or narrow examples) or repeating one concern across shared personas and unrelated playbooks anchors models into overly literal or skewed behavior on other codebases.

## Consequences

- Lessons from real runs are generalized into broad failure classes before entering a shared rubric, never copied with one repo's, host's, or language's idioms.
- Specialized rules (such as conditional plain-text Big-O notation) are stated once in the playbook or category that needs them, not scattered across shared personas or unrelated modes.
- High-leverage guardrails (security sweeps, hot-path failure cues, explicit noise exclusions, and verifier criteria) stay in place even when a frontier model might not strictly need every line, because cross-model reliability and predictable handoffs to `intent-review-fix` outweigh marginal prompt shortening.
