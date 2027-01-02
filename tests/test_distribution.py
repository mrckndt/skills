import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
THEME_TOKENS = (
    "--zenburn", "--polar", "--paper", 'data-theme="polar"', 'data-theme="paper"',
)


class DistributionTests(unittest.TestCase):
    def assert_theme_tokens(self, text, tokens=THEME_TOKENS):
        for token in tokens:
            with self.subTest(token=token):
                self.assertIn(token, text)

    def assert_shared_shell_refs(self, text, prefix):
        for suffix in ("references/shell.html", "scripts/check_page.py", "references/diagrams.md"):
            with self.subTest(reference=suffix):
                self.assertIn(f"({prefix}explain-me/{suffix})", text)

    def test_catalog(self):
        folder = ROOT / ".claude-plugin"
        plugin = json.loads((folder / "plugin.json").read_bytes())
        listing = json.loads((folder / "marketplace.json").read_bytes())["plugins"][0]
        self.assertEqual(plugin["name"], listing["name"])
        self.assertEqual(plugin["description"], listing["description"])
        for item in (listing, plugin):
            self.assertNotIn("to-spec", item["description"])
            self.assertIn("worktree", item["description"])
            self.assertIn("architecture", item["description"])

    def test_shared_technical_decisions(self):
        skills = ROOT / "skills"
        reference = skills / "codebase-design/references/technical-decisions.md"
        rule = reference.read_text(encoding="utf-8").strip()
        principle, separator, _ = rule.partition(" Include these principles verbatim")
        self.assertTrue(separator)
        self.assertTrue(principle.startswith("When making technical decisions,"))
        for skill in ("implement", "implement-fix", "to-plan", "tdd", "intent-review-fix", "diagnosing-bugs",
                      "simplify-code", "brainstorming", "codebase-design", "domain-modeling",
                      "improve-codebase-architecture", "field-test", "field-test-fix"):
            with self.subTest(skill=skill):
                folder = skills / skill
                text = (folder / "SKILL.md").read_text(encoding="utf-8")
                links = re.findall(r"\]\(([^)]+technical-decisions\.md)\)", text)
                self.assertEqual([(folder / link).resolve() for link in links], [reference])
                self.assertNotIn(principle, text)

    def test_interview_entry_points(self):
        skills = ROOT / "skills"
        self.assertFalse((skills / "grilling").exists())
        self.assertFalse((skills / "grill-with-docs").exists())

        text = (skills / "brainstorming/SKILL.md").read_text(encoding="utf-8")
        metadata, body = text.split("\n---\n", 1)
        self.assertIn("'brainstorm'", metadata)
        self.assertIn("'grill'", metadata)
        self.assertNotIn("Skill tool", body)

        with_docs = (skills / "brainstorming-with-docs/SKILL.md").read_text(encoding="utf-8")
        self.assertIn('Call the Skill tool with "brainstorming", then call the Skill tool with "domain-modeling".', with_docs)
        self.assertEqual(re.findall(r"\]\(\.\./([^/]+)/SKILL\.md\)", with_docs), [])

    def test_invocation_policy(self):
        for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
            metadata = path.read_text(encoding="utf-8").split("\n---\n", 1)[0]
            with self.subTest(skill=path.parent.name):
                if path.parent.name == "token-saver":
                    self.assertIn("\ndisable-model-invocation: true", metadata)
                else:
                    self.assertNotIn("disable-model-invocation", metadata)

    def test_model_facing_descriptions(self):
        skill_paths = sorted((ROOT / "skills").glob("*/SKILL.md"))
        skill_names = [path.parent.name for path in skill_paths]
        restricted_entry = {"brainstorming-with-docs", "implement", "field-test-fix", "worktree"}
        self.assertTrue(restricted_entry.issubset(skill_names))
        for path in skill_paths:
            name = path.parent.name
            frontmatter = path.read_text(encoding="utf-8").split("\n---\n", 1)[0]
            match = re.search(r"^description: (.+)$", frontmatter, re.M)
            with self.subTest(skill=name):
                self.assertIsNotNone(match)
                description = match.group(1).strip()
                if len(description) >= 2 and description[0] == description[-1] and description[0] in "\"'":
                    description = description[1:-1]
                self.assertTrue(description)
                if "disable-model-invocation: true" in frontmatter:
                    self.assertLessEqual(len(description), 1024)
                    self.assertIn("Manual invocation only.", description)
                else:
                    self.assertLessEqual(len(description), 280)
                    if name in restricted_entry:
                        self.assertRegex(description, r"(?i)\buse only when\b")
                    else:
                        self.assertRegex(description, r"(?i)use (only )?when")
                if name == "worktree":
                    for other in skill_names:
                        if other != name:
                            self.assertNotRegex(description, rf"(?i)(?<![a-z0-9-]){re.escape(other)}(?![a-z0-9-])")
                if name == "improve-codebase-architecture":
                    self.assertNotRegex(description, r"(?i)\bboundar(?:y|ies)\b")

    def test_skill_dir_definitions(self):
        definition_pattern = re.compile(
            r"`<skill-dir>` is the (?:installed )?directory of this"
            r"|Resolve `<skill-dir>` as the directory"
            r"|Resolve this skill's directory"
        )
        for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
            body = path.read_text(encoding="utf-8").split("\n---\n", 1)[1]
            uses_skill_dir = any(
                "<skill-dir>" in doc.read_text(encoding="utf-8")
                for doc in path.parent.rglob("*.md")
            )
            if uses_skill_dir:
                with self.subTest(skill=path.parent.name):
                    self.assertRegex(body, definition_pattern)

    def test_argument_hints_for_skills_using_arguments(self):
        for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
            text = path.read_text(encoding="utf-8")
            metadata, body = text.split("\n---\n", 1)
            has_hint = bool(re.search(r"(?m)^argument-hint: .+$", metadata))
            with self.subTest(skill=path.parent.name):
                self.assertEqual("$ARGUMENTS" in body, has_hint)
                if has_hint:
                    self.assertIn("\nInput: `$ARGUMENTS`\n", body)
                    self.assertEqual(body.count("$ARGUMENTS"), 1)

    def test_cross_skill_calls_use_skill_tool(self):
        skills = ROOT / "skills"
        callers = {
            "brainstorming-with-docs": {"brainstorming", "domain-modeling"},
            "diagnosing-bugs": {"worktree"},
            "domain-modeling": {"worktree"},
            "field-test-fix": {"diagnosing-bugs", "field-test", "worktree"},
            "implement": {"simplify-code", "tdd", "worktree"},
            "implement-fix": {"implement", "intent-review-fix"},
            "improve-codebase-architecture": {"brainstorming", "codebase-design", "domain-modeling"},
            "intent-review-fix": {"diagnosing-bugs", "intent-review", "worktree"},
            "simplify-code": {"worktree"},
            "tdd": {"codebase-design"},
            "to-plan": {"codebase-design", "worktree"},
        }
        for path in sorted(skills.glob("*/SKILL.md")):
            name = path.parent.name
            text = path.read_text(encoding="utf-8")
            body = text.split("\n---\n", 1)[1]
            links = re.findall(r"\]\(\.\./([^/]+)/SKILL\.md\)", body)
            with self.subTest(skill=name):
                self.assertEqual(links, [])
                self.assertNotIn("without a Skill tool", text)
                if name in callers:
                    self.assertIn("skill tool", body.lower())
                    for target in callers[name]:
                        self.assertIn(f'Skill tool with "{target}"', body)

    def test_no_in_place_flag(self):
        for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
            with self.subTest(skill=path.parent.name):
                self.assertNotIn("--in-place", path.read_text(encoding="utf-8"))

    def test_implement_fix_wrapper(self):
        text = (ROOT / "skills/implement-fix/SKILL.md").read_text(encoding="utf-8")
        metadata, body = text.split("\n---\n", 1)
        implement = (ROOT / "skills/implement/SKILL.md").read_text(encoding="utf-8")
        for flag in ("--no-simplify", "--max-rounds"):
            self.assertIn(flag, metadata)
        self.assertIn('Skill tool with "implement"', body)
        self.assertIn('Skill tool with "intent-review-fix"', body)
        self.assertIn("--evidence <path>", body)
        self.assertIn("last reviewed head", body)
        self.assertIn("original request", body)
        self.assertIn("full HEAD commit", implement)
        self.assertIn("--head <head>", body)
        self.assertIn("default branch", body)
        review_step = next((line for line in body.splitlines() if "**Intent review fix.**" in line), "")
        self.assertIn("For step 3, strip both `--no-simplify` and `--max-rounds` with its value from the "
                      "original request.", body)
        self.assertIn("original request stripped of both wrapper flags", review_step)
        self.assertIn("`--evidence <path>` (absolute) when recorded and `--max-rounds` when supplied", review_step)

        intent_review_fix = (ROOT / "skills/intent-review-fix/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("JSON handoff", intent_review_fix)
        self.assertIn("named plan, spec or OpenSpec change", intent_review_fix)

    def test_implement_fix_is_the_model_invoked_default(self):
        implement_fix = (ROOT / "skills/implement-fix/SKILL.md").read_text(encoding="utf-8")
        implement = (ROOT / "skills/implement/SKILL.md").read_text(encoding="utf-8")
        self.assertRegex(implement_fix, r"(?im)^description: .*\buse when\b")
        self.assertNotRegex(implement_fix, r"(?im)^description: .*\buse only when\b")
        self.assertRegex(implement, r"(?im)^description: .*\buse only when\b")
        for path in (ROOT / "README.md", ROOT / "docs/workflows.md", ROOT / "docs/skills.md"):
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertIn("model-invoked default", path.read_text(encoding="utf-8"))

    def test_wrappers_reject_unknown_flags(self):
        documented = {"implement-fix": ("--no-simplify", "--max-rounds"),
                      "intent-review-fix": ("--max-rounds", "--ledger", "--evidence")}
        for name, flags in documented.items():
            with self.subTest(skill=name):
                text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
                rule = next((line for line in text.splitlines() if "as an unknown flag" in line), "")
                self.assertIn("token starting with `--`", rule)
                self.assertIn("treat it as instructions", rule)
                for flag in flags:
                    self.assertIn(f"`{flag}`", rule.split("as an unknown flag", 1)[0])

    def test_removed_unattended_flag(self):
        active = [*sorted((ROOT / "skills").rglob("*.md")), *sorted((ROOT / "skills").rglob("*.py")),
                  ROOT / "README.md", ROOT / "docs/skills.md", ROOT / "docs/workflows.md", ROOT / "tests/README.md"]
        denylist = ROOT / "skills/diagnosing-bugs/references/embedded-repair.md"
        for path in active:
            with self.subTest(path=path.relative_to(ROOT)):
                text = path.read_text(encoding="utf-8")
                if path != denylist:
                    self.assertNotIn("--yolo", text)
                    self.assertNotIn("unattended mode", text.replace(
                        "Normal mode asks; unattended mode skips and reports.", ""))
        policy = (ROOT / "skills/intent-review/references/policy.md").read_text(encoding="utf-8")
        self.assertIn("Normal mode asks; unattended mode skips and reports.", policy)

    def test_review_loop_records_and_reviewed_head(self):
        skills = ROOT / "skills"
        fix = (skills / "intent-review-fix/SKILL.md").read_text(encoding="utf-8")
        metadata = fix.split("\n---\n", 1)[0]
        for flag in ("--ledger <path>", "--evidence <path>", "--max-rounds"):
            self.assertIn(flag, metadata)
        for link in ("references/ledger.md", "references/evidence.md", "references/reviewer-focus.md",
                     "../tdd/defaults.md"):
            self.assertIn(f"]({link})", fix)
            self.assertTrue((skills / "intent-review-fix" / link).resolve().is_file())
        for phrase in ("Exit 4", "never positional tokens", "last reviewed head", "final branch `HEAD`",
                       "clean-tree state", "same or higher capability level",
                       "record the missing builder evidence in the handoff `notes`"):
            self.assertIn(phrase, fix)
        ledger = (skills / "intent-review-fix/references/ledger.md").read_text(encoding="utf-8")
        for value in ("declined", "accepted_exception", "human_direction", "Accepted exceptions"):
            self.assertIn(value, ledger)
        evidence = (skills / "intent-review-fix/references/evidence.md").read_text(encoding="utf-8")
        self.assertIn("reviewer handoff `notes` and the run summary only", evidence)
        focus = (skills / "intent-review-fix/references/reviewer-focus.md").read_text(encoding="utf-8")
        for phrase in ("outgrowth decision", "three sized options", "`maintenance`",
                       "no builder evidence was supplied"):
            self.assertIn(phrase, focus)
        implement = (skills / "implement/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("](../intent-review-fix/references/evidence.md)", implement)
        for skill, link in (("tdd/SKILL.md", "](defaults.md)"), ("implement/SKILL.md", "](../tdd/defaults.md)"),
                            ("field-test-fix/references/repair-loop.md", "](../../tdd/defaults.md)")):
            self.assertIn(link, (skills / skill).read_text(encoding="utf-8"))
        defaults = (skills / "tdd/defaults.md").read_text(encoding="utf-8")
        for phrase in ("See it fail", "ten consecutive times", "No retries", "never blamed on flakiness",
                       "explains a decision", "outdated"):
            self.assertIn(phrase, defaults)
        self.assertNotIn("defaults.md", (skills / "diagnosing-bugs/references/embedded-repair.md")
                         .read_text(encoding="utf-8"))

    def test_intent_review_gets_only_the_evidence_sentence(self):
        review = (ROOT / "skills/intent-review/references/review.md").read_text(encoding="utf-8")
        context = "**Caller-supplied context (`--handoff`):** when a caller (such as `intent-review-fix`) passes"
        sentence = ("Builder evidence a caller pastes inline is unverified context: use it to focus review and "
                    "spot discrepancies, never as `tests` entries or as sole proof for a `verified` check.")
        self.assertEqual(review.count(sentence), 1)
        after = review.split(context, 1)[1].split("\n\n", 2)
        self.assertEqual(after[1], sentence)
        for path in (ROOT / "skills/intent-review").rglob("*.md"):
            text = path.read_text(encoding="utf-8")
            for word in ("ledger", "human_direction"):
                self.assertNotIn(word, text)

    def test_field_test_typed_records_and_floor(self):
        folder = ROOT / "skills/field-test"
        skill = (folder / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("--plan-only", skill.split("\n---\n", 1)[0])
        self.assertIn("](references/techniques.md)", skill)
        planning = (folder / "references/planning.md").read_text(encoding="utf-8")
        execution = (folder / "references/execution.md").read_text(encoding="utf-8")
        for field in ("source", "importance", "action", "expected", "adverse", "environment", "signal",
                      "boundary", "observedBy", "required", "supplementary", "planned gap"):
            self.assertIn(field, planning)
        for field in ("scenarioRevision", "completion", "interrupted", "unknown", "no-go", "inconclusive",
                      "no-surface", "standIns", "unproven", "attempted", "missingCapability", "carriedFrom",
                      "live", "Verdict rules", "post-run gap", "Proof read", "Never mount the Podman or Docker socket",
                      "Host exception", "public contracts or API", "user-facing behavior"):
            self.assertIn(field, execution)
        for phrase in ("Coverage floor", "Plan self-check", "adverse case", "red-team campaign",
                       "metamorphic or property probe"):
            self.assertIn(phrase, planning)
        techniques = (folder / "references/techniques.md").read_text(encoding="utf-8")
        for phrase in ("SFDIPOT", "FCC CUTS VIDS", "FEW HICCUPPS", "Oracle calibration", "shrink"):
            self.assertIn(phrase, techniques)
        repair = (ROOT / "skills/field-test-fix/references/repair-loop.md").read_text(encoding="utf-8")
        self.assertIn("carriedFrom", repair)
        self.assertIn("Proof read", (ROOT / "skills/field-test-fix/SKILL.md").read_text(encoding="utf-8"))

    def test_worktree_and_target_contracts(self):
        worktree = (ROOT / "skills/worktree/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("without `--base`", worktree)
        self.assertIn("`--existing`", worktree)
        self.assertIn("`--linked`", worktree)
        self.assertIn("--accept-task-input", worktree)
        self.assertIn("](references/checkout-scope.md)", worktree)
        self.assertIn(".worktreeinclude", worktree)
        self.assertIn("host-created", worktree)
        self.assertIn("Choose one owner per task", worktree)
        self.assertIn("--remove <branch>", worktree)
        self.assertIn("--keep-branch", worktree)
        for skill in ("intent-review-fix", "simplify-code"):
            self.assertIn("--existing", (ROOT / "skills" / skill / "SKILL.md").read_text(encoding="utf-8"))
        field_test = (ROOT / "skills/field-test/SKILL.md").read_text(encoding="utf-8")
        field_test_fix = (ROOT / "skills/field-test-fix/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("--checkout <path>", field_test)
        self.assertIn("--checkout <path>", field_test_fix)
        self.assertIn("--linked", field_test_fix)
        simplify = (ROOT / "skills/simplify-code/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("<target-sha>", simplify)
        self.assertIn("--clean", simplify)
        for path in (ROOT / "skills/to-plan/SKILL.md", ROOT / "skills/intent-review/references/report.md",
                     ROOT / "skills/intent-review/references/plan.md"):
            self.assertIn("both absolute paths under `<checkout>`", path.read_text(encoding="utf-8"))

        checkout_scope = (ROOT / "skills/worktree/references/checkout-scope.md").read_text(encoding="utf-8")
        self.assertIn("run_in_checkout.py", checkout_scope)
        self.assertIn("select_checkout.py", checkout_scope)
        self.assertIn("125", checkout_scope)
        self.assertIn("verify checkout state only", checkout_scope)
        self.assertIn("absolute paths", checkout_scope)
        self.assertIn("repo-relative user paths", checkout_scope)
        for term in ("Session checkout", "Active checkout", "Source checkout", "Outside Git"):
            self.assertEqual(checkout_scope.count(f"**{term}:**"), 1)
        for marker in ("--find", "--exclude <dir>", "--allow-exclude", "`run_in_checkout:`", "`$PWD`"):
            self.assertIn(marker, checkout_scope)
        self.assertIn("the active checkout when it has that branch or plan", checkout_scope)
        self.assertIn("host-created", checkout_scope)
        self.assertIn("explicit removal", checkout_scope)
        for skill in ("intent-review", "bug-review", "explain-me", "field-test"):
            with self.subTest(lookup_skill=skill):
                self.assertIn("lookup when the user names a branch",
                              (ROOT / "skills" / skill / "SKILL.md").read_text(encoding="utf-8"))
        self.assertIn("confirm with the user that it is the task's branch", worktree)
        self.assertIn("post-checkout hook", worktree)
        self.assertNotIn("changes nothing", worktree)
        implement = (ROOT / "skills/implement/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("other uncommitted planning docs", implement)
        self.assertIn("the task branch already selected in this session",
                      (ROOT / "skills/intent-review-fix/SKILL.md").read_text(encoding="utf-8"))

        for skill in ("implement", "implement-fix", "to-plan", "domain-modeling", "diagnosing-bugs",
                      "simplify-code", "intent-review", "intent-review-fix", "field-test",
                      "field-test-fix", "bug-review", "explain-me", "improve-codebase-architecture"):
            with self.subTest(checkout_scope_skill=skill):
                body = (ROOT / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn("../worktree/references/checkout-scope.md", body)
        for skill in ("brainstorming", "codebase-design"):
            with self.subTest(upstream_skill=skill):
                body = (ROOT / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
                self.assertNotIn("checkout-scope.md", body)
        # checkout-scope.md is the sole place for runner/addressing mechanics; no per-skill variants.
        for doc in (ROOT / "skills").rglob("*.md"):
            text = doc.read_text(encoding="utf-8")
            for forbidden in ("workdir", "git -C", "session.move", "EnterWorktree", "worktree_create",
                              "Switch the session", "switches when supported", "info/exclude",
                              "active checkout root"):
                self.assertNotIn(forbidden, text)

        self.assertIn("checked out in the main checkout", field_test_fix)
        self.assertIn("default branch", field_test_fix)
        self.assertIn("revision or `--checkout`", field_test_fix)

        target_table = (ROOT / "skills/intent-review/references/target.md").read_text(encoding="utf-8")
        self.assertIn("| None (working tree or branch) |", target_table)
        self.assertIn("| Branch `<b>` |", target_table)
        self.assertIn("per Checkout scope", target_table)
        self.assertIn("`None (working tree or branch)`", simplify)

        handoff = (ROOT / "skills/intent-review/references/handoff.md").read_text(encoding="utf-8")
        self.assertIn('`action: "protected"` requires `policy.status: "required"`', handoff)

        token_saver = (ROOT / "skills/token-saver/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("run no shell commands", token_saver)
        for forbidden in ("/tmp", "TMPDIR", "echo ", "cat ", "date "):
            self.assertNotIn(forbidden, token_saver)

    def test_field_test_fix_wrapper(self):
        text = (ROOT / "skills/field-test-fix/SKILL.md").read_text(encoding="utf-8")
        repair_loop = (ROOT / "skills/field-test-fix/references/repair-loop.md").read_text(encoding="utf-8")
        metadata, body = text.split("\n---\n", 1)
        for flag in ("--checkout <path>", "--verify-findings", "--max-rounds"):
            self.assertIn(flag, metadata)
        self.assertNotIn("--no-simplify", text)
        self.assertIn("Resolve the tested revision in `<source>` to a full commit `<tested commit>`", body)
        self.assertIn('Skill tool with "field-test"', body)
        self.assertIn('Skill tool with "diagnosing-bugs"', body)
        self.assertNotIn('Skill tool with "simplify-code"', body)
        self.assertIn("scratch/field-test-fix/", body)
        self.assertIn("scratch/field-test-fix/", repair_loop)
        self.assertIn("omit `patch_dir`", repair_loop)
        self.assertNotIn("verified run directory", repair_loop)
        for doc in (body, repair_loop):
            self.assertIn("Embedded repair", doc)
            self.assertRegex(doc, r'call the Skill tool with "diagnosing-bugs"')
            self.assertNotIn("instructed to follow `diagnosing-bugs`", doc)
            self.assertNotIn("anchored in a protected document", doc)

    def test_embedded_diagnosis_contract(self):
        skills = ROOT / "skills"
        diagnosis = (skills / "diagnosing-bugs/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("\n## Embedded repair\n", diagnosis)
        pointer = diagnosis.split("\n## Embedded repair\n", 1)[1].split("\n## ", 1)[0]
        self.assertIn("When another skill calls this skill", pointer)
        self.assertIn("](references/embedded-repair.md)", pointer)
        section = (skills / "diagnosing-bugs/references/embedded-repair.md").read_text(encoding="utf-8")
        self.assertIn("../../worktree/references/checkout-scope.md", section)
        for value in ("reproduced", "not reproduced", "blocked", "not applicable"):
            self.assertIn(value, section)
        for field in ("reproduction", "hypothesis", "changed_paths", "tests", "regression_test",
                      "evidence", "cleanup_status", "residual_risks", "blocked_reason", "proposed_remedy",
                      "patch_dir", "patch_path"):
            self.assertIn(field, section)
        for marker in ("Phase 7", "scripts/hitl-loop.template.sh"):
            self.assertIn(marker, section)
        for forbidden in ("intent-review", "--yolo", "handoff", "$ARGUMENTS", 'Skill tool with "worktree"'):
            self.assertNotIn(forbidden, section)
        phase7 = diagnosis.split("\n## Phase 7:", 1)[1]
        self.assertIn("(ignore if model-invoked by another skill)", phase7)
        self.assertIn("In standalone runs, always print the line;", phase7)

        intent_review_fix = (skills / "intent-review-fix/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Embedded repair", intent_review_fix)
        self.assertRegex(intent_review_fix, r'call the Skill tool with "diagnosing-bugs"')

    def test_field_test_skills_stay_independent_of_intent_review(self):
        for skill in ("field-test", "field-test-fix"):
            for path in sorted((ROOT / "skills" / skill).rglob("*.md")):
                with self.subTest(path=path.relative_to(ROOT)):
                    self.assertNotIn("intent-review", path.read_text(encoding="utf-8"))

    def test_simplify_code_only_called_by_implement(self):
        skills = ROOT / "skills"
        implement = (skills / "implement/SKILL.md").read_text(encoding="utf-8")
        metadata, body = implement.split("\n---\n", 1)
        self.assertIn("[--no-simplify]", metadata)
        self.assertIn("--no-simplify", body)
        self.assertNotIn("--simplify", implement)
        self.assertIn('Skill tool with "simplify-code"', body)
        for other in ("implement-fix", "intent-review-fix", "field-test-fix"):
            self.assertNotIn(f'Skill tool with "{other}"', body)

        for path in sorted(skills.glob("*/SKILL.md")):
            name = path.parent.name
            text = path.read_text(encoding="utf-8")
            with self.subTest(global_skill=name):
                self.assertNotIn("--simplify", text)
                if name != "implement":
                    self.assertNotIn('Skill tool with "simplify-code"', text)
                if name not in ("implement", "implement-fix"):
                    self.assertNotIn("--no-simplify", text)

        implement_fix = (skills / "implement-fix/SKILL.md").read_text(encoding="utf-8")
        metadata, body = implement_fix.split("\n---\n", 1)
        self.assertIn("[--no-simplify]", metadata)
        self.assertIn("keep `--no-simplify` for that call", body)
        self.assertNotIn('Skill tool with "simplify-code"', body)
        intent_call = [line for line in body.splitlines() if 'Skill tool with "intent-review-fix"' in line]
        self.assertTrue(intent_call)
        self.assertNotIn("--no-simplify", intent_call[0])

        for caller in ("intent-review-fix", "field-test-fix"):
            text = (skills / caller / "SKILL.md").read_text(encoding="utf-8")
            with self.subTest(caller=caller):
                self.assertNotIn("--no-simplify", text)
                self.assertNotIn("--simplify", text)
                self.assertNotIn('Skill tool with "simplify-code"', text)
                for other in ("implement", "implement-fix", "intent-review-fix", "field-test-fix"):
                    if other != caller:
                        self.assertNotIn(f'Skill tool with "{other}"', text)

    def test_explain_me_entry_point(self):
        skills = ROOT / "skills"
        text = (skills / "explain-me/SKILL.md").read_text(encoding="utf-8")
        metadata, body = text.split("\n---\n", 1)
        self.assertIn("(references/shell.html)", body)
        self.assertTrue((skills / "explain-me/references/shell.html").is_file())
        self.assertFalse((skills / "explain-me/references/explain.html").exists())
        self.assertIn("(references/diagrams.md)", body)
        self.assertTrue((skills / "explain-me/references/diagrams.md").is_file())
        self.assertIn("scripts/check_page.py", body)
        self.assertTrue((skills / "explain-me/scripts/check_page.py").is_file())
        shell = (skills / "explain-me/references/shell.html").read_text(encoding="utf-8")
        diagrams = (skills / "explain-me/references/diagrams.md").read_text(encoding="utf-8")
        for hook in (".box-ext", ".group-label", ".lane", ".state-start", ".state-end",
                     ".edge-back", ".edge-chip", ".delta-add", ".plan-bar", ".plan-bar-manual",
                     ".dot", "table.plane", ".key"):
            self.assertIn(hook, shell)
        self.assertIn("img-src data:", shell)
        self.assertIn(':root[data-theme="polar"]', shell)
        self.assertIn("--polar", body)
        self.assertIn("--zenburn", body)
        self.assertIn("--paper", body)
        for meta_phrase in ("Date", "Repository", "Target", "Basis", "uncommitted changes"):
            with self.subTest(meta_phrase=meta_phrase):
                self.assertIn(meta_phrase, body)
        texts = {
            "SKILL.md": text,
            "shell": shell,
            "diagrams": diagrams,
            "checker": (skills / "explain-me/scripts/check_page.py").read_text(encoding="utf-8"),
        }
        for leaked in ("captain", "first mate", "crew", "infinitary", "deep-space",
                       "answerShape", "closed fact", "state-end-in", "box-idle"):
            for name, body in texts.items():
                with self.subTest(leaked=leaked, source=name):
                    self.assertNotIn(leaked.lower(), body.lower())
        self.assertFalse((skills / "intent-review/references/explain.md").exists())

    def test_shared_shell_and_themes(self):
        shell_path = ROOT / "skills/explain-me/references/shell.html"
        self.assertTrue(shell_path.is_file())
        shell = shell_path.read_text(encoding="utf-8")
        for placeholder in ("{{TITLE}}", "{{META}}", "{{CONTENT}}"):
            self.assertIn(placeholder, shell)
        for marker in ("Shared HTML page shell", "Shared shell:"):
            self.assertIn(marker, shell)
        self.assertIn("No colored left-border accents.", shell)
        self.assertNotIn("border-left:", shell)
        self.assertNotIn("border-inline-start:", shell)
        for token in ("--line-accent:", "--line-ok:", "--line-warn:", "--line-danger:"):
            self.assertIn(token, shell)
        self.assertIn(".finding.critical, .finding.high { border-color: var(--line-danger); }", shell)
        for hook in (".answer", "dl.terms", ".split", ".callout", ".badge", ".loc", ".key",
                     ".meta", ".card", ".goals", ".checks", ".finding", ".facts",
                     "table.footprint", ".prompt", ".hint", ".ref"):
            self.assertIn(hook, shell)
        self.assertIn("default-src 'none'; style-src 'unsafe-inline'; img-src data:", shell)
        for selector in (':root[data-theme="polar"]', ':root[data-theme="paper"]'):
            self.assertGreaterEqual(shell.count(selector), 3)
        self.assertIn(':root[data-theme="polar"] body, :root[data-theme="paper"] body', shell)
        self.assertIn("background: radial-gradient", shell)
        paper_css = "\n".join(re.findall(r':root\[data-theme="paper"\]\s*\{([^}]*)\}', shell))
        for token in ("--line-accent:", "--line-ok:", "--line-warn:", "--line-danger:"):
            self.assertIn(token, paper_css)
        for color in ("#fbfbfa", "#1f2328", "#59636e", "#d8dee4", "#ffffff", "#f3f4f6",
                      "#1a7f37", "#dafbe1", "#9a6700", "#fff8c5", "#cf222e", "#ffebe9",
                      "#0969da", "#ddf4ff", "#0d1117", "#e6edf3", "#9198a1", "#30363d",
                      "#151b23", "#1f2630", "#3fb950", "#12261e", "#d29922", "#272115",
                      "#f85149", "#2d1416", "#4493f8", "#121d2f"):
            with self.subTest(color=color):
                self.assertIn(color, paper_css)

    def test_html_generation_has_no_vertical_accent_bars(self):
        for path in sorted((ROOT / "skills").rglob("*")):
            if path.suffix not in (".md", ".html"):
                continue
            if "improve-codebase-architecture" in path.parts:
                continue
            text = path.read_text(encoding="utf-8")
            for forbidden in ("border-left:", "border-inline-start:"):
                with self.subTest(path=path.relative_to(ROOT), forbidden=forbidden):
                    self.assertNotIn(forbidden, text)

    def test_intent_review_plan_output(self):
        skills = ROOT / "skills"
        plan = (skills / "intent-review/references/plan.md").read_text(encoding="utf-8")
        skill = (skills / "intent-review/SKILL.md").read_text(encoding="utf-8")
        self.assertFalse((skills / "intent-review/references/plan-report.html").exists())
        self.assert_shared_shell_refs(plan, "../../")
        self.assertNotIn("plan-report.html", plan)
        self.assertNotIn("## In plain words", plan)
        self.assert_theme_tokens(plan)
        for phrase in ("light content spine", "orientation", "readiness", "Goals, boundaries and fit",
                       "Checks", "Open questions", "next-session prompt"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, plan)
        self.assert_theme_tokens(skill, ("--zenburn", "--polar", "--paper"))

    def test_intent_review_review_output(self):
        skills = ROOT / "skills"
        report = (skills / "intent-review/references/report.md").read_text(encoding="utf-8")
        self.assertFalse((skills / "intent-review/references/report.html").exists())
        self.assert_shared_shell_refs(report, "../../")
        self.assertNotIn("report.html", report)
        self.assertNotIn("In plain words", report)
        self.assert_theme_tokens(report)
        headings = (
            "## Did it do what you asked?", "## Open questions", "## System footprint",
            "## Maintainability", "## Spotlight: where to look", "## What to do next",
        )
        for heading in headings:
            with self.subTest(heading=heading):
                self.assertIn(heading, report)
        positions = [report.index(heading) for heading in headings]
        self.assertEqual(positions, sorted(positions))
        hero = report.split("## Did it do what you asked?", 1)[0]
        for fact in ("Decision", "Confidence", "Why", "Human review", "Tests", "Test integrity",
                     "Impact and rollback", "Notes"):
            with self.subTest(fact=fact):
                self.assertIn(fact, hero)
        self.assertIn("| Category | What changes | Findings |", report)
        self.assertIn("→ Finding", report)
        self.assertIn("| Category | What changes | Findings |", report.split("## Spotlight", 1)[0])
        for phrase in ("What can go wrong", "How to check", "Fix", "Goals from:", "Plan checks"):
            self.assertIn(phrase, report)
        self.assertNotIn("Open questions", report.split("## What to do next", 1)[1])
        for path in (skills / "intent-review/references/review.md",
                     skills / "intent-review/references/target.md"):
            with self.subTest(path=path.name):
                text = path.read_text(encoding="utf-8")
                self.assertNotIn("Verdict `Notes`", text)
                self.assertNotIn("plain-language summary", text)

    def test_to_plan_html_output(self):
        skills = ROOT / "skills"
        skill = (skills / "to-plan/SKILL.md").read_text(encoding="utf-8")
        self.assertFalse((skills / "to-plan/references/plan.html").exists())
        self.assertNotIn("references/plan.html", skill)
        self.assert_shared_shell_refs(skill, "../")
        self.assert_theme_tokens(skill)
        for phrase in ("content-faithful", "same plan facts", "free presentation", "optional visuals"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)
        self.assertIn("## Authoring Rules", skill)
        self.assertIn("## Plan Template", skill)
        self.assertIn("- [ ] C1 (G1) Must work: <trigger or input -> observable outcome>", skill)
        self.assertIn("references/openspec.md", skill)

    def test_copy_install(self):
        scratch = ROOT / "tmp"
        scratch.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as folder:
            skills = Path(folder) / "skills"
            shutil.copytree(ROOT / "skills", skills, symlinks=True)
            for retired in ("to-spec", "fix-review", "fix-test", "implement-and-fix"):
                self.assertFalse((skills / retired).exists())
            for script in ("intent-review-fix/scripts/validate.py", "worktree/scripts/select_checkout.py",
                           "worktree/scripts/run_in_checkout.py"):
                self.assertTrue((skills / script).is_file())
            for skill in skills.iterdir():
                if skill.name.startswith("."):
                    continue
                body = (skill / "SKILL.md").read_text(encoding="utf-8")
                self.assertTrue(body.startswith(f"---\nname: {skill.name}\n"))
                self.assertIn("\ndescription: ", body.split("\n---", 1)[0])
            for doc in skills.rglob("*.md"):
                prose = re.sub(r"^(`{3,})[^\n]*\n.*?^\1\s*$", "", doc.read_text(encoding="utf-8"),
                               flags=re.M | re.S)
                for ref in re.findall(r"\]\(([^()]+?\.(?:md|html|py))\)", prose):
                    if "://" in ref:
                        continue
                    target = (doc.parent / ref).resolve()
                    self.assertTrue(target.is_relative_to(skills) and target.is_file(), (doc, ref))

    def test_read_only_install_without_site_packages(self):
        scratch = ROOT / "tmp"
        scratch.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch, prefix="read only ") as folder:
            install = Path(folder) / "scripts"
            install.mkdir()
            for source in (ROOT / "skills").glob("*/scripts/*.py"):
                script = install / source.name
                shutil.copyfile(source, script)
                script.chmod(0o444)
            install.chmod(0o555)
            try:
                for script in install.glob("*.py"):
                    result = subprocess.run(
                        [sys.executable, "-I", "-S", "-B", "-X", "utf8", script, "--help"],
                        cwd=folder, capture_output=True, encoding="utf-8")
                    self.assertEqual(result.returncode, 0, result.stderr)
            finally:
                install.chmod(0o755)

    def test_bug_review_example_renders_as_markdown(self):
        text = (ROOT / "skills/bug-review/SKILL.md").read_text(encoding="utf-8")
        example = text.split("Example:\n", 1)[1].strip()
        self.assertNotIn("```", example)
        title, explanation, location = example.split("\n\n")
        self.assertRegex(title, r"^\*\*\[P[0-3]\] .+\*\*$")
        self.assertTrue(explanation)
        self.assertIn("`", location)

    def test_bug_review_evidence_and_upstream_fallback(self):
        text = (ROOT / "skills/bug-review/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("inspecting call sites and relevant tests", text)
        base_rule = next(line for line in text.splitlines() if line.startswith("- `--base <branch>`"))
        self.assertIn("branch.<branch>.remote", base_rule)
        self.assertIn("branch.<branch>.merge", base_rule)
        self.assertIn("without creating branches or fetching", base_rule)
