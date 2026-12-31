import os
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "skills/worktree/scripts/select_checkout.py"
RUNNER = ROOT / "skills/worktree/scripts/run_in_checkout.py"
PYTHON = [sys.executable, "-I", "-S", "-B", "-X", "utf8"]
GIT_LOCATION_VARS = runpy.run_path(str(TOOL))["GIT_LOCATION_VARS"]

# Keep every Git command inside the disposable repositories, even when run from a hook.
for variable in GIT_LOCATION_VARS:
    os.environ.pop(variable, None)
os.environ["GIT_CEILING_DIRECTORIES"] = str(ROOT / "tmp")


class CheckoutTests(unittest.TestCase):
    def setUp(self):
        scratch = ROOT / "tmp"
        scratch.mkdir(exist_ok=True)
        directory = tempfile.TemporaryDirectory(dir=scratch, prefix="task repo ")
        self.addCleanup(directory.cleanup)
        self.repo = Path(directory.name)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.org")
        self.git("commit", "--allow-empty", "-qm", "baseline")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, text=True).strip()

    def select(self, *args, cwd=None, fails=False, allow_exclude=True):
        if allow_exclude:
            args += ("--allow-exclude",)
        result = subprocess.run([*PYTHON, TOOL, *args], cwd=cwd or self.repo,
                                capture_output=True, encoding="utf-8")
        if fails:
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(result.stdout)
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        return Path(result.stdout.strip())

    def remove(self, branch, *args, cwd=None, fails=False):
        result = subprocess.run([*PYTHON, TOOL, "--remove", branch, *args], cwd=cwd or self.repo,
                                capture_output=True, encoding="utf-8")
        if fails:
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(result.stdout)
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_two_tasks_resume_without_moving_dirty_work(self):
        first = self.select("one")
        (first / "plan.md").write_text("not committed")
        second = self.select("two")
        self.assertEqual(first, self.repo / ".worktrees/one")
        self.assertEqual(self.select("one"), first)
        self.assertEqual(self.select("one", cwd=first), first)
        self.assertFalse((second / "plan.md").exists())
        self.assertEqual((first / "plan.md").read_text(), "not committed")
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual(self.git("branch", "--show-current"), "main")
        self.assertIn("--base", self.select("three", cwd=second, fails=True))

    def test_custom_path_and_existing_branch(self):
        self.git("branch", "topic/export")
        args = ("export", "--branch", "topic/export", "--directory", ".tasks")
        checkout = self.select(*args)
        self.assertEqual(checkout, self.repo / ".tasks/export")
        self.assertEqual(self.select(*args), checkout)
        self.assertIn("base", self.select(*args, "--base", "main", fails=True))

    def test_existing_local_branch_without_checkout_and_base_conflict(self):
        self.git("branch", "feat/export")
        self.assertIn("Branch already exists", self.select("export", fails=True))
        self.assertFalse((self.repo / ".worktrees/export").exists())

        self.git("branch", "fix/export")
        self.git("switch", "-qc", "feat/other")
        error = self.select("export", "--branch", "fix/export", "--base", "main", fails=True)
        self.assertIn("Existing branch and explicit base conflict", error)
        self.assertFalse((self.repo / ".worktrees/export").exists())

        checkout = self.select("export", "--branch", "fix/export")
        self.assertEqual(checkout, self.repo / ".worktrees/export")
        self.assertEqual(self.git("-C", checkout, "branch", "--show-current"), "fix/export")

    def test_stale_registration_cannot_resume_a_different_repo_on_the_same_branch(self):
        task = self.select("export")
        task.rename(task.with_name("original"))
        self.git("init", "-q", "-b", "feat/export", task)
        (task / "plan.md").write_text("unrelated")
        for args in (("export",), ("renamed", "--plan", "plan.md")):
            with self.subTest(args=args):
                self.assertIn("repository", self.select(*args, fails=True))
        self.assertFalse(self.git("branch", "--list", "feat/renamed"))

    def test_openspec_folder_can_resume_its_custom_checkout(self):
        task = self.select("export", "--branch", "topic/export")
        change = "openspec/changes/export"
        (task / change).mkdir(parents=True)
        (task / change / "tasks.md").write_text("- [ ] 1.1 Export all rows\n")
        self.assertEqual(self.select("export", "--plan", change), task)
        self.assertFalse(self.git("branch", "--list", "feat/export"))

    def test_remote_only_task_uses_the_fetched_tip_without_fetching(self):
        self.git("remote", "add", "origin", ".")
        self.git("update-ref", "refs/remotes/origin/feat/export", "HEAD")
        self.git("commit", "--allow-empty", "-qm", "different local tip")
        args = ("export", "--branch", "feat/export")
        self.assertIn("base", self.select(*args, "--base", "main", fails=True))
        checkout = self.select(*args)
        self.assertEqual(self.git("-C", checkout, "rev-parse", "HEAD"),
                         self.git("rev-parse", "origin/feat/export"))
        self.assertEqual(self.git("-C", checkout, "rev-parse", "--abbrev-ref", "@{u}"),
                         "origin/feat/export")

    def test_ambiguous_remotes_never_create_a_branch(self):
        for remote in ("origin", "team"):
            self.git("remote", "add", remote, ".")
            self.git("update-ref", f"refs/remotes/{remote}/feat/export", "HEAD")
        self.assertIn("remote", self.select("export", "--branch", "feat/export", fails=True))
        self.assertFalse(self.git("branch", "--list", "feat/export"))

    def test_renamed_plan_resumes_custom_branch_and_ambiguity_stops(self):
        first = self.select("export", "--branch", "topic/export")
        plan = "docs/plans/export-plan.md"
        (first / plan).parent.mkdir(parents=True)
        (first / plan).write_text("uncommitted")
        args = ("export-plan", "--plan", plan)
        self.assertEqual(self.select(*args), first)
        other = self.select("other")
        (other / plan).parent.mkdir(parents=True)
        (other / plan).touch()
        self.assertIn("Multiple", self.select(*args, fails=True))
        self.assertEqual(self.select(*args, "--branch", "topic/export"), first)
        self.assertFalse(self.git("branch", "--list", "feat/export-plan"))

    def test_missing_or_unsafe_plan_never_creates_a_checkout(self):
        for path in ("missing.md", "../outside", "/outside"):
            self.select("export", "--plan", path, fails=True)
        self.assertFalse(self.git("branch", "--list", "feat/export"))

    def test_workspace_absolute_inputs_are_normalized(self):
        task = self.select("export", "--branch", "topic/export")
        plan = task / "docs/plans/export.md"
        plan.parent.mkdir(parents=True)
        plan.write_text("# Export plan\n")
        self.assertEqual(self.select("export-plan", "--plan", str(plan)), task)
        (self.repo / "spec.md").write_text("spec\n")
        self.git("add", "spec.md")
        self.git("commit", "-qm", "spec")
        other = self.select("other", "--input", str(self.repo / "spec.md"))
        self.assertEqual(other, self.repo / ".worktrees/other")
        self.assertEqual((other / "spec.md").read_text(), "spec\n")
        error = self.select("outside", "--input", str(self.repo.parent / "outside.md"), fails=True)
        self.assertIn("workspace checkout", error)
        self.assertFalse(self.git("branch", "--list", "feat/outside"))

    def test_unrelated_feature_needs_explicit_base(self):
        self.git("switch", "-qc", "feat/unrelated")
        self.assertIn("--base", self.select("export", fails=True))
        self.assertEqual(self.select("export", "--base", "main"), self.repo / ".worktrees/export")

    def test_legacy_git_without_nul_worktree_listing(self):
        checkout = self.select("export")
        listing = subprocess.check_output(["git", "worktree", "list", "--porcelain"], cwd=self.repo)
        registered = runpy.run_path(str(TOOL))["registered"]
        unsupported = subprocess.CalledProcessError(129, "git worktree list --porcelain -z")
        with patch("subprocess.check_output", side_effect=[unsupported, listing]) as git:
            self.assertEqual(list(registered()), [
                (self.repo, "refs/heads/main"), (checkout, "refs/heads/feat/export"),
            ])
            self.assertNotIn("-z", git.call_args.args[0])
        malformed = listing.replace(b"task repo", b"task\nrepo")
        bare = b"worktree " + bytes(self.repo) + b"\nbare\n\n"
        with patch("subprocess.check_output", side_effect=[unsupported, bare + listing]):
            self.assertEqual(list(registered())[0], (self.repo, None))
        with patch("subprocess.check_output", side_effect=[unsupported, malformed]):
            with self.assertRaises(SystemExit):
                list(registered())
        with patch("subprocess.check_output", side_effect=subprocess.CalledProcessError(128, "git")):
            with self.assertRaises(subprocess.CalledProcessError):
                list(registered())

    def test_does_not_hide_unrelated_directories(self):
        (self.repo / "notes").mkdir()
        (self.repo / "notes" / "draft.md").touch()
        self.select("new-task", "--directory", "notes", fails=True)
        self.assertIn("notes", self.git("status", "--porcelain"))

    def test_shared_exclusion_cannot_hide_another_checkouts_draft(self):
        first = self.select("first")
        (first / "notes").mkdir()
        (first / "notes/draft.md").touch()
        exclude = self.repo / ".git/info/exclude"
        before = exclude.read_bytes()
        self.select("second", "--directory", "notes", fails=True)
        self.assertEqual(exclude.read_bytes(), before)
        self.assertIn("notes/draft.md", self.git("-C", first, "status", "--porcelain", "-uall"))
        self.assertFalse(self.git("branch", "--list", "feat/second"))
        self.assertEqual(self.select("second", "--directory", ".tasks"), self.repo / ".tasks/second")

    def test_unavailable_checkout_blocks_new_shared_exclusions_only(self):
        first = self.select("first")
        first.rename(first.with_name("moved"))
        self.select("second", "--directory", "notes", fails=True)
        self.assertFalse(self.git("branch", "--list", "feat/second"))
        self.assertEqual(self.select("second"), self.repo / ".worktrees/second")

    def test_external_checkout_requires_an_already_ignored_directory(self):
        with tempfile.TemporaryDirectory(dir=self.repo.parent) as sibling:
            self.git("worktree", "add", "-q", "--detach", sibling, "HEAD")
            self.assertIn("outside", self.select("export", fails=True))
            self.assertFalse(self.git("branch", "--list", "feat/export"))
            (self.repo / ".gitignore").write_text("/.worktrees/\n")
            self.assertEqual(self.select("export"), self.repo / ".worktrees/export")

    def test_session_docs_stay_with_the_task_that_owns_them(self):
        (self.repo / "GLOSSARY.md").write_text("old term")
        self.git("add", "GLOSSARY.md")
        self.git("commit", "-qm", "glossary")
        task = self.select("export")
        (self.repo / "GLOSSARY.md").write_text("new term")
        args = ("--input", "GLOSSARY.md")
        for slug in ("export", "other"):
            self.assertIn("dirty", self.select(slug, *args, fails=True))
        self.assertEqual((task / "GLOSSARY.md").read_text(), "old term")
        (task / "GLOSSARY.md").write_text("task term")
        (task / "decision.md").touch()
        self.assertEqual(self.select("export", *args, "--input", "decision.md", cwd=task), task)

    def test_resume_stops_on_inputs_that_changed_since_the_task_branched(self):
        def commit(text, checkout=self.repo):
            (checkout / "GLOSSARY.md").write_text(text)
            self.git("-C", checkout, "add", "GLOSSARY.md")
            self.git("-C", checkout, "commit", "-qm", text)

        commit("old term")
        task = self.select("export")
        args = ("export", "--input", "GLOSSARY.md")
        commit("task term", task)
        self.assertEqual(self.select(*args), task)
        commit("new term")
        self.assertIn("changed since", self.select(*args, fails=True))
        self.assertEqual(self.select(*args, "--accept-task-input"), task)
        self.assertEqual(self.select("export"), task)
        self.assertEqual(self.select(*args, cwd=task), task)
        commit("new term", task)
        self.assertEqual(self.select(*args), task)

    def test_default_worktrees_excluded_without_permission(self):
        exclude = self.repo / ".git/info/exclude"
        self.assertEqual(self.select("one", allow_exclude=False), self.repo / ".worktrees/one")
        self.assertTrue(exclude.read_text(encoding="utf-8").endswith("\n/.worktrees/\n"))
        self.assertEqual(subprocess.run(["git", "check-ignore", "-q", "--", ".worktrees/"],
                                        cwd=self.repo).returncode, 0)
        self.assertEqual(self.select("two", allow_exclude=False), self.repo / ".worktrees/two")
        self.assertEqual(exclude.read_text(encoding="utf-8").count("/.worktrees/"), 1)

    def test_worktreeinclude_copies_only_matching_gitignored_files(self):
        (self.repo / ".gitignore").write_text(".env\nlocal/\n*.secret\nsecret-dir/\n")
        (self.repo / ".worktreeinclude").write_text(
            ".env\nlocal/\n*.secret\n!nested/deep.secret\nunignored.txt\n")
        (self.repo / ".env").write_text("TOKEN=1\n")
        local = self.repo / "local"
        local.mkdir()
        (local / "file.conf").write_text("conf\n")
        (local / "space name.conf").write_text("space\n")
        nested = self.repo / "nested"
        nested.mkdir()
        (nested / "keep.secret").write_text("keep\n")
        (nested / "deep.secret").write_text("deep\n")
        (nested / "link.secret").symlink_to("../.env")
        (self.repo / "secret-dir").mkdir()
        (self.repo / "secret-dir/a.txt").write_text("other\n")
        (self.repo / "unignored.txt").write_text("unignored\n")
        (self.repo / "tracked.secret").write_text("committed\n")
        self.git("add", ".gitignore", ".worktreeinclude")
        self.git("add", "-f", "tracked.secret")
        self.git("commit", "-qm", "worktree include fixtures")
        (self.repo / "tracked.secret").write_text("dirty in main\n")

        checkout = self.select("export")
        self.assertEqual((checkout / ".env").read_text(), "TOKEN=1\n")
        self.assertEqual((checkout / "local/file.conf").read_text(), "conf\n")
        self.assertEqual((checkout / "local/space name.conf").read_text(), "space\n")
        self.assertEqual((checkout / "nested/keep.secret").read_text(), "keep\n")
        self.assertEqual(os.readlink(checkout / "nested/link.secret"), "../.env")
        self.assertEqual((checkout / "tracked.secret").read_text(), "committed\n")
        self.assertFalse((checkout / "nested/deep.secret").exists())
        self.assertFalse((checkout / "secret-dir/a.txt").exists())
        self.assertFalse((checkout / "unignored.txt").exists())
        self.assertEqual(self.git("-C", str(checkout), "status", "--porcelain"), "")

        (checkout / ".env").unlink()
        self.assertEqual(self.select("export"), checkout)
        self.assertFalse((checkout / ".env").exists())

    def test_worktreeinclude_requires_a_regular_file_before_creation(self):
        include = self.repo / ".worktreeinclude"
        (self.repo / "real-include").write_text(".env\n")
        include.symlink_to("real-include")
        error = self.select("export", fails=True)
        self.assertIn("regular file", error)
        include.unlink()
        include.mkdir()
        error = self.select("export", fails=True)
        self.assertIn("regular file", error)
        self.assertFalse((self.repo / ".worktrees/export").exists())
        self.assertFalse(self.git("branch", "--list", "feat/export"))

    def test_worktreeinclude_broad_pattern_skips_nested_checkout_directories(self):
        (self.repo / ".gitignore").write_text(".env\n")
        (self.repo / ".worktreeinclude").write_text("*\n**\n")
        (self.repo / ".env").write_text("TOKEN=1\n")
        self.git("add", ".gitignore", ".worktreeinclude")
        self.git("commit", "-qm", "broad include")
        first = self.select("first")
        second = self.select("second")
        for checkout in (first, second):
            with self.subTest(checkout=checkout):
                self.assertEqual((checkout / ".env").read_text(), "TOKEN=1\n")
                self.assertFalse((checkout / ".worktrees").exists())
                self.assertEqual(self.git("-C", str(checkout), "status", "--porcelain"), "")

    def test_worktreeinclude_requires_copied_paths_ignored_in_new_checkout(self):
        self.git("branch", "older")
        (self.repo / ".gitignore").write_text(".env\n")
        (self.repo / ".worktreeinclude").write_text(".env\n")
        (self.repo / ".env").write_text("TOKEN=1\n")
        self.git("add", ".gitignore", ".worktreeinclude")
        self.git("commit", "-qm", "ignore env")
        error = self.select("export", "--base", "older", fails=True)
        self.assertIn("not ignored in the new checkout", error)
        self.assertIn(".env", error)
        self.assertFalse((self.repo / ".worktrees/export").exists())
        self.assertFalse(self.git("branch", "--list", "feat/export"))

    def test_worktreeinclude_failure_removes_partial_checkout_and_new_branch(self):
        self.git("switch", "-qc", "older")
        (self.repo / "config").write_text("file at older base\n")
        self.git("add", "config")
        self.git("commit", "-qm", "older config file")
        self.git("switch", "-q", "main")
        (self.repo / ".gitignore").write_text("config/\n")
        (self.repo / ".worktreeinclude").write_text("config/secret\n")
        self.git("add", ".gitignore", ".worktreeinclude")
        self.git("commit", "-qm", "include config")
        (self.repo / "config").mkdir()
        (self.repo / "config/secret").write_text("secret\n")

        error = self.select("export", "--base", "older", fails=True)
        self.assertIn("over a file", error)
        self.assertFalse((self.repo / ".worktrees/export").exists())
        self.assertFalse(self.git("branch", "--list", "feat/export"))
        self.assertNotIn(".worktrees/export", self.git("worktree", "list"))

        error = self.select("existing", "--branch", "older", fails=True)
        self.assertIn("over a file", error)
        self.assertFalse((self.repo / ".worktrees/existing").exists())
        self.assertIn("older", self.git("branch", "--list", "older"))
        self.assertNotIn(".worktrees/existing", self.git("worktree", "list"))
        self.assertEqual(self.git("branch", "--show-current"), "main")

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root can read unreadable files")
    def test_worktreeinclude_unreadable_source_fails_before_creation(self):
        (self.repo / ".gitignore").write_text(".env\n")
        (self.repo / ".worktreeinclude").write_text(".env\n")
        (self.repo / ".env").write_text("TOKEN=1\n")
        self.git("add", ".gitignore", ".worktreeinclude")
        self.git("commit", "-qm", "include env")
        (self.repo / ".env").chmod(0)
        self.addCleanup((self.repo / ".env").chmod, 0o600)
        error = self.select("export", fails=True)
        self.assertIn("Could not read .worktreeinclude file", error)
        self.assertIn(".env", error)
        self.assertFalse((self.repo / ".worktrees/export").exists())
        self.assertFalse(self.git("branch", "--list", "feat/export"))

    def test_worktreeinclude_uses_main_root_when_creating_from_linked_checkout(self):
        (self.repo / ".gitignore").write_text(".env\n*.secret\n")
        (self.repo / ".worktreeinclude").write_text(".env\n")
        (self.repo / ".env").write_text("main token\n")
        self.git("add", ".gitignore", ".worktreeinclude")
        self.git("commit", "-qm", "include main env")
        first = self.select("first")
        (first / ".env").write_text("first token\n")
        (first / "only.secret").write_text("only first\n")
        (first / ".worktreeinclude").write_text(".env\nonly.secret\n")

        second = self.select("second", "--base", "main", cwd=first)
        self.assertEqual((second / ".env").read_text(), "main token\n")
        self.assertFalse((second / "only.secret").exists())
        self.assertEqual((first / ".env").read_text(), "first token\n")
        self.assertEqual((first / "only.secret").read_text(), "only first\n")
        self.assertEqual(self.git("-C", str(second), "status", "--porcelain"), "")

    def test_worktreeinclude_uncommitted_main_ignore_rule_rolls_back_target(self):
        (self.repo / ".worktreeinclude").write_text(".env\n")
        (self.repo / ".env").write_text("TOKEN=1\n")
        self.git("add", ".worktreeinclude")
        self.git("commit", "-qm", "include env")
        (self.repo / ".gitignore").write_text(".env\n")

        error = self.select("export", fails=True)
        self.assertIn("not ignored in the new checkout", error)
        self.assertIn(".env", error)
        self.assertFalse((self.repo / ".worktrees/export").exists())
        self.assertFalse(self.git("branch", "--list", "feat/export"))

    def test_worktreeinclude_keeps_existing_target_path_from_start_revision(self):
        (self.repo / "local").mkdir()
        (self.repo / "local/config").write_text("older committed\n")
        self.git("add", "local/config")
        self.git("commit", "-qm", "tracked config")
        self.git("branch", "older")
        self.git("rm", "-q", "local/config")
        self.git("commit", "-qm", "drop config")
        (self.repo / ".gitignore").write_text("local/\n")
        (self.repo / ".worktreeinclude").write_text("local/\n")
        self.git("add", ".gitignore", ".worktreeinclude")
        self.git("commit", "-qm", "ignore local")
        (self.repo / "local").mkdir()
        (self.repo / "local/config").write_text("main local\n")

        checkout = self.select("export", "--base", "older")
        self.assertEqual((checkout / "local/config").read_text(), "older committed\n")
        self.assertEqual(self.git("-C", str(checkout), "status", "--porcelain"), "")

    def test_worktreeinclude_parent_symlink_failure_leaves_other_worktrees_intact(self):
        self.git("switch", "-qc", "older")
        (self.repo / "target").write_text("base\n")
        (self.repo / "config").symlink_to("target")
        self.git("add", "target", "config")
        self.git("commit", "-qm", "older config symlink")
        self.git("switch", "-q", "main")
        (self.repo / ".gitignore").write_text("config/\n")
        (self.repo / ".worktreeinclude").write_text("config/secret\n")
        self.git("add", ".gitignore", ".worktreeinclude")
        self.git("commit", "-qm", "include config")
        (self.repo / "config").mkdir()
        (self.repo / "config/secret").write_text("secret\n")

        first = self.select("first")
        self.assertEqual((first / "config/secret").read_text(), "secret\n")
        error = self.select("broken", "--base", "older", fails=True)
        self.assertIn("across a symlink", error)
        self.assertFalse((self.repo / ".worktrees/broken").exists())
        self.assertFalse(self.git("branch", "--list", "feat/broken"))
        self.assertEqual((first / "config/secret").read_text(), "secret\n")
        self.assertEqual(self.git("-C", str(first), "status", "--porcelain"), "")

    def test_worktreeinclude_handles_option_like_path(self):
        (self.repo / ".gitignore").write_text("/-local\n")
        (self.repo / ".worktreeinclude").write_text("/-local\n")
        (self.repo / "-local").write_text("dash\n")
        self.git("add", ".gitignore", ".worktreeinclude")
        self.git("commit", "-qm", "include dash file")

        checkout = self.select("export")
        self.assertEqual((checkout / "-local").read_text(), "dash\n")
        self.assertEqual(self.git("-C", str(checkout), "status", "--porcelain"), "")

    def test_worktreeinclude_handles_newline_and_quote_paths(self):
        (self.repo / ".gitignore").write_text("local/\n")
        (self.repo / ".worktreeinclude").write_text("local/\n")
        local = self.repo / "local"
        local.mkdir()
        names = ("line\nbreak", 'quote"name')
        for name in names:
            (local / name).write_text(f"{name}\n")
        self.git("add", ".gitignore", ".worktreeinclude")
        self.git("commit", "-qm", "include local directory")

        checkout = self.select("export")
        for name in names:
            with self.subTest(name=name):
                self.assertEqual((checkout / "local" / name).read_text(), f"{name}\n")
        self.assertEqual(self.git("-C", str(checkout), "status", "--porcelain"), "")

    def test_worktreeinclude_keeps_existing_target_directory_and_symlink(self):
        (self.repo / "local/dir").mkdir(parents=True)
        (self.repo / "local/dir/committed.txt").write_text("older\n")
        (self.repo / "target.txt").write_text("target\n")
        (self.repo / "local/link").symlink_to("../target.txt")
        self.git("add", "local", "target.txt")
        self.git("commit", "-qm", "older local layout")
        self.git("branch", "older")
        self.git("rm", "-q", "-r", "local", "target.txt")
        self.git("commit", "-qm", "drop local layout")
        (self.repo / ".gitignore").write_text("local/\n")
        (self.repo / ".worktreeinclude").write_text("local/\n")
        self.git("add", ".gitignore", ".worktreeinclude")
        self.git("commit", "-qm", "ignore local")
        (self.repo / "local").mkdir()
        (self.repo / "local/dir").write_text("main file where target has dir\n")
        (self.repo / "local/link").write_text("main file where target has symlink\n")

        checkout = self.select("export", "--base", "older")
        self.assertEqual((checkout / "local/dir/committed.txt").read_text(), "older\n")
        self.assertEqual(os.readlink(checkout / "local/link"), "../target.txt")
        self.assertEqual(self.git("-C", str(checkout), "status", "--porcelain"), "")

    def test_worktreeinclude_hook_failure_mid_copy_rolls_back_copied_files(self):
        (self.repo / ".gitignore").write_text("*.secret\n")
        (self.repo / ".worktreeinclude").write_text("*.secret\n")
        (self.repo / "a.secret").write_text("a\n")
        (self.repo / "b.secret").write_text("b\n")
        self.git("add", ".gitignore", ".worktreeinclude")
        self.git("commit", "-qm", "include secrets")
        hook = self.repo / ".git/hooks/post-checkout"
        hook.parent.mkdir(exist_ok=True)
        hook.write_text('#!/bin/sh\nrm -f "../../b.secret"\n')
        hook.chmod(0o755)

        error = self.select("export", fails=True)
        self.assertIn("Could not copy .worktreeinclude path: b.secret", error)
        self.assertFalse((self.repo / ".worktrees/export").exists())
        self.assertFalse(self.git("branch", "--list", "feat/export"))
        self.assertNotIn(".worktrees/export", self.git("worktree", "list"))
        self.assertTrue((self.repo / "a.secret").is_file())

    def test_remove_deletes_clean_merged_checkout_and_branch(self):
        task = self.select("export")
        self.commit_file("export.txt", "rows\n", checkout=task)
        self.git("merge", "--no-ff", "-m", "merge export", "feat/export")

        output = self.remove("feat/export")
        self.assertIn(f"Removed checkout {task}.", output)
        self.assertIn("Deleted merged branch feat/export.", output)
        self.assertFalse(task.exists())
        self.assertEqual(self.git("branch", "--list", "feat/export"), "")
        self.assertNotIn(str(task), self.git("worktree", "list"))
        self.assertTrue((self.repo / "export.txt").is_file())

    def test_remove_keeps_unmerged_branch(self):
        task = self.select("export")
        self.commit_file("export.txt", "rows\n", checkout=task)

        output = self.remove("feat/export")
        self.assertIn(f"Removed checkout {task}.", output)
        self.assertIn("Kept branch feat/export: not merged into main.", output)
        self.assertFalse(task.exists())
        self.assertIn("feat/export", self.git("branch", "--list", "feat/export"))

    def test_remove_keep_branch_leaves_merged_branch(self):
        task = self.select("export")
        self.commit_file("export.txt", "rows\n", checkout=task)
        self.git("merge", "--no-ff", "-m", "merge export", "feat/export")

        output = self.remove("feat/export", "--keep-branch")
        self.assertIn(f"Removed checkout {task}.", output)
        self.assertIn("Kept branch feat/export (--keep-branch).", output)
        self.assertFalse(task.exists())
        self.assertIn("feat/export", self.git("branch", "--list", "feat/export"))

    def test_remove_refuses_dirty_checkout(self):
        task = self.select("export")
        (task / "draft.txt").write_text("pending\n")

        error = self.remove("feat/export", fails=True)
        self.assertIn("not clean", error)
        self.assertTrue((task / "draft.txt").is_file())
        self.assertIn(str(task), self.git("worktree", "list"))
        self.assertIn("feat/export", self.git("branch", "--list", "feat/export"))

    def test_remove_refuses_default_main_and_session_checkouts(self):
        error = self.remove("main", fails=True)
        self.assertIn("default branch", error)
        self.git("switch", "-qc", "feat/mainline")
        error = self.remove("feat/mainline", fails=True)
        self.assertIn("main checkout", error)
        self.assertEqual(self.git("branch", "--show-current"), "feat/mainline")
        self.git("switch", "-q", "main")
        task = self.select("export")
        subdir = task / "docs"
        subdir.mkdir()
        error = self.remove("feat/export", cwd=subdir, fails=True)
        self.assertIn("session checkout", error)
        self.assertTrue(task.is_dir())
        self.assertIn("feat/export", self.git("branch", "--list", "feat/export"))

    def test_remove_from_linked_checkout_leaves_it_and_other_worktrees_untouched(self):
        export = self.select("export")
        other = self.select("other")
        (other / "draft.txt").write_text("keep\n")
        self.commit_file("export.txt", "rows\n", checkout=export)
        self.git("merge", "--no-ff", "-m", "merge export", "feat/export")
        other_head = self.git("-C", other, "rev-parse", "HEAD")

        output = self.remove("feat/export", cwd=other)
        self.assertIn(f"Removed checkout {export}.", output)
        self.assertIn("Deleted merged branch feat/export.", output)
        self.assertFalse(export.exists())
        self.assertEqual(self.git("branch", "--list", "feat/export"), "")
        self.assertTrue(other.is_dir())
        self.assertEqual((other / "draft.txt").read_text(), "keep\n")
        self.assertEqual(self.git("-C", other, "rev-parse", "HEAD"), other_head)
        self.assertEqual(self.git("-C", other, "branch", "--show-current"), "feat/other")
        self.assertEqual(self.git("branch", "--show-current"), "main")

    def test_remove_refuses_locked_checkout(self):
        task = self.select("export")
        self.git("worktree", "lock", "--reason", "agent active", str(task))

        error = self.remove("feat/export", fails=True)
        self.assertIn("Could not remove checkout", error)
        self.assertTrue(task.is_dir())
        self.assertIn("feat/export", self.git("branch", "--list", "feat/export"))

        self.git("worktree", "unlock", str(task))
        output = self.remove("feat/export")
        self.assertIn(f"Removed checkout {task}.", output)
        self.assertFalse(task.exists())

    def test_remove_handles_branch_without_checkout(self):
        self.git("branch", "merged-branch")
        output = self.remove("merged-branch")
        self.assertIn("Deleted merged branch merged-branch.", output)
        self.assertEqual(self.git("branch", "--list", "merged-branch"), "")

        self.git("switch", "-qc", "unmerged-branch")
        self.commit_file("unmerged.txt", "pending\n")
        self.git("switch", "-q", "main")
        output = self.remove("unmerged-branch")
        self.assertIn("Kept branch unmerged-branch: not merged into main.", output)
        self.assertIn("unmerged-branch", self.git("branch", "--list", "unmerged-branch"))

        error = self.remove("missing-branch", fails=True)
        self.assertIn("No local branch named missing-branch.", error)
        error = self.remove("bad branch", fails=True)
        self.assertIn("Invalid branch name", error)

    def test_custom_directory_exclusion_needs_permission(self):
        exclude = self.repo / ".git/info/exclude"
        before = exclude.read_bytes()
        error = self.select("one", "--directory", ".tasks", fails=True, allow_exclude=False)
        self.assertIn("--allow-exclude", error)
        self.assertEqual(exclude.read_bytes(), before)
        self.assertFalse(self.git("branch", "--list", "feat/one"))
        self.assertFalse((self.repo / ".tasks").exists())
        checkout = self.select("one", "--directory", ".tasks", allow_exclude=True)
        self.assertEqual(checkout, self.repo / ".tasks/one")
        self.assertIn("/.tasks/", exclude.read_text(encoding="utf-8"))
        self.assertEqual(self.select("two", "--directory", ".tasks", allow_exclude=False),
                         self.repo / ".tasks/two")

    def test_matching_feature_checkout_stays_in_place(self):
        self.git("switch", "-qc", "cursor/workflows")
        self.assertEqual(self.select("workflows", "--branch", "cursor/workflows"), self.repo)
        self.assertFalse((self.repo / ".worktrees").exists())

    def test_refuses_collisions_unsafe_paths_and_dirty_inputs(self):
        (self.repo / ".worktrees/one").mkdir(parents=True)
        self.assertIn("exists", self.select("one", fails=True))
        self.assertIn("slug", self.select("", fails=True))
        self.select("../escape", fails=True)
        self.select("two", "--directory", "../outside", fails=True)
        (self.repo / "plan.md").write_text("pending")
        self.assertIn("dirty", self.select("two", "--input", "plan.md", fails=True))
        self.assertFalse((self.repo / ".worktrees/two").exists())

    def test_missing_input_is_named_without_creating_a_branch(self):
        for args in (("--plan", "docs/plans/x.md"), ("--input", "spec.md")):
            message = self.select("x", *args, fails=True)
            self.assertIn("not found", message)
            self.assertIn(args[1], message)
            self.assertNotIn("Traceback", message)
        self.assertFalse(self.git("branch", "--list", "feat/x"))

    def test_other_tasks_selected_from_a_linked_worktree_never_nest_or_move_session(self):
        first = self.select("one")
        second = self.select("two")
        self.assertEqual(self.select("two", cwd=first), second)
        # New task from a non-default linked checkout needs --base and lands under main root.
        self.assertIn("--base", self.select("three", cwd=first, fails=True))
        third = self.select("three", "--base", "main", cwd=first)
        self.assertEqual(third, self.repo / ".worktrees/three")
        self.assertEqual(self.git("-C", third, "rev-parse", "HEAD"), self.git("rev-parse", "main"))
        self.assertEqual(self.git("-C", third, "branch", "--show-current"), "feat/three")
        self.assertEqual(self.git("-C", first, "branch", "--show-current"), "feat/one")
        self.assertEqual(self.git("-C", self.repo, "branch", "--show-current"), "main")

    def test_session_subdirectory_and_source_inputs_used_for_selection(self):
        (self.repo / "GLOSSARY.md").write_text("baseline term")
        self.git("add", "GLOSSARY.md")
        self.git("commit", "-qm", "glossary")
        task = self.select("one")
        subdir = task / "docs" / "sub"
        subdir.mkdir(parents=True)
        # Session inside a linked worktree subdirectory: dirty input in that checkout is caught,
        # while main's clean copy is irrelevant to where the session is.
        (task / "GLOSSARY.md").write_text("uncommitted in session checkout")
        self.assertIn("dirty", self.select(
            "two", "--base", "main", "--input", "GLOSSARY.md", cwd=subdir, fails=True))
        self.assertEqual((self.repo / "GLOSSARY.md").read_text(), "baseline term")

        self.git("-C", task, "checkout", "--", "GLOSSARY.md")
        clean = self.select("two", "--base", "main", "--input", "GLOSSARY.md", cwd=subdir)
        self.assertEqual(clean, self.repo / ".worktrees/two")
        self.assertEqual((clean / "GLOSSARY.md").read_text(), "baseline term")

    def run_runner(self, checkout, *args, cwd=None, env=None):
        return subprocess.run(
            [*PYTHON, str(RUNNER), str(checkout), *args],
            cwd=cwd or self.repo, env=env, capture_output=True, encoding="utf-8")

    def test_runner_executes_in_target_checkout_from_any_caller_cwd(self):
        task = self.select("one")
        other = self.select("two")
        result = self.run_runner(
            task, "--", sys.executable, "-c", "import os; print(os.getcwd())", cwd=other)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), str(task.resolve()))
        shell = self.run_runner(task, "--branch", "feat/one", "--shell", "git rev-parse --show-toplevel")
        self.assertEqual(shell.returncode, 0, shell.stderr)
        self.assertEqual(shell.stdout.strip(), str(task.resolve()))

    def test_runner_verification_guards_exit_125_without_running_command(self):
        task = self.select("one")
        marker = task / "should-not-exist"
        commands = (
            ("--branch", "feat/wrong", "--", "touch", str(marker)),
            ("--head", "0" * 40, "--", "touch", str(marker)),
        )
        for args in commands:
            result = self.run_runner(task, *args)
            self.assertEqual(result.returncode, 125, result.stderr)
            self.assertFalse(marker.exists())
        self.git("commit", "--allow-empty", "-qm", "advance main")
        self.assertEqual(self.run_runner(
            task, "--head", self.git("rev-parse", "HEAD"), "--", "touch", str(marker)).returncode, 125)
        self.assertEqual(self.run_runner(self.repo / "missing", "--", "touch", str(marker)).returncode, 125)
        self.assertEqual(self.run_runner(self.repo, "--linked", "--", "touch", str(marker)).returncode, 125)
        self.assertEqual(self.run_runner(task, "--clean", "--", "git", "status").returncode, 0)
        (task / "dirty.txt").write_text("x")
        self.assertEqual(self.run_runner(task, "--clean", "--", "touch", str(marker)).returncode, 125)
        # A subdirectory of a checkout is rejected rather than silently running in its parent root.
        (task / "sub").mkdir()
        self.assertEqual(self.run_runner(task / "sub", "--", "touch", str(marker)).returncode, 125)
        self.assertFalse(marker.exists())

    def test_runner_returns_command_exit_status_and_allows_stay_on_main(self):
        self.assertEqual(self.run_runner(self.repo, "--branch", "main", "--clean",
                                         "--", sys.executable, "-c", "import sys; sys.exit(7)").returncode, 7)

    def test_runner_linked_check_uses_git_dir_and_common_dir(self):
        task = self.select("one")
        self.assertEqual(self.run_runner(task, "--linked", "--", sys.executable, "-c", "pass").returncode, 0)
        self.assertEqual(self.run_runner(self.repo, "--linked", "--", sys.executable, "-c", "pass").returncode, 125)
        is_linked = runpy.run_path(str(RUNNER))["is_linked"]
        self.assertTrue(is_linked(task.resolve()))
        self.assertFalse(is_linked(self.repo.resolve()))

    def test_runner_verify_only_mode_and_guard_edge_cases(self):
        task = self.select("one")
        head = self.git("-C", task, "rev-parse", "HEAD")
        ok = self.run_runner(task, "--linked", "--branch", "feat/one", "--head", head, "--clean")
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertEqual(ok.stdout, "")
        self.assertEqual(self.run_runner(task, "--branch", "feat/wrong").returncode, 125)
        self.assertEqual(self.run_runner(self.repo, "--linked").returncode, 125)
        both = self.run_runner(task, "--shell", "true", "--", "true")
        self.assertEqual(both.returncode, 2)
        empty_sep = self.run_runner(task, "--")
        self.assertEqual(empty_sep.returncode, 2)

        for option_like in ("--all", "-q", "--show-toplevel"):
            self.assertEqual(self.run_runner(task, f"--head={option_like}").returncode, 125)

        self.git("-C", task, "config", "status.showUntrackedFiles", "no")
        (task / "untracked.txt").write_text("x")
        self.assertEqual(self.run_runner(task, "--clean").returncode, 125)

    def test_select_linked_refuses_main_checkout_and_accepts_linked_worktree(self):
        self.git("switch", "-qc", "fix/export")
        error = self.select("export", "--branch", "fix/export", "--linked", fails=True)
        self.assertIn("main checkout", error)
        error_with_base = self.select("export", "--branch", "fix/export", "--base", "main", "--linked", fails=True)
        self.assertIn("main checkout", error_with_base)
        self.git("switch", "-q", "main")
        checkout = self.select("export", "--branch", "fix/export", "--linked")
        self.assertEqual(checkout, self.repo / ".worktrees/export")
        self.assertEqual(self.select("export", "--branch", "fix/export", "--linked"), checkout)

    def test_explicit_worktree_plan_paths_resume_owner_unambiguously(self):
        plan_rel = "docs/plans/export.md"
        (self.repo / plan_rel).parent.mkdir(parents=True)
        (self.repo / plan_rel).write_text("main plan\n")
        self.git("add", plan_rel)
        self.git("commit", "-qm", "plan on main")
        first = self.select("export", "--branch", "topic/export")
        second = self.select("other")
        (first / plan_rel).write_text("first plan\n")
        (first / "notes.md").write_text("first notes\n")
        (second / plan_rel).write_text("second plan\n")

        self.assertEqual(self.select("export-plan", "--plan", str(first / plan_rel)), first)
        self.assertEqual(
            self.select("export-plan", "--plan", ".worktrees/export/docs/plans/export.md",
                        "--input", ".worktrees/export/notes.md"),
            first,
        )
        self.assertIn("conflict", self.select(
            "export-plan", "--plan", str(first / plan_rel), "--branch", "feat/other", fails=True))
        self.assertIn("conflict", self.select(
            "export-plan", "--plan", str(first / plan_rel), "--branch", "feat/unrelated", fails=True))
        self.assertFalse(self.git("branch", "--list", "feat/export-plan"))
        self.assertFalse(self.git("branch", "--list", "feat/unrelated"))

    def test_absolute_input_crossing_symlink_inside_checkout_is_rejected(self):
        (self.repo / "real.md").write_text("real\n")
        (self.repo / "link.md").symlink_to(self.repo / "real.md")
        self.assertIn("symlink", self.select("sym", "--input", str(self.repo / "link.md"), fails=True))

        task = self.select("export", "--branch", "topic/export")
        other = self.select("other")
        (task / "real.md").write_text("real\n")
        (task / "link.md").symlink_to(task / "real.md")
        (task / "dir-link").symlink_to(other)
        (other / "target.md").write_text("target\n")
        self.assertIn("symlink", self.select("sym-file", "--input", str(task / "link.md"), fails=True))
        self.assertIn("symlink", self.select("sym-dir", "--input", str(task / "dir-link/target.md"), fails=True))
        self.assertFalse(self.git("branch", "--list", "feat/sym"))
        self.assertFalse(self.git("branch", "--list", "feat/sym-file"))
        self.assertFalse(self.git("branch", "--list", "feat/sym-dir"))

    def test_existing_flag_requires_local_branch(self):
        error = self.select("missing", "--branch", "feat/missing", "--existing", fails=True)
        self.assertIn("does not exist", error)
        self.assertFalse((self.repo / ".worktrees/missing").exists())
        self.assertEqual(self.git("branch", "--list", "feat/missing"), "")
        self.git("branch", "topic/export")
        checkout = self.select("export", "--branch", "topic/export", "--existing")
        self.assertEqual(checkout, self.repo / ".worktrees/export")
        self.assertIn("does not exist", self.select("missing", "--plan", "plan.md", "--existing", fails=True))

    def test_resumes_external_linked_worktree_from_itself_but_not_from_main(self):
        with tempfile.TemporaryDirectory(dir=self.repo.parent) as sibling:
            external = Path(sibling) / "external"
            self.git("worktree", "add", "-q", "-b", "topic/ext", str(external), "HEAD")
            plan = external / "docs/plans/ext.md"
            plan.parent.mkdir(parents=True)
            plan.write_text("# External plan\n")
            self.git("-C", external, "add", "docs/plans/ext.md")
            self.git("-C", external, "commit", "-qm", "external plan")
            self.assertEqual(
                self.select("ext", "--branch", "topic/ext", "--existing", cwd=external), external)
            self.assertEqual(
                self.select("ext", "--plan", str(plan), cwd=external), external)
            self.assertIn("outside", self.select(
                "ext", "--branch", "topic/ext", "--existing", fails=True))

    def test_accept_task_input_unblocks_creation_on_differing_input_revision(self):
        (self.repo / "GLOSSARY.md").write_text("v1")
        self.git("add", "GLOSSARY.md")
        self.git("commit", "-qm", "v1")
        self.git("switch", "-qc", "feat/existing")
        (self.repo / "GLOSSARY.md").write_text("v2")
        self.git("add", "GLOSSARY.md")
        self.git("commit", "-qm", "v2")
        self.git("switch", "-q", "main")

        err = self.select("existing", "--branch", "feat/existing", "--input", "GLOSSARY.md", fails=True)
        self.assertIn("--accept-task-input", err)
        existing_wt = self.select(
            "existing", "--branch", "feat/existing", "--input", "GLOSSARY.md", "--accept-task-input")
        self.assertEqual((existing_wt / "GLOSSARY.md").read_text(), "v2")

        err_base = self.select(
            "fresh", "--base", "main", "--input", "GLOSSARY.md", cwd=existing_wt, fails=True)
        self.assertIn("--accept-task-input", err_base)
        fresh_wt = self.select(
            "fresh", "--base", "main", "--input", "GLOSSARY.md", "--accept-task-input", cwd=existing_wt)
        self.assertEqual((fresh_wt / "GLOSSARY.md").read_text(), "v1")

    def test_existing_plan_requires_confirming_an_existing_local_branch(self):
        (self.repo / "docs/plans").mkdir(parents=True)
        (self.repo / "docs/plans/export.md").write_text("# Export plan\n")
        self.git("add", "docs/plans/export.md")
        self.git("commit", "-qm", "plan")
        self.git("branch", "feat/export")
        error = self.select("export", "--plan", "docs/plans/export.md", "--existing", fails=True)
        self.assertIn("Branch already exists", error)
        checkout = self.select(
            "export", "--branch", "feat/export", "--plan", "docs/plans/export.md", "--existing")
        self.assertEqual(checkout, self.repo / ".worktrees/export")
        self.assertEqual(self.git("-C", checkout, "branch", "--show-current"), "feat/export")

    def test_leaves_unrelated_dirty_files_behind_but_checks_required_versions(self):
        self.git("branch", "older")
        (self.repo / "spec.md").write_text("original")
        self.git("add", "spec.md")
        self.git("commit", "-qm", "input")
        (self.repo / "draft.md").write_text("leave me")
        self.select("old", "--base", "older", "--input", "spec.md", fails=True)
        task = self.select("fresh", "--input", "spec.md")
        self.assertFalse((task / "draft.md").exists())
        self.assertEqual((self.repo / "draft.md").read_text(), "leave me")
        (self.repo / "spec.md").write_text("new draft")
        self.git("add", "spec.md")
        self.assertIn("dirty", self.select("next", "--input", "spec.md", fails=True))

    def test_selector_outside_git_fails_without_output(self):
        with tempfile.TemporaryDirectory(dir=self.repo.parent) as folder:
            env = dict(os.environ, GIT_CEILING_DIRECTORIES=str(self.repo.parent))
            result = subprocess.run(
                [*PYTHON, TOOL, "task"], cwd=folder, env=env,
                capture_output=True, encoding="utf-8")
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(result.stdout)

    def test_no_branch_created_if_exclusion_is_overridden(self):
        (self.repo / ".gitignore").write_text("!.worktrees/\n!.worktrees/**\n")
        self.git("add", ".gitignore")
        self.git("commit", "-qm", "project exclusion")
        self.assertIn("ignored", self.select("one", fails=True))
        self.assertEqual(self.git("branch", "--list", "feat/one"), "")

    def commit_file(self, name, text, checkout=None):
        checkout = checkout or self.repo
        (checkout / name).parent.mkdir(parents=True, exist_ok=True)
        (checkout / name).write_text(text)
        self.git("-C", checkout, "add", name)
        self.git("-C", checkout, "commit", "-qm", f"{name}: {text}")

    def test_input_named_in_another_checkout_is_checked_there(self):
        self.commit_file("spec.md", "main version")
        owner = self.select("owner")
        spec = owner / "spec.md"
        spec.write_text("owner draft")
        for flag in ("--input", "--plan"):
            for path in (str(spec), ".worktrees/owner/spec.md"):
                args = ("other", "--base", "main", flag, path)
                with self.subTest(flag=flag, path=path):
                    error = self.select(*args, fails=True)
                    self.assertIn("dirty", error)
                    self.assertIn(str(spec), error)

        self.commit_file("spec.md", "owner version", owner)
        for flag in ("--input", "--plan"):
            with self.subTest(flag=flag):
                self.assertIn("differs from the task revision", self.select(
                    "other", "--base", "main", flag, str(spec), fails=True))
        self.assertFalse(self.git("branch", "--list", "feat/other"))

        accepted = self.select("other", "--base", "main", "--plan", str(spec), "--accept-task-input")
        self.assertEqual((accepted / "spec.md").read_text(), "main version")
        stacked = self.select("stacked", "--base", "feat/owner", "--input", str(spec))
        self.assertEqual((stacked / "spec.md").read_text(), "owner version")

    def test_input_only_in_its_named_checkout_is_not_replaced(self):
        owner = self.select("owner")
        self.commit_file("spec.md", "owner version", owner)
        self.assertIn("not found", self.select(
            "other", "--base", "main", "--plan", str(owner / "spec.md"), fails=True))
        self.commit_file("late.md", "main version")
        self.assertIn("not found", self.select(
            "other", "--input", str(owner / "late.md"), fails=True))
        self.assertFalse(self.git("branch", "--list", "feat/other"))

    def test_resume_checks_inputs_named_in_another_checkout(self):
        self.commit_file("spec.md", "original")
        task, other = self.select("task"), self.select("other")
        (other / "spec.md").write_text("other draft")
        args = ("task", "--input", str(other / "spec.md"))
        for cwd in (self.repo, task):
            with self.subTest(cwd=cwd):
                self.assertIn("dirty", self.select(*args, cwd=cwd, fails=True))
        self.commit_file("spec.md", "other version", other)
        for cwd in (self.repo, task):
            with self.subTest(cwd=cwd):
                self.assertIn("changed since", self.select(*args, cwd=cwd, fails=True))
                self.assertEqual(self.select(*args, "--accept-task-input", cwd=cwd), task)
        self.assertEqual((task / "spec.md").read_text(), "original")

    def test_accept_task_input_resumes_past_dirty_session_edits_only(self):
        self.commit_file("GLOSSARY.md", "old term")
        task = self.select("export")
        (self.repo / "GLOSSARY.md").write_text("session draft")
        args = ("--input", "GLOSSARY.md")
        self.assertIn("--accept-task-input", self.select("export", *args, fails=True))
        self.assertEqual(self.select("export", *args, "--accept-task-input"), task)
        self.assertEqual((self.repo / "GLOSSARY.md").read_text(), "session draft")
        self.assertEqual((task / "GLOSSARY.md").read_text(), "old term")
        # Creation has no task version to resume, so the draft still needs a decision.
        self.assertIn("dirty", self.select("fresh", *args, "--accept-task-input", fails=True))
        self.assertFalse(self.git("branch", "--list", "feat/fresh"))
        self.assertIn("Missing", self.select(
            "export", "--input", "missing.md", "--accept-task-input", fails=True))

    def test_inherited_git_location_cannot_redirect_either_helper(self):
        self.assertEqual(GIT_LOCATION_VARS, runpy.run_path(str(RUNNER))["GIT_LOCATION_VARS"])
        task = self.select("export")
        decoy = self.repo / "decoy"
        self.git("init", "-q", "-b", "decoy", decoy)
        env = dict(os.environ, GIT_DIR=str(decoy / ".git"), GIT_WORK_TREE=str(decoy),
                   GIT_COMMON_DIR=str(decoy / ".git"), GIT_INDEX_FILE=str(decoy / "index"))
        result = self.run_runner(task, "--branch", "feat/export", "--", "git", "branch", "--show-current", env=env)
        self.assertEqual((result.returncode, result.stdout.strip()), (0, "feat/export"), result.stderr)
        result = self.run_runner(task, "--shell", "env", env=env)
        self.assertFalse([line for line in result.stdout.splitlines()
                          if line.split("=")[0] in GIT_LOCATION_VARS])
        with patch.dict(os.environ, env):
            result = subprocess.run([*PYTHON, TOOL, "export"], cwd=self.repo, capture_output=True, encoding="utf-8")
        self.assertEqual((result.returncode, result.stdout.strip()), (0, str(task)), result.stderr)

    def test_runner_failures_are_marked_and_command_exits_are_not(self):
        marker = "run_in_checkout:"
        for args, code in (
            (("--branch", "wrong", "--", "true"), 125),
            (("--", "no-such-command"), 125),
            (("--unknown", "--", "true"), 2),
        ):
            with self.subTest(args=args):
                result = self.run_runner(self.repo, *args)
                self.assertEqual(result.returncode, code)
                self.assertIn(marker, result.stderr)
        for code in (1, 2, 125):
            result = self.run_runner(self.repo, "--shell", f"exit {code}")
            self.assertEqual(result.returncode, code)
            self.assertNotIn(marker, result.stderr)

    def test_runner_sets_pwd_to_the_checkout(self):
        task = self.select("export")
        env = dict(os.environ, PWD=str(self.repo))
        result = self.run_runner(task, "--", sys.executable, "-c", "import os; print(os.environ['PWD'])", env=env)
        self.assertEqual(result.stdout.strip(), str(task))

    def test_exclude_needs_permission_and_covers_linked_checkouts(self):
        exclude = self.repo / ".git/info/exclude"
        before = exclude.read_bytes()
        task = self.select("export")
        args = ("--exclude", "docs/reviews/")
        self.assertIn("--allow-exclude", self.select(*args, cwd=task, fails=True, allow_exclude=False))
        self.assertNotIn(b"docs/reviews", exclude.read_bytes())
        self.assertEqual(self.select(*args, cwd=task), task / "docs/reviews")
        self.assertEqual(self.select(*args, allow_exclude=False), self.repo / "docs/reviews")
        self.assertEqual(exclude.read_text().count("/docs/reviews/"), 1)
        self.assertTrue(exclude.read_bytes().startswith(before))
        self.assertFalse((task / "docs").exists())
        (task / "docs/reviews").mkdir(parents=True)
        (task / "docs/reviews/report.md").touch()
        self.assertEqual(self.git("-C", task, "status", "--porcelain"), "")
        nested = self.run_runner(task, "--", *PYTHON, str(TOOL), "--exclude", "docs/reviews")
        self.assertEqual(nested.returncode, 0, nested.stderr)

    def test_exclude_refuses_to_hide_work_in_any_checkout(self):
        exclude = self.repo / ".git/info/exclude"
        task = self.select("export")
        before = exclude.read_bytes()
        (self.repo / "scratch").mkdir()
        (self.repo / "scratch/draft.md").touch()
        for cwd in (self.repo, task):
            with self.subTest(cwd=cwd):
                self.assertIn(".gitignore", self.select("--exclude", "scratch", cwd=cwd, fails=True))
        self.commit_file("reports/kept.md", "tracked")
        for cwd in (self.repo, task):
            with self.subTest(tracked_from=cwd):
                self.assertIn(".gitignore", self.select("--exclude", "reports", cwd=cwd, fails=True))
        for unsafe in ("", ".", "../outside", "/outside", ".git", "docs/.git/x", "a*", "!docs", "a b"):
            with self.subTest(unsafe=unsafe):
                self.select("--exclude", unsafe, fails=True)
        self.assertEqual(exclude.read_bytes(), before)

    def test_exclude_reports_an_overriding_ignore_rule(self):
        self.commit_file(".gitignore", "!/tmp/\n!/tmp/**\n")
        exclude = self.repo / ".git/info/exclude"
        before = exclude.read_bytes()
        for _ in range(2):
            self.assertIn("overrides", self.select("--exclude", "tmp", fails=True))
            self.assertEqual(exclude.read_bytes(), before)

    def test_exclude_ignores_unrelated_child_rule(self):
        self.commit_file(".gitignore", "x\n")
        exclude = self.repo / ".git/info/exclude"
        self.assertEqual(self.select("--exclude", "docs/reviews"), self.repo / "docs/reviews")
        self.assertIn("/docs/reviews/", exclude.read_text())
        (self.repo / "docs/reviews").mkdir(parents=True)
        (self.repo / "docs/reviews/report.md").touch()
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_blocked_shared_exclusion_names_a_remedy(self):
        with tempfile.TemporaryDirectory(dir=self.repo.parent) as sibling:
            self.git("worktree", "add", "-q", "--detach", sibling, "HEAD")
            live = self.select("export", fails=True)
        stale = self.select("export", fails=True)
        for error in (live, stale):
            self.assertIn("git worktree prune", error)
            self.assertIn("/.worktrees/ in .gitignore", error)
        self.git("worktree", "prune")
        self.assertEqual(self.select("export"), self.repo / ".worktrees/export")

    def snapshot(self):
        return (self.git("for-each-ref"), self.git("worktree", "list", "--porcelain"),
                self.git("status", "--porcelain"), (self.repo / ".git/info/exclude").read_bytes())

    def test_find_maps_branches_and_plans_without_changing_anything(self):
        plan = "docs/plans/export.md"
        task, other = self.select("export", "--branch", "topic/export"), self.select("other")
        (task / plan).parent.mkdir(parents=True)
        (task / plan).write_text("uncommitted")
        self.git("branch", "feat/idle")
        before = self.snapshot()
        for cwd in (self.repo, task, other):
            for args in (("--branch", "topic/export"), ("--plan", plan), ("--plan", str(task / plan))):
                with self.subTest(cwd=cwd, args=args):
                    self.assertEqual(self.select("--find", *args, cwd=cwd), task)
        self.assertEqual(self.select("--find", "--branch", "main", cwd=task), self.repo)
        self.assertIn("No checkout has branch", self.select("--find", "--branch", "feat/idle", fails=True))
        self.assertIn("No checkout contains", self.select("--find", "--plan", "missing.md", fails=True))
        self.assertIn("either", self.select("--find", fails=True))
        self.assertIn("either", self.select("--find", "--branch", "main", "--plan", plan, fails=True))
        self.assertEqual(self.snapshot(), before)

        (other / plan).parent.mkdir(parents=True)
        (other / plan).touch()
        self.assertIn("Multiple", self.select("--find", "--plan", plan, fails=True))
        self.assertEqual(self.select("--find", "--plan", plan, cwd=other), other)

    def test_find_rejects_missing_absolute_plan_in_session_checkout(self):
        missing = self.repo / "docs/plans/missing.md"
        for plan in (missing, self.repo / "missing.md"):
            with self.subTest(plan=plan):
                error = self.select("--find", "--plan", str(plan), fails=True)
                self.assertIn("not found", error)
                self.assertIn(str(plan), error)

    def test_find_rejects_missing_and_external_checkouts(self):
        task = self.select("export")
        task.rename(task.with_name("moved"))
        self.assertIn("git worktree prune", self.select("--find", "--branch", "feat/export", fails=True))
        with tempfile.TemporaryDirectory(dir=self.repo.parent) as sibling:
            self.git("worktree", "add", "-q", "-b", "topic/ext", sibling, "HEAD")
            self.assertIn("outside", self.select("--find", "--branch", "topic/ext", fails=True))
            self.assertEqual(self.select("--find", "--branch", "topic/ext", cwd=sibling), Path(sibling))

    def test_modes_are_mutually_exclusive(self):
        for args in ((), ("task", "--find", "--branch", "main"), ("task", "--exclude", "tmp"),
                     ("task", "--remove", "feat/export"), ("--find", "--branch", "main", "--exclude", "tmp"),
                     ("--remove", "feat/export", "--exclude", "tmp")):
            with self.subTest(args=args):
                self.assertIn("exactly one", self.select(*args, fails=True))
        self.assertIn("requires --remove", self.select("--keep-branch", fails=True))

    def test_remote_only_branch_needs_confirmation(self):
        self.git("remote", "add", "origin", ".")
        self.git("update-ref", "refs/remotes/origin/feat/export", "HEAD")
        error = self.select("export", fails=True)
        self.assertIn("on a remote", error)
        self.assertIn("--branch", error)
        self.assertFalse(self.git("branch", "--list", "feat/export"))
        self.assertEqual(self.select("export", "--branch", "feat/export"), self.repo / ".worktrees/export")

    def test_failed_post_checkout_hook_is_reported_and_resumable(self):
        hook = self.repo / ".git/hooks/post-checkout"
        hook.parent.mkdir(exist_ok=True)
        hook.write_text("#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        error = self.select("export", fails=True)
        self.assertIn("post-checkout hook", error)
        self.assertIn("may already exist", error)
        hook.unlink()
        self.assertEqual(self.select("export"), self.repo / ".worktrees/export")

    def test_submodule_selection_stops_with_a_clear_message(self):
        with tempfile.TemporaryDirectory(dir=self.repo.parent) as folder:
            subprocess.check_call(["git", "clone", "-q", str(self.repo), folder])
            self.git("-c", "protocol.file.allow=always", "submodule", "--quiet", "add", folder, "module")
            self.assertIn("submodule", self.select("export", cwd=self.repo / "module", fails=True))

    def test_nested_repository_inputs_stop_with_a_clear_message(self):
        nested = self.repo / "nested"
        nested.mkdir()
        self.git("-C", str(nested), "init", "-q", "-b", "main")
        self.git("-C", str(nested), "config", "user.name", "Test")
        self.git("-C", str(nested), "config", "user.email", "test@example.org")
        (nested / "docs/plans").mkdir(parents=True)
        (nested / "docs/plans/export.md").write_text("# Export plan\n")
        self.git("-C", str(nested), "add", "docs/plans/export.md")
        self.git("-C", str(nested), "commit", "-qm", "plan")
        (self.repo / ".gitignore").write_text("/nested/\n")
        self.git("add", ".gitignore")
        self.git("commit", "-qm", "ignore nested repository")

        for args in (
            ("export", "--plan", "nested/docs/plans/export.md", "--branch", "main"),
            ("export", "--plan", "nested/docs/plans/export.md"),
            ("export", "--input", "nested/docs/plans/export.md"),
        ):
            with self.subTest(args=args):
                error = self.select(*args, fails=True)
                self.assertIn("nested Git repository", error)
                self.assertIn(str(nested), error)
        self.assertFalse((self.repo / ".worktrees/export").exists())
        self.assertFalse(self.git("branch", "--list", "feat/export"))

        checkout = self.select("export", "--plan", "docs/plans/export.md", cwd=nested)
        self.assertEqual(checkout, nested / ".worktrees/export")
        self.assertEqual(self.git("-C", str(checkout), "branch", "--show-current"), "feat/export")
