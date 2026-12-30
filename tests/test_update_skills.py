import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT_SOURCE = ROOT / "skills/update-skills/scripts/update_skills.py"
PYTHON = [sys.executable, "-I", "-S", "-B", "-X", "utf8"]


class UpdateSkillsTests(unittest.TestCase):
    def setUp(self):
        scratch = ROOT / "tmp"
        scratch.mkdir(exist_ok=True)
        directory = tempfile.TemporaryDirectory(dir=scratch, prefix="update skills ")
        self.addCleanup(directory.cleanup)
        self.base = Path(directory.name)
        self.env = dict(os.environ)
        self.env["GIT_CEILING_DIRECTORIES"] = str(ROOT / "tmp")
        self.origin = self.base / "origin.git"
        self.seed = self.base / "seed"
        self.clone_dir = self.base / "clone"
        self.git(self.base, "init", "-q", "--bare", str(self.origin))
        self.git(self.base, "init", "-q", "-b", "main", str(self.seed))
        self.git(self.seed, "config", "user.name", "Test")
        self.git(self.seed, "config", "user.email", "test@example.org")
        script = self.seed / "skills/update-skills/scripts/update_skills.py"
        script.parent.mkdir(parents=True)
        shutil.copyfile(SCRIPT_SOURCE, script)
        (self.seed / "marker.txt").write_text("one", encoding="utf-8")
        self.write_version("0.1.0")
        self.commit("initial")
        self.git(self.seed, "remote", "add", "origin", str(self.origin))
        self.git(self.seed, "push", "-q", "-u", "origin", "main")
        self.tag("v0.1.0")
        self.git(self.origin, "symbolic-ref", "HEAD", "refs/heads/main")
        self.git(self.base, "clone", "-q", str(self.origin), str(self.clone_dir))
        self.script = self.clone_dir / "skills/update-skills/scripts/update_skills.py"

    def git(self, cwd, *args):
        return subprocess.check_output(["git", *args], cwd=str(cwd), text=True).strip()

    def write_version(self, version):
        path = self.seed / ".claude-plugin/plugin.json"
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps({"name": "skills", "version": version}), encoding="utf-8")

    def commit(self, message):
        self.git(self.seed, "add", "-A")
        self.git(self.seed, "commit", "-qm", message)

    def tag(self, tag):
        self.git(self.seed, "tag", "-a", tag, "-m", tag)
        self.git(self.seed, "push", "-q", "origin", "--tags")

    def publish(self, version, marker):
        self.write_version(version)
        (self.seed / "marker.txt").write_text(marker, encoding="utf-8")
        self.commit(f"release {version}")
        self.git(self.seed, "push", "-q", "origin", "main")
        self.tag(f"v{version}")

    def run_update(self, *args):
        return subprocess.run(
            [*PYTHON, str(self.script), *args],
            cwd=str(self.base),
            env=self.env,
            capture_output=True,
            encoding="utf-8",
        )

    def ok(self, *args):
        result = self.run_update(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def test_updates_to_latest_release_tag(self):
        self.publish("0.2.0", "two")
        result = self.ok()
        self.assertIn("Updated v0.1.0 -> v0.2.0", result.stdout)
        self.assertIn("v0.2.0", result.stdout)
        self.assertEqual(
            self.git(self.clone_dir, "rev-parse", "HEAD"),
            self.git(self.seed, "rev-parse", "v0.2.0^{commit}"),
        )
        self.assertEqual((self.clone_dir / "marker.txt").read_text(), "two")
        detached = subprocess.run(
            ["git", "symbolic-ref", "-q", "HEAD"], cwd=str(self.clone_dir)
        )
        self.assertNotEqual(detached.returncode, 0)
        again = self.ok()
        self.assertIn("Already at v0.2.0", again.stdout)

    def test_same_version_does_not_switch_commits(self):
        (self.seed / "README.md").write_text("unreleased docs", encoding="utf-8")
        self.commit("unreleased docs")
        self.git(self.seed, "push", "-q", "origin", "main")
        self.git(self.clone_dir, "fetch", "-q", "origin", "main")
        self.git(self.clone_dir, "merge", "--ff-only", "-q", "origin/main")
        head = self.git(self.clone_dir, "rev-parse", "HEAD")
        result = self.ok()
        self.assertIn("Already at v0.1.0", result.stdout)
        self.assertEqual(self.git(self.clone_dir, "rev-parse", "HEAD"), head)

    def test_dirty_and_untracked_worktree_refuse(self):
        (self.clone_dir / "marker.txt").write_text("local", encoding="utf-8")
        failed = self.run_update()
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("local changes", failed.stderr)
        self.git(self.clone_dir, "checkout", "--", "marker.txt")
        (self.clone_dir / "untracked.txt").write_text("x", encoding="utf-8")
        failed = self.run_update()
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("untracked", failed.stderr)
        self.git(self.clone_dir, "clean", "-fq")

    def test_explicit_tag_and_downgrade(self):
        self.publish("0.2.0", "two")
        up = self.ok("--tag", "v0.2.0")
        self.assertIn("Updated v0.1.0 -> v0.2.0", up.stdout)
        down = self.ok("--tag", "v0.1.0")
        self.assertIn("Updated v0.2.0 -> v0.1.0", down.stdout)
        self.assertEqual(
            self.git(self.clone_dir, "rev-parse", "HEAD"),
            self.git(self.seed, "rev-parse", "v0.1.0^{commit}"),
        )

    def test_local_newer_than_latest_tag_refuses_downgrade(self):
        self.publish("0.2.0", "two")
        self.write_version("0.3.0")
        self.commit("unreleased 0.3.0")
        self.git(self.seed, "push", "-q", "origin", "main")
        self.git(self.clone_dir, "fetch", "-q", "origin", "main")
        self.git(self.clone_dir, "merge", "--ff-only", "-q", "origin/main")
        head = self.git(self.clone_dir, "rev-parse", "HEAD")
        failed = self.run_update()
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("refusing to downgrade", failed.stderr)
        self.assertEqual(self.git(self.clone_dir, "rev-parse", "HEAD"), head)

    def test_missing_tag_fails(self):
        failed = self.run_update("--tag", "v9.9.9")
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("does not exist", failed.stderr)


if __name__ == "__main__":
    unittest.main()
