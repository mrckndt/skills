import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class DistributionTests(unittest.TestCase):
    def test_catalogs(self):
        versions = set()
        for host in ("claude", "cursor"):
            folder = ROOT / f".{host}-plugin"
            plugin = json.loads((folder / "plugin.json").read_bytes())
            listing = json.loads((folder / "marketplace.json").read_bytes())["plugins"][0]
            self.assertEqual(plugin["name"], listing["name"])
            versions.add(plugin["version"])
            for item in (listing, plugin):
                self.assertNotIn("to-spec", item["description"])
                self.assertIn("worktree", item["description"])
        self.assertEqual(len(versions), 1)

    def test_shared_technical_decisions(self):
        skills = ROOT / "skills"
        reference = skills / "codebase-design/references/technical-decisions.md"
        rule = reference.read_text(encoding="utf-8").strip()
        self.assertTrue(rule.startswith("When making technical decisions,"))
        for skill in ("implement", "implement-and-fix", "to-plan", "tdd", "fix-review", "diagnosing-bugs",
                      "simplify-code", "brainstorming", "codebase-design", "domain-modeling",
                      "improve-codebase-architecture", "field-test", "field-test-and-fix"):
            with self.subTest(skill=skill):
                folder = skills / skill
                text = (folder / "SKILL.md").read_text(encoding="utf-8")
                links = re.findall(r"\]\(([^)]+technical-decisions\.md)\)", text)
                self.assertEqual([(folder / link).resolve() for link in links], [reference])
                self.assertNotIn(rule, text)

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
        for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
            frontmatter = path.read_text(encoding="utf-8").split("\n---\n", 1)[0]
            match = re.search(r"^description: (.+)$", frontmatter, re.M)
            with self.subTest(skill=path.parent.name):
                self.assertIsNotNone(match)
                description = match.group(1).strip()
                if len(description) >= 2 and description[0] == description[-1] and description[0] in "\"'":
                    description = description[1:-1]
                self.assertTrue(description)
                self.assertLessEqual(len(description), 1024)
                if "disable-model-invocation: true" in frontmatter:
                    self.assertIn("Manual invocation only.", description)
                else:
                    self.assertRegex(description, r"(?i)use (only )?when")

    def test_argument_hints_for_skills_using_arguments(self):
        for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
            text = path.read_text(encoding="utf-8")
            metadata, body = text.split("\n---\n", 1)
            with self.subTest(skill=path.parent.name):
                if "$ARGUMENTS" in body:
                    self.assertRegex(metadata, r"(?m)^argument-hint: .+$")

    def test_cross_skill_calls_use_skill_tool(self):
        skills = ROOT / "skills"
        callers = {
            "brainstorming-with-docs": {"brainstorming", "domain-modeling"},
            "diagnosing-bugs": {"worktree"},
            "domain-modeling": {"worktree"},
            "field-test-and-fix": {"diagnosing-bugs", "field-test", "simplify-code", "worktree"},
            "fix-review": {"diagnosing-bugs", "intent-review", "simplify-code", "worktree"},
            "implement": {"simplify-code", "tdd", "worktree"},
            "implement-and-fix": {"fix-review", "implement"},
            "improve-codebase-architecture": {"brainstorming", "codebase-design", "domain-modeling"},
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

    def test_implement_and_fix_wrapper(self):
        text = (ROOT / "skills/implement-and-fix/SKILL.md").read_text(encoding="utf-8")
        metadata, body = text.split("\n---\n", 1)
        for flag in ("--no-simplify", "--yolo", "--max-rounds"):
            self.assertIn(flag, metadata)
        self.assertIn('Skill tool with "implement"', body)
        self.assertIn('Skill tool with "fix-review"', body)

    def test_field_test_and_fix_wrapper(self):
        text = (ROOT / "skills/field-test-and-fix/SKILL.md").read_text(encoding="utf-8")
        metadata, body = text.split("\n---\n", 1)
        for flag in ("--verify-findings", "--max-rounds", "--no-simplify"):
            self.assertIn(flag, metadata)
        self.assertIn('Skill tool with "field-test"', body)
        self.assertIn('Skill tool with "diagnosing-bugs"', body)
        self.assertIn('Skill tool with "simplify-code"', body)

    def test_embedded_diagnosis_contract(self):
        skills = ROOT / "skills"
        diagnosis = (skills / "diagnosing-bugs/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("\n## Embedded repair\n", diagnosis)
        section = diagnosis.split("\n## Embedded repair\n", 1)[1].split("\n## ", 1)[0]
        for value in ("reproduced", "not reproduced", "blocked", "not applicable"):
            self.assertIn(value, section)
        for field in ("reproduction", "hypothesis", "changed_paths", "tests", "regression_test",
                      "evidence", "cleanup_status", "residual_risks", "blocked_reason", "proposed_remedy",
                      "patch_dir", "patch_path"):
            self.assertIn(field, section)
        for required in ("replaces standalone rules", "never call `worktree`", "Never ask the user",
                         "in place of `<REDACTED>`", "brief explicitly authorizes static proof",
                         "Never ask the user or use `scripts/hitl-loop.template.sh`"):
            self.assertIn(required, section)
        self.assertIn("Phase 7", section)
        for forbidden in ("intent-review", "--yolo", "handoff"):
            self.assertNotIn(forbidden, section)

        fix_review = (skills / "fix-review/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Embedded repair", fix_review)
        self.assertIn('Skill tool with "diagnosing-bugs"', fix_review)

        repair_loop = (skills / "field-test-and-fix/references/repair-loop.md").read_text(encoding="utf-8")
        self.assertIn("Embedded repair", repair_loop)
        self.assertIn('Skill tool with "diagnosing-bugs"', repair_loop)
        for preserved in ("Repair blocked", "Unconfirmed", "case ids", "cleanup manifest",
                          "Source of Truth or README/user-doc edits",
                          "../../field-test/references/execution.md", "`patch_dir`", "git check-ignore -q"):
            self.assertIn(preserved, repair_loop)

    def test_field_test_skills_stay_independent_of_intent_review(self):
        for skill in ("field-test", "field-test-and-fix"):
            for path in sorted((ROOT / "skills" / skill).rglob("*.md")):
                with self.subTest(path=path.relative_to(ROOT)):
                    self.assertNotIn("intent-review", path.read_text(encoding="utf-8"))

    def test_independent_cleanup_entry_points(self):
        skills = ROOT / "skills"
        for caller, other in (("implement", "fix-review"), ("fix-review", "implement")):
            with self.subTest(caller=caller):
                text = (skills / caller / "SKILL.md").read_text(encoding="utf-8")
                metadata, body = text.split("\n---\n", 1)
                self.assertIn("[--no-simplify]", metadata)
                self.assertIn("--no-simplify", body)
                self.assertNotIn("--simplify", text)
                self.assertIn('Skill tool with "simplify-code"', body)
                self.assertNotIn(f'Skill tool with "{other}"', body)

    def test_explain_me_entry_point(self):
        skills = ROOT / "skills"
        text = (skills / "explain-me/SKILL.md").read_text(encoding="utf-8")
        metadata, body = text.split("\n---\n", 1)
        self.assertIn("(references/explain.html)", body)
        self.assertTrue((skills / "explain-me/references/explain.html").is_file())
        self.assertFalse((skills / "intent-review/references/explain.md").exists())

    def test_copy_install(self):
        scratch = ROOT / "tmp"
        scratch.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as folder:
            skills = Path(folder) / "skills"
            shutil.copytree(ROOT / "skills", skills, symlinks=True)
            self.assertFalse((skills / "to-spec").exists())
            for script in ("fix-review/scripts/validate.py", "worktree/scripts/select_checkout.py"):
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
