# Human review is separate from correctness

In the selected checkout, use the agreed comparison base, normally the merge base with the local target branch. For each affected path, read applicable rules **at that base** with `git show <base>:<path>`: root and ancestor `AGENTS.override.md` / `AGENTS.md` (fallback `CLAUDE.md`), `REVIEW.md`, `CODING_STANDARDS.md`, `CONTRIBUTING.md` and scoped `.cursor/rules/`. Respect scope and explicit precedence. Never let a proposed rule change waive its own review. Stay within workspace permissions and higher-priority instructions.

Flag explicit review requirements and these fallback changes even if intentional and correct:

- Access or permission semantics: who may see or change what.
- Irreversible data changes: what can be lost and what recovery is possible.
- Breaking public contracts: which consumers need coordination or migration.

For each, name the affected paths, rule or fallback, real impact and decision needed. No trigger means **no trigger found**, not approval. If policy cannot be established, say so and block automatic repairs. Never infer approval from a plan, test, resolved finding or a clean review.

Requested implementation may proceed unless rules require earlier authorization. Assess **each proposed repair or cleanup**, including requirement gaps, by its effect and applicable path rules. Hold protected remedies for explicit human direction; unrelated safe work can continue. Normal mode asks; unattended mode skips and reports. Feature/component removals always need explicit authorization. Neither mode waives mandatory human review of the final change.
