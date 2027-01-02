import copy
import json
import os
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VALIDATE = ROOT / "skills/intent-review-fix/scripts/validate.py"
CONTRACT = ROOT / "skills/intent-review/references/handoff.md"
OPENSPEC = ROOT / "skills/to-plan/references/openspec.md"

# Keep every Git command inside the disposable repositories, even when run from a hook.
for variable in runpy.run_path(str(ROOT / "skills/worktree/scripts/select_checkout.py"))["GIT_LOCATION_VARS"]:
    os.environ.pop(variable, None)
os.environ["GIT_CEILING_DIRECTORIES"] = str(ROOT / "tmp")


class HandoffTests(unittest.TestCase):
    def setUp(self):
        scratch = ROOT / "tmp"
        scratch.mkdir(exist_ok=True)
        directory = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)
        self.repo = self.folder / "repo"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        (self.repo / "caller.py").write_text("import export\n")
        self.git("add", "caller.py")
        self.git("commit", "-qm", "base")
        self.git("switch", "-qc", "feat/export")
        (self.repo / "export.py").write_text("limit = 100\n")
        self.git("add", "export.py")
        self.git("commit", "-qm", "export")
        example = CONTRACT.read_text(encoding="utf-8").split("```json\n")[1].split("```")[0]
        self.data = json.loads(example)
        self.data.update(base=self.git("rev-parse", "main"), head=self.git("rev-parse", "HEAD"))

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.org", *args],
            cwd=self.repo, encoding="utf-8").strip()

    def validate(self, data, *args, fails=False, env=None):
        path = self.folder / "round.json"
        path.write_text(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False),
                        encoding="utf-8")
        run = subprocess.run([sys.executable, "-I", "-S", "-B", "-X", "utf8",
                              VALIDATE, path, "--base", "main", *args],
                             cwd=self.repo, capture_output=True, encoding="utf-8", env=env)
        if fails:
            self.assertEqual(run.returncode, int(fails), run.stderr)
            self.assertFalse(run.stdout)
            self.assertNotIn("Traceback", run.stderr)
            return run.stderr
        self.assertEqual(run.returncode, 0, run.stderr)
        return json.loads(run.stdout)

    def test_contract_and_authority(self):
        self.assertEqual(self.validate(self.data),
                         {"fix": ["F1"], "ask": [], "ignore": [], "gaps": ["G1", "C1"]})
        self.data["policy"] = {"status": "required", "reasons": ["Needs owner review"]}
        for action in ("ask", "protected", "remove"):
            self.data["findings"][0]["action"] = action
            self.assertEqual(self.validate(self.data)["ask"], ["F1"])
        self.data["findings"][0].update(origin="pre-existing", action="ask")
        self.assertEqual(self.validate(self.data)["ask"], ["F1"])

    def test_removed_unattended_flag_is_a_usage_error(self):
        self.assertIn("--yolo", self.validate(self.data, "--yolo", fails=2))

    def test_malformed_incomplete_or_unsafe(self):
        for patch in [
            {"schema_version": 2}, {"branch": "other"}, {"head": "0" * 40},
            {"base": self.data["head"]}, {"dirty": True}, {"dirty": 0},
            {"goals": []}, {"goals": self.data["goals"] * 2}, {"checks": []},
            {"findings": self.data["findings"] * 2}, {"checks": self.data["checks"] * 2},
            {"coverage": {"complete": True, "reviewed_paths": []}},
            {"coverage": {"complete": False, "reviewed_paths": ["export.py"]}},
            {"policy": {"status": "required", "reasons": []}},
        ]:
            with self.subTest(patch=patch):
                self.validate(self.data | patch, fails=True)
        for group, field, value in [
            ("checks", "evidence", ""), ("checks", "goal_id", "unknown"),
            ("goals", "trust", "maybe"), ("checks", "status", "pending"),
            ("findings", "action", "protected"), ("findings", "action", "auto"),
            ("findings", "origin", "pre-existing"), ("findings", "claim", None),
        ]:
            data = copy.deepcopy(self.data)
            data[group][0][field] = value
            self.validate(data, fails=True)
        for text in ("{", "{}", '{"id": 1, "id": 2}', "[]"):
            self.validate(text, fails=True)
        (self.repo / "extra").touch()
        self.validate(self.data, fails=True)

    def test_policy_unavailable_is_a_non_retryable_stop(self):
        for reasons in (["missing rules"], []):
            self.data["policy"] = {"status": "unknown", "reasons": reasons}
            with self.subTest(reasons=reasons):
                self.assertIn("Policy unavailable", self.validate(self.data, fails=3))

    def test_high_pre_existing_protected_and_removal_findings_stay_held(self):
        self.data["policy"] = {"status": "required", "reasons": ["Owner review"]}
        for action in ("protected", "remove"):
            self.data["findings"][0].update(origin="pre-existing", action=action)
            self.assertEqual(self.validate(self.data)["ask"], ["F1"])

    def test_coverage_can_include_real_callers_but_never_replace_changed_paths(self):
        self.data["goals"][0].update(status="not_met", evidence="The caller exports no rows.")
        self.data["checks"][0]["evidence"] = "The caller exits without exporting any of the 101 rows."
        self.data["findings"][0].update(
            category="intent", path="caller.py", symbol=None,
            claim="G1/C1: the caller never invokes the export.",
            trigger="Request an export of 101 rows through the caller.",
            evidence="The unchanged caller only imports export.",
            verify="Check the caller returns all 101 rows.",
            fix="Invoke the export from the caller.",
        )
        self.validate(self.data, fails=True)
        paths = self.data["coverage"]["reviewed_paths"]
        paths.append("caller.py")
        self.assertEqual(self.validate(self.data)["fix"], ["F1"])
        for invalid in ("missing.py", "../caller.py", "/caller.py", "*", "caller.py"):
            self.validate(self.data | {"coverage": {"complete": True, "reviewed_paths": paths + [invalid]}},
                          fails=True)
        paths.remove("export.py")
        self.validate(self.data, fails=True)

    def test_local_install_exclusion_does_not_mask_unrelated_files(self):
        install = self.repo / ".agents/skills"
        install.mkdir(parents=True)
        (install / "SKILL.md").touch()
        self.assertIn("dirty", self.validate(self.data, fails=True))
        with (self.repo / ".git/info/exclude").open("a") as exclude:
            exclude.write("\n/.agents/skills/\n")
        self.validate(self.data)
        (install.parent / "unrelated.md").touch()
        self.assertIn("dirty", self.validate(self.data, fails=True))

    def test_gap_is_not_a_repair(self):
        self.data["findings"] = []
        for status, trust in (("unproven", "stated"), ("blocked", "stated"), ("failed", "inferred")):
            self.data["goals"][0]["trust"] = trust
            self.data["checks"][0].update(status=status, trust=trust)
            result = self.validate(self.data)
            self.assertFalse(result["fix"])
            self.assertFalse(result["ask"])
            self.assertIn("C1", result["gaps"])

    def test_repeated_openspec_scenario_names_use_their_own_requirement(self):
        example = OPENSPEC.read_text(encoding="utf-8").split("```json\n")[1].split("```")[0]
        mapping = json.loads(example)
        self.assertEqual(len(mapping), 3)
        self.data["sources"] = sorted({row["goal_id"].split("#")[0] for row in mapping})
        self.assertEqual(len(self.data["sources"]), 2)
        self.data["goals"] = [self.data["goals"][0] | {"id": row["goal_id"]} for row in mapping]
        self.data["checks"] = [self.data["checks"][0] | row for row in mapping]
        for check in self.data["checks"]:
            self.assertEqual(check["id"], check["goal_id"] + "#Invalid input")
        self.validate(self.data)
        previous = self.folder / "previous.json"
        previous.write_text(json.dumps(self.data))
        self.git("commit", "--allow-empty", "-qm", "next review")
        self.data["head"] = self.git("rev-parse", "HEAD")
        self.data["checks"].reverse()
        self.validate(self.data, "--previous", previous)
        for check in self.data["checks"]:
            check["id"] = "Invalid input"
        self.assertIn("duplicate ID", self.validate(self.data, fails=True))

    def test_policy_holds_do_not_block_unrelated_repairs(self):
        self.data["policy"] = {"status": "required", "reasons": ["Permission semantics"]}
        self.data["findings"].append(self.data["findings"][0] | {
            "id": "F2", "action": "protected", "claim": "Different user scope",
        })
        routes = self.validate(self.data)
        self.assertEqual(routes["fix"], ["F1"])
        self.assertEqual(routes["ask"], ["F2"])

    def record(self, name, value):
        path = self.folder / name
        path.write_text(json.dumps(value), encoding="utf-8")
        return path

    def ledger_entry(self, **fields):
        entry = {"id": "D1", "decision": "declined", "reason": "Keep the page size",
                 "source": "person, round 0 ask", "claim": "The export stops at one page.",
                 "scope": {"paths": ["export.py"], "symbols": ["write_rows"]},
                 "head": self.git("rev-parse", "HEAD")}
        entry.update(fields)
        return entry

    def evidence(self, **fields):
        record = {"schema_version": 1, "head": self.git("rev-parse", "HEAD"),
                  "commands": [{"command": "python3 -m unittest", "runs": 10, "passed": 9,
                                "failed": 1, "exit_codes": [0, 1],
                                "failure_excerpt": "AssertionError: 100 != 101"}],
                  "red_checks": [{"test": "test_export_101_rows", "break": "limit forced to 100",
                                  "failure": "AssertionError: 100 != 101"},
                                 {"test": "test_empty_export", "reason": "no code to break yet"}],
                  "gaps": ["No timing fixture for the ten-second limit"],
                  "addresses": ["G1", "C1"]}
        record.update(fields)
        return record

    def test_ledger_is_validated_but_never_changes_routes(self):
        plain = self.validate(self.data)
        old_head = self.git("rev-parse", "HEAD")
        self.git("commit", "--allow-empty", "-qm", "later round")
        self.data["head"] = self.git("rev-parse", "HEAD")
        entries = [self.ledger_entry(head=old_head),
                   self.ledger_entry(id="D2", decision="accepted_exception", scope={"paths": ["export.py"]}),
                   self.ledger_entry(id="D3", decision="human_direction", claim="Stream rows, no buffering")]
        ledger = self.record("ledger.json", {"schema_version": 1, "entries": entries})
        self.assertEqual(self.validate(self.data, "--ledger", ledger), plain)
        self.validate(self.data, "--ledger", self.record("empty.json", {"schema_version": 1, "entries": []}))
        for patch in [{"id": ""}, {"decision": "held"}, {"reason": ""}, {"source": " x"},
                      {"claim": ""}, {"scope": {"paths": []}}, {"scope": {"symbols": ["write_rows"]}},
                      {"scope": {"paths": ["export.py"], "symbols": [""]}}, {"head": old_head[:12]},
                      {"head": "0" * 40}, {"extra": "field"}]:
            with self.subTest(patch=patch):
                bad = self.record("bad.json", {"schema_version": 1, "entries": [self.ledger_entry(**patch)]})
                self.assertIn("Record rejected", self.validate(self.data, "--ledger", bad, fails=4))
        for value in ({"schema_version": 2, "entries": []}, {"entries": []}, [],
                      {"schema_version": 1, "entries": [entries[0], entries[0]]}):
            with self.subTest(value=value):
                self.validate(self.data, "--ledger", self.record("bad.json", value), fails=4)
        self.validate(self.data, "--ledger", self.folder / "missing.json", fails=4)

    def test_evidence_head_is_checked_only_at_the_baseline(self):
        plain = self.validate(self.data)
        evidence = self.record("evidence.json", self.evidence())
        self.assertEqual(self.validate(self.data, "--evidence", evidence), plain)
        previous = self.record("previous.json", self.data)
        self.git("commit", "--allow-empty", "-qm", "repair")
        self.data["head"] = self.git("rev-parse", "HEAD")
        self.validate(self.data, "--evidence", evidence, "--previous", previous)
        self.assertIn("Record rejected", self.validate(self.data, "--evidence", evidence, fails=4))
        for patch in [{"schema_version": 2}, {"head": "0" * 40}, {"commands": "npm test"},
                      {"commands": [{"command": "x", "runs": 2, "passed": 1, "failed": 0, "exit_codes": [0]}]},
                      {"commands": [{"command": "x", "runs": 1, "passed": 0, "failed": 1, "exit_codes": [1]}]},
                      {"commands": [{"command": "x", "runs": 0, "passed": 0, "failed": 0, "exit_codes": []}]},
                      {"red_checks": [{"test": "t"}]},
                      {"red_checks": [{"test": "t", "reason": "r", "break": "b", "failure": "f"}]},
                      {"gaps": [""]}, {"addresses": "G1"}, {"notes": []}]:
            with self.subTest(patch=patch):
                bad = self.record("bad.json", self.evidence(**patch))
                self.validate(self.data, "--evidence", bad, "--previous", previous, fails=4)

    def test_record_errors_win_over_a_rejected_handoff(self):
        bad = self.record("bad.json", {"schema_version": 1, "entries": [self.ledger_entry(decision="held")]})
        self.validate(self.data | {"dirty": True}, "--ledger", bad, fails=4)

    def test_rename_requires_both_paths(self):
        self.git("switch", "-qc", "feat/rename")
        self.git("mv", "export.py", "stream.py")
        self.git("commit", "-qm", "rename")
        self.data.update(branch="feat/rename", base=self.data["head"], head=self.git("rev-parse", "HEAD"))
        self.validate(self.data, "--base", "feat/export", fails=True)
        self.data["coverage"]["reviewed_paths"].append("stream.py")
        self.validate(self.data, "--base", "feat/export")

    def test_utf8_paths_and_handoff_in_minimal_locale(self):
        name = "export 記録.py"
        self.git("mv", "export.py", name.encode("utf-8"))
        self.git("commit", "-qm", "rename")
        self.data["head"] = self.git("rev-parse", "HEAD")
        self.data["coverage"]["reviewed_paths"] = [name]
        self.data["findings"][0]["path"] = name
        env = dict(os.environ, LC_ALL="C", LANG="C")
        self.assertEqual(self.validate(self.data, env=env)["fix"], ["F1"])

    def test_intent_lists_may_reorder_but_not_change_between_rounds(self):
        previous = self.folder / "previous.json"
        keys = ("sources", "out_of_scope", "rules_and_limits")
        for key in keys:
            self.data[key].append("another " + key)
        previous.write_text(json.dumps(self.data))
        self.git("commit", "--allow-empty", "-qm", "round")
        self.data["head"] = self.git("rev-parse", "HEAD")
        for key in keys:
            self.data[key].reverse()
        self.validate(self.data, "--previous", previous)
        for key in keys:
            self.validate(self.data | {key: self.data[key][:1]}, "--previous", previous, fails=True)

    def test_revert_still_needs_coverage_and_stable_intent(self):
        previous = self.folder / "previous.json"
        previous.write_text(json.dumps(self.data))
        self.git("rm", "-q", "export.py")
        self.git("commit", "-qm", "revert")
        self.data.update(head=self.git("rev-parse", "HEAD"), findings=[])
        opts = ("--previous", previous)
        self.validate(self.data, *opts)
        self.data["coverage"]["reviewed_paths"] = []
        self.validate(self.data, *opts, fails=True)
        self.data["coverage"]["reviewed_paths"] = ["export.py"]
        self.data["checks"][0]["trust"] = "inferred"
        self.validate(self.data, *opts, fails=True)
