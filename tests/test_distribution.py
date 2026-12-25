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
        for skill in ("implement", "to-plan", "tdd", "fix-review", "diagnosing-bugs",
                      "simplify-code", "grilling", "codebase-design", "domain-modeling"):
            with self.subTest(skill=skill):
                folder = skills / skill
                text = (folder / "SKILL.md").read_text(encoding="utf-8")
                links = re.findall(r"\]\(([^)]+technical-decisions\.md)\)", text)
                self.assertEqual([(folder / link).resolve() for link in links], [reference])
                self.assertNotIn(rule, text)

    def test_interview_entry_points(self):
        def body(name):
            text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            return text.split("\n---\n", 1)[1]

        with_docs = body("grill-with-docs")
        self.assertEqual(body("brainstorming-with-docs"), with_docs)
        for name, targets in (("brainstorming", ["grilling"]),
                              ("grill-with-docs", ["grilling", "domain-modeling"])):
            with self.subTest(skill=name):
                links = re.findall(r"\]\(\.\./([^/]+)/SKILL\.md\)", body(name))
                self.assertEqual(links, targets)

    def test_independent_cleanup_entry_points(self):
        skills = ROOT / "skills"
        for caller, other in (("implement", "fix-review"), ("fix-review", "implement")):
            with self.subTest(caller=caller):
                text = (skills / caller / "SKILL.md").read_text(encoding="utf-8")
                metadata, body = text.split("\n---\n", 1)
                self.assertIn("[--no-simplify]", metadata)
                self.assertIn("--no-simplify", body)
                self.assertNotIn("--simplify", text)
                self.assertIn("(../simplify-code/SKILL.md)", body)
                self.assertNotIn(f"(../{other}/SKILL.md)", body)

    def test_explain_me_entry_point(self):
        skills = ROOT / "skills"
        text = (skills / "explain-me/SKILL.md").read_text(encoding="utf-8")
        metadata, body = text.split("\n---\n", 1)
        self.assertIn("\ndisable-model-invocation: true", metadata)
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
