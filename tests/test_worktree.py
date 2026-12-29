import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "skills/worktree/scripts/select_checkout.py"


class CheckoutTests(unittest.TestCase):
    def setUp(self):
        scratch = ROOT / "tmp"
        scratch.mkdir(exist_ok=True)
        directory = tempfile.TemporaryDirectory(dir=scratch, prefix="task repo ")
        self.addCleanup(directory.cleanup)
        self.repo = Path(directory.name)
        self.git("init", "-q", "-b", "main")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "commit", "--allow-empty", "-qm", "baseline")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, text=True).strip()

    def select(self, *args, cwd=None, fails=False, allow_exclude=True):
        if allow_exclude:
            args += ("--allow-exclude",)
        result = subprocess.run([sys.executable, "-I", "-S", "-B", "-X", "utf8", TOOL, *args],
                                cwd=cwd or self.repo, capture_output=True, encoding="utf-8")
        if fails:
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(result.stdout)
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        return Path(result.stdout.strip())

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
        self.assertIn("linked", self.select("three", cwd=second, fails=True))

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
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "commit", "--allow-empty", "-qm", "different local tip")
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
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "commit", "-qm", "glossary")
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
            self.git("-C", checkout, "-c", "user.name=Test", "-c", "user.email=test@example.org",
                     "commit", "-qm", text)

        commit("old term")
        task = self.select("export")
        args = ("export", "--input", "GLOSSARY.md")
        commit("task term", task)
        self.assertEqual(self.select(*args), task)
        commit("new term")
        self.assertIn("changed since", self.select(*args, fails=True))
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

    def test_other_tasks_from_a_task_checkout_point_to_the_main_checkout(self):
        first = self.select("one")
        self.select("two")
        for task in ("two", "three"):
            with self.subTest(task=task):
                error = self.select(task, cwd=first, fails=True)
                self.assertIn("main checkout", error)
                self.assertIn(str(self.repo), error)

    def test_leaves_unrelated_dirty_files_behind_but_checks_required_versions(self):
        self.git("branch", "older")
        (self.repo / "spec.md").write_text("original")
        self.git("add", "spec.md")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "commit", "-qm", "input")
        (self.repo / "draft.md").write_text("leave me")
        self.select("old", "--base", "older", "--input", "spec.md", fails=True)
        task = self.select("fresh", "--input", "spec.md")
        self.assertFalse((task / "draft.md").exists())
        self.assertEqual((self.repo / "draft.md").read_text(), "leave me")
        (self.repo / "spec.md").write_text("new draft")
        self.git("add", "spec.md")
        self.assertIn("dirty", self.select("next", "--input", "spec.md", fails=True))

    def test_no_branch_created_if_exclusion_is_overridden(self):
        (self.repo / ".gitignore").write_text("!.worktrees/\n!.worktrees/**\n")
        self.git("add", ".gitignore")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "commit", "-qm", "project exclusion")
        self.assertIn("ignored", self.select("one", fails=True))
        self.assertEqual(self.git("branch", "--list", "feat/one"), "")
