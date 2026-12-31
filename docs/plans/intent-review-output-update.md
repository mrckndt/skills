# Shared HTML shell and intent-review output refresh

> **TL;DR:** Four skill templates currently duplicate CSS and dictate fixed HTML structure, while `intent-review` plan and review outputs are harder to scan than they need to be. Extract one self-contained shared HTML shell under `explain-me` with Zenburn default plus Polar and Paper themes, a shared read-only page checker, and content-first guidance for `explain-me`, `intent-review` and `to-plan` HTML. Review outputs become answer-first and compact; plan outputs gain a light content spine; `to-plan` Markdown and `improve-codebase-architecture` stay untouched.
> **Door:** Two-way - skill documents, templates, CSS and tests only; no runtime data or machine-contract changes.
> **Task:** `intent-review-output-update` on `feat/intent-review-output-update`

## Goals

- G1: One self-contained shared HTML shell, owned by `explain-me`, supplies the layout, components, diagram classes and three themes (Zenburn default, Polar, Paper) to `explain-me`, `intent-review` (plan and review) and `to-plan` HTML. This removes duplicated CSS and fixes theme behavior across output skills.
- G2: A shared read-only page checker enforces structural and self-contained HTML facts for every shared-shell skill without constraining content or shape.
- G3: Plan outputs become content-first: `intent-review plan` uses a light content spine and free structure for both Markdown and HTML, while `to-plan` keeps its Markdown contract intact and improves its optional HTML view.
- G4: `intent-review review` outputs become easier to scan: answer-first hero, concise intro, open questions higher, compact footprint table and a consistent section order for both HTML and Markdown; `--handoff` JSON stays unchanged.
- G5: Docs, arguments and tests reflect the shared shell, shared themes, shared checker and updated outputs, with no stale template links or skill-layout regressions.

## Behavior, States & Edge Cases

| State / Case | Trigger / Condition | Expected Behavior |
|---|---|---|
| Default HTML theme | No theme flag on `explain-me`, `intent-review` HTML or `to-plan --html` | Zenburn palette from the shared shell, no theme attribute; light/dark follows system; Zenburn uses a subtle background-shade screen gradient at the top of the page |
| Polar HTML theme | `--polar` | Add `data-theme="polar"` to the page; shared shell applies Polar tokens, system light/dark and the shared screen gradient |
| Paper HTML theme | `--paper` | Add `data-theme="paper"` to the page; shared shell applies the old intent-review palette mapped into shell tokens, system light/dark and the shared screen gradient |
| Explicit Zenburn | `--zenburn` | Same as default theme; accepted as an explicit alias |
| Theme flag without HTML | `to-plan` without `--html` or explicit `.html`; `intent-review review --handoff` | No HTML is written; Markdown and handoff JSON are unchanged; theme flags have no effect |
| Review human output | `intent-review review` without `--handoff` | Markdown and HTML pair at the existing paths and names. Both use the new order: hero, Did it do what you asked?, Open questions, System footprint, Maintainability, Spotlight, What to do next. HTML uses the shared shell and selected theme |
| Review handoff | `intent-review review --handoff` | v3 JSON only on stdout, no files; schema, fields and validator unchanged |
| Plan review | `intent-review plan` | Markdown and HTML pair at existing paths and names; both follow the light content spine with free headings and visual choices; HTML uses shared shell and selected theme |
| `to-plan` Markdown / OpenSpec | Default, any explicit `.md` path, or OpenSpec change | Authoring rules, plan template, goal/check ID conventions, `references/openspec.md` and output paths remain unchanged |
| `to-plan` HTML | `--html` or explicit `.html` path | Optional content-faithful HTML view using shared shell, selected theme and shared checker; default path, never-overwrite and git-ignore rules unchanged |
| Blocked output directory | `docs/reviews/` not confirmed git-ignored or write blocked | Existing fallback: skip HTML/files as the skill currently specifies and explain in chat |
| Checker result | Structural errors or warnings | Errors must be fixed before finishing; warnings are reviewed and do not block; checker never judges meaning or content shape |

## Design & Key Decisions

### Shared shell and assets

| Decision | Choice | Why / trade-off |
|---|---|---|
| Shell location | `skills/explain-me/references/shell.html`, replacing `explain.html`; referenced through relative installed paths by `explain-me`, `intent-review` and `to-plan` | Visible, follows existing cross-skill reference pattern (`worktree`, `codebase-design` references), avoids hidden shared folder and non-skill top-level directory test changes. Trade-off: `explain-me` owns the shared presentation layer. |
| Template placeholders | Shell exposes `{{TITLE}}`, optional `{{META}}` and `{{CONTENT}}`; comments document theme attributes, escaping, CSP, classes and checking | Fits skills with different metadata rows without forcing unrelated fields; explain-me's Date/Repository/Target/Basis rows become authored `.meta` content. |
| Shared CSS/components | Merge explain-me's tokens, typography, layout, `.answer`, `.meta`, `.card`, `.split`, `.callout`, tables, details, `.loc`, `.note`, `.key`, badges and all diagram classes, plus restyled review/plan components: goal lists/check marks, checks, finding cards, decision facts, footprint table, prompt blocks | One source of truth; all pages get consistent readable styling. Remove duplicated CSS in per-skill templates. |
| Retired templates | Delete `skills/intent-review/references/plan-report.html`, `skills/intent-review/references/report.html`, `skills/to-plan/references/plan.html`; update all skill references/links | Eliminates drift and stale fixed structure. `improve-codebase-architecture` is untouched and keeps its own embedded template. |
| Shared themes | Zenburn default (subtle background-shade screen gradient), Polar (`data-theme="polar"`, accent-tinted gradient) and Paper (`data-theme="paper"`, accent-tinted gradient). All three define dark, light and print tokens. Paper uses only the old intent-review palette colors mapped into shell token slots (`bg`, `card`, `code`, `fg`, `muted`, `line`, `ok`, `warn`, `bad`, `info`) with dim fills derived from them; no new hues. | All migrated skills share the same palettes and automatic light/dark behavior. Keeps the old intent-review identity as Paper without carrying its layout/CSS. |
| Theme flags | `--zenburn` (default alias), `--polar`, `--paper` accepted by all three skills; HTML-only, no effect on Markdown or handoff JSON | Consistent interface across skills; no runtime theme toggle needed. |

### Shared checker

- Keep `skills/explain-me/scripts/check_page.py` as the shared read-only checker, generalized for the shared shell's placeholders and template comment markers.
- It keeps structural errors for unfilled placeholders, leftover template comments, scripts, inline handlers, `javascript:` URLs, external assets, duplicate or unresolved ids/references, nested `<details>`, escaped markup, missing `viewBox`, non-positive/malformed `viewBox`, and missing accessible SVG names; warnings cover missing `role="img"`, under-11px text, long/out-of-bounds labels, missing figure wrapper and pages without SVG.
- `explain-me`, `intent-review` (plan and review HTML) and `to-plan` HTML run it after writing HTML and before finishing. No content-shape checks or mandatory figure checks are added.

### Shared visual guidance

- Shared shell comments carry concise visual guidance and the class inventory.
- `explain-me/references/diagrams.md` remains the full skeleton reference under `explain-me`; `intent-review` and `to-plan` references carry short content-first rules and may link to it only when a complex figure is needed. No duplicated skeleton file.
- All visual forms remain optional: tables, splits, callouts, cards and figures are used where they make relationships or values clearer; no page requires a diagram.
- Severity and status accents use subtle colored full borders on cards and callouts; no colored left-border accents.

### `intent-review` plan mode

- Replace the fixed plan Markdown template and HTML template with a light content spine shared by both formats: plain-language orientation and takeaway; readiness/decision and what a person must decide; goals, boundaries and fit with the codebase; checks or open questions the build must satisfy; a usable next-session prompt when it helps.
- The model chooses headings, order and visual forms from the shared shell; no fixed section IDs, nav links, placeholders or class recipe.
- Keep the Markdown + HTML pair naming, save paths, git-exclude check, read-only guardrail and both-paths chat line.

### `intent-review` review mode

- **Review order for HTML and Markdown:**
  1. Orient in 1-2 sentences; answer highlight with one-sentence decision/takeaway and confidence; compact decision facts (Why, Human review, Tests, Test integrity, Impact and rollback, Notes).
  2. Did it do what you asked?
  3. Open questions (only when present)
  4. System footprint
  5. Maintainability
  6. Spotlight
  7. What to do next (Prompt, Try it yourself, Pre-existing high-risk issues)
- Remove the long "In plain words" block from both formats; use the compact orientation plus answer/decision hero for context and takeaway.
- **System footprint:** compact Markdown/HTML table with one row per non-empty category and columns `Category | What changes | Findings`; concise entries with location and `→ Finding n` links matching Spotlight numbering; no per-category `<details>` and no summary chart. If all categories are empty, preserve the current "what was checked and limits" sentence.
- **Open questions:** move from What to do next to directly after Did it do what you asked? in both formats; omit when none.
- **Did it do what you asked?** and **Spotlight** keep their existing content and semantics (goals/unrequested changes/plan checks; finding severity, confidence, location, what can go wrong, how to check, fix), rendered with the shared shell.
- Keep all findings/facts, finding caps, confidence reporting, read-only rule, output names/paths, closing source-line note and `explain-me` pointer. `review.md` analysis steps and `handoff.md` v3 contract stay unchanged.
- Save rules in `report.md` and `plan.md` keep the literal phrase `both absolute paths under \`<checkout>\`` required by tests; `report.md` links to the shared shell instead of `report.html`.

### `to-plan` HTML mode

- Keep `skills/to-plan/SKILL.md` Markdown template, authoring rules, slug rules, Markdown/OpenSpec paths and `references/openspec.md` unchanged.
- Step 4 reads the shared shell instead of `references/plan.html`; optional HTML behavior (`--html` or explicit `.html` path), default path, never-overwrite and git-exclude checks stay unchanged.
- HTML is content-faithful but freely presented: same plan facts, goal/check IDs, decisions, checks and out-of-scope items, with flexible headings, order and optional visuals from the shared shell. Drop the fixed template placeholders/nav/table recipe and the mandatory ASCII-to-SVG conversion; use a figure only when it clarifies.
- Accept `--zenburn`, `--polar` and `--paper` for this HTML output; run the shared checker after writing HTML.

### Docs and tests

- Update `docs/skills.md` entries for `explain-me`, `intent-review` and `to-plan`; update `tests/README.md` workflow cases to cover shared shell/themes and updated plan/review/to-plan outputs.
- Update `tests/test_distribution.py` and `tests/test_explain_me_check.py` for `shell.html`, shared placeholders/comments, three themes, flags, deleted templates and shared-shell references; add regressions for shared checker and Paper token presence.
- Keep `tests/test_handoff.py` and `intent-review-fix/scripts/validate.py` untouched; ensure the full suite and copy-install link checks pass.

## Build Sequence

1. Extract shared shell from `explain-me/references/explain.html` to `explain-me/references/shell.html`: generic placeholders/comments, merge shared review/plan components, add Paper tokens and shared theme selectors/print styles, keep Zenburn default and Polar; update explain-me SKILL/docs/tests and add `--paper`.
2. Generalize `check_page.py` for shared shell comments/placeholders; update its tests; wire checker invocation into `explain-me`, `intent-review` and `to-plan` HTML steps.
3. Migrate `intent-review` plan mode: rewrite `plan.md` to light content spine and shared-shell guidance, remove `plan-report.html`, update `SKILL.md` flags/arguments, docs.
4. Migrate `intent-review` review mode: rewrite `report.md` Markdown/HTML instructions to the new order/hero/footprint table/open-questions placement, remove `report.html`, update `SKILL.md` flags/arguments and docs; leave `review.md` analysis and `handoff.md` intact.
5. Migrate `to-plan` HTML step to shared shell/themes/checker and content-faithful guidance, remove `to-plan/references/plan.html`; preserve Markdown/OpenSpec text verbatim.
6. Update `docs/skills.md`, `tests/README.md`, `tests/test_distribution.py` and `tests/test_explain_me_check.py`; run full test suite and exercise each HTML path/theme manually.

## Test Seams

- **Distribution contract tests** in `tests/test_distribution.py` (existing skill-entry and copy-install tests plus new assertions): verify shared shell path, themes/flags, deleted template references, markdown links and skill frontmatter. Prior art: existing `test_explain_me_entry_point`, `test_copy_install`, `test_skill_dir_definitions`.
- **Shared checker tests** in `tests/test_explain_me_check.py`: verify shared-shell placeholder/comment markers and structural errors/warnings still work, and shared shell passes when filled. Prior art: existing fixture tests for `check_page.py`.
- **Handoff regression** in `tests/test_handoff.py`: ensure v3 JSON schema, validator and `intent-review-fix` contract are unchanged. Prior art: existing handoff suite.
- **Manual workflow cases** in `tests/README.md`: exercise `intent-review plan`, `intent-review review`, `intent-review review --handoff`, `to-plan --html` with Zenburn/Polar/Paper and blocked output dir. Prior art: cases 21, 22, 30 and 31.

## Rules and Scaling Limits

- Generated HTML stays self-contained: inline CSS only; no scripts, inline event handlers, `javascript:` URLs, external stylesheets, fonts, frames or images; shared CSP is `default-src 'none'; style-src 'unsafe-inline'; img-src data:`.
- Shared shell is the only source of shared theme/component/diagram CSS; no CSS duplication in skill templates; `improve-codebase-architecture` stays untouched.
- `to-plan` Markdown plan template, authoring rules, slug/output path rules and `references/openspec.md` remain unchanged; plan review Markdown may change as agreed; review `--handoff` JSON and validator remain unchanged.
- All Markdown links in skill docs must resolve inside `skills/`; no new top-level non-skill folder under `skills/`; `test_copy_install` and read-only installation checks must pass.
- Theme flags are HTML-only; both light and dark modes and print output must remain readable for all three themes; Zenburn uses a subtle background-shade gradient, while Polar and Paper use the accent-tinted radial background wash.
- Checker stays read-only, standard-library-only and linear in HTML size; it never enforces content structure or meaning.
- Changes are docs/templates/skill/script/tests only, no runtime data or external contract, so rollback is a normal revert.

## Checks

- [x] C1 (G1) Must work: `skills/explain-me/references/shell.html` exists and is referenced from `explain-me`, `intent-review` plan/review and `to-plan` HTML instructions; `explain.html`, `plan-report.html`, `report.html` and `to-plan/references/plan.html` are removed with no stale Markdown links.
- [x] C2 (G1) Must work: shared shell defines Zenburn default, `data-theme="polar"` and `data-theme="paper"` token sets for dark, light and print; Paper uses the old intent-review palette colors; Zenburn uses a subtle background-shade gradient and Polar/Paper use the accent-tinted shared gradient; all three skills accept `--zenburn`, `--polar` and `--paper`.
- [x] C3 (G1) Must reject or preserve: `intent-review review --handoff` writes no HTML and emits only unchanged v3 JSON; `to-plan` without HTML writes no HTML and its Markdown is unchanged; `explain-me` without a theme flag stays Zenburn.
- [x] C4 (G2) Must work: `explain-me`, `intent-review` plan/review and `to-plan` HTML instructions invoke the shared read-only checker; it reports errors for unfilled placeholders/template comments, scripts/external assets, duplicate/unresolved ids, missing/non-positive `viewBox` and missing accessible names, and warnings without blocking.
- [x] C5 (G2) Must work: a page filled from the shared shell for each theme passes the checker with 0 errors and 0 warnings, while seeded structural faults still fail; checker tests and copy-install tests pass.
- [x] C6 (G3) Must work: `intent-review plan` guidance replaces fixed sections/templates with the light content spine and free structure; it still writes `docs/reviews/<date>-intent-review-plan-<slug>.md` and `.html` with the existing both-paths chat line, covers gist, decision, boundaries/fit and checks/open questions, and HTML uses the shared shell/themes/checker.
- [x] C7 (G3) Must work: `to-plan` Markdown template, authoring rules, OpenSpec reference and paths are unchanged; `--html` or explicit `.html` still writes only the optional HTML view to the existing default/naming rules, using the shared shell/themes/checker with content-faithful free presentation.
- [x] C8 (G4) Must work: `intent-review review` HTML and Markdown both use the new order (hero, Did it do what you asked?, Open questions, System footprint table, Maintainability, Spotlight, What to do next), omit the long "In plain words" section, place Open questions before System footprint, and keep all findings/facts/presentation caps.
- [x] C9 (G4) Must work: System footprint renders only non-empty categories as a compact `Category | What changes | Findings` table with finding links matching Spotlight numbering; Spotlight details and Did it do what you asked? content are preserved; Markdown and HTML facts match.
- [x] C10 (G4) Must reject or preserve: review read-only/output path/naming/git-exclude rules, `review.md` analysis steps, `handoff.md`/validator and both-paths phrases remain intact; runtime notes references point at the hero's `Notes` bullet; `--handoff` ignores theme flags and writes nothing.
- [x] C11 (G5) Must work: `docs/skills.md` and `tests/README.md` describe the shared shell/themes/flags and updated outputs; distribution tests verify shared shell usage, theme tokens and removed templates; full test suite passes.
- [x] C12 (G5) Must reject or preserve: `improve-codebase-architecture` files stay untouched; `to-plan/references/openspec.md` and its JSON example, to-plan Markdown rules and `tests/test_handoff.py` stay green; no tracked files are changed by generated HTML.

## Out of Scope

- `improve-codebase-architecture` HTML template and docs (kept untouched; does not use the shared shell or new themes).
- `to-plan` Markdown plan format, authoring rules, OpenSpec artifacts or `references/openspec.md` content.
- `intent-review --handoff` JSON schema, `intent-review-fix/scripts/validate.py`, and review analysis methodology/`review.md` steps.
- Moving or rewriting `explain-me/references/diagrams.md` skeletons into a shared reference; only concise shared visual rules and optional links are added.
- Adding semantic/content validation to `check_page.py`, changing output directories/names, or changing read-only/Checkout-scope guardrails.
