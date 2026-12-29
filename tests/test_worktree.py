import json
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

    def test_select_json_reports_path_branch_and_head(self):
        result = subprocess.run(
            [*PYTHON, str(TOOL), "export", "--json"],
            cwd=self.repo, capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(Path(data["path"]), self.repo / ".worktrees/export")
        self.assertEqual(data["branch"], "feat/export")
        self.assertEqual(data["head"], self.git("rev-parse", "HEAD"))

    def run_runner(self, checkout, *args, cwd=None):
        return subprocess.run(
            [*PYTHON, str(RUNNER), str(checkout), *args],
            cwd=cwd or self.repo, capture_output=True, encoding="utf-8")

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
