# OpenSpec: one change, one source of intent

Use the named active change (`openspec/changes/<id>/` by default), never `changes/archive/`. Keep the selected store and schema. Do not create a parallel plan, add a `Checks` section to the task list, or rename headings to make IDs unique.

For the default spec-driven schema:

- `proposal.md` explains why, the goals and what is out of scope. `design.md` records decisions, rules, scaling limits and any agreed test seams.
- `specs/<capability>/spec.md` contains requirement deltas. Compare them with the current capability spec in `openspec/specs/`. For modifications preserve the whole requirement and its unchanged scenarios. Check removals and renames explicitly. A change with `skip_specs: true` in `.openspec.yaml` can legitimately have no deltas.
- Each `### Requirement:` is a goal. Each `#### Scenario:` is a check: use its trigger and expected outcome, not just the title.
- `tasks.md` tracks implementation and verification work. Connect tasks to the relevant scenarios. A checked box is not proof that a scenario passes.

For other schemas use the configured artifacts. If there are no scenarios, derive checks from stated behavior, marking any inference. Do not invent missing tasks or silently skip missing required artifacts. After changing artifacts, run `openspec validate "<id>" --type change --strict` in `<checkout>` per Checkout scope when available, retaining the selected store. This checks the artifacts, not the implementation.

## Stable IDs for tests and reviews

Use `<repo-relative spec path>#<requirement name>` for a goal. Append `#<scenario name>` for its check. Keep titles verbatim in the source and human report. In ID parts only, escape `%` as `%25` then `#` as `%23`. If a scenario name repeats within one requirement, append `#2`, `#3`, ... in source order after the first. Freeze the mapping across repair rounds.

Example check IDs and parent links only, for three scenarios all titled `Invalid input`:

```json
[
  {"goal_id":"openspec/changes/export/specs/csv/spec.md#Create","id":"openspec/changes/export/specs/csv/spec.md#Create#Invalid input"},
  {"goal_id":"openspec/changes/export/specs/csv/spec.md#Retry","id":"openspec/changes/export/specs/csv/spec.md#Retry#Invalid input"},
  {"goal_id":"openspec/changes/export/specs/pdf/spec.md#Create","id":"openspec/changes/export/specs/pdf/spec.md#Create#Invalid input"}
]
```
