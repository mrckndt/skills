"""Validate a v3 review against Git. Output candidate IDs, never edit the checkout.

Exit codes: 0 valid, 1 review rejected, 2 usage error, 3 policy unavailable,
4 ledger or evidence record rejected."""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_object(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def text(value):
    return isinstance(value, str) and value.strip() == value and bool(value)


def fields(obj, required, **choices):
    require(isinstance(obj, dict), "expected an object")
    for key in required.split():
        require(text(obj.get(key)), f"missing or invalid {key}")
    for key, options in choices.items():
        require(obj.get(key) in options.split(), f"invalid {key}")


def strings(obj, key):
    items = obj[key]
    require(isinstance(items, list) and all(map(text, items)), f"invalid {key}")
    return items


class RecordError(ValueError):
    """A caller-supplied ledger or evidence record is unusable; a fresh review cannot fix it."""


SHA = r"[0-9a-f]{40}([0-9a-f]{24})?"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def keys(obj, required, optional=""):
    require(isinstance(obj, dict) and set(required.split()) <= set(obj)
            and set(obj) <= set(required.split()) | set(optional.split()), "unexpected or missing keys")


def version(data, number, name):
    require(isinstance(data, dict) and type(data.get("schema_version")) is int
            and data["schema_version"] == number, f"expected {name}")


def count(value, minimum=0):
    return type(value) is int and value >= minimum


def commit(sha):
    require(isinstance(sha, str) and re.fullmatch(SHA, sha), "invalid record head")
    known = subprocess.run(["git", "--no-optional-locks", "cat-file", "-e", sha + "^{commit}"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
    require(known, "unknown record head")
    return sha


def read_ledger(path):
    data = load(path)
    keys(data, "schema_version entries")
    version(data, 1, "ledger v1")
    require(isinstance(data["entries"], list), "invalid entries")
    seen = set()
    for entry in data["entries"]:
        keys(entry, "id decision reason source claim scope head")
        fields(entry, "id reason source claim",
               decision="declined accepted_exception human_direction")
        require(entry["id"] not in seen, "duplicate ledger ID: " + entry["id"])
        seen.add(entry["id"])
        keys(entry["scope"], "paths", "symbols")
        require(strings(entry["scope"], "paths"), "empty ledger scope")
        if "symbols" in entry["scope"]:
            strings(entry["scope"], "symbols")
        commit(entry["head"])
    return data


def read_evidence(path):
    data = load(path)
    keys(data, "schema_version head commands red_checks gaps addresses")
    version(data, 1, "evidence v1")
    commit(data["head"])
    require(isinstance(data["commands"], list) and isinstance(data["red_checks"], list), "invalid lists")
    for run in data["commands"]:
        keys(run, "command runs passed failed exit_codes", "failure_excerpt")
        fields(run, "command")
        require(count(run["runs"], 1) and count(run["passed"]) and count(run["failed"])
                and run["passed"] + run["failed"] == run["runs"], "invalid run tallies")
        codes = run["exit_codes"]
        require(isinstance(codes, list) and codes and all(type(c) is int for c in codes), "invalid exit codes")
        require(("failure_excerpt" in run) == (run["failed"] > 0), "failure excerpt must match failures")
        if run["failed"]:
            fields(run, "failure_excerpt")
    for check in data["red_checks"]:
        shape = "test reason" if isinstance(check, dict) and "reason" in check else "test break failure"
        keys(check, shape)
        fields(check, shape)
    strings(data, "gaps")
    strings(data, "addresses")
    return data


def records(args):
    """Validate the optional records and return the evidence, if any."""
    try:
        if args.ledger:
            read_ledger(args.ledger)
        return read_evidence(args.evidence) if args.evidence else None
    except (KeyError, ValueError, TypeError, OSError, subprocess.CalledProcessError) as exc:
        raise RecordError(exc) from exc


def read(path):
    data = load(path)
    fields(data, "branch base head")
    version(data, 3, "v3")
    require(data["dirty"] is False, "dirty handoff")
    for key in ("head", "base"):
        require(re.fullmatch(SHA, data[key]), f"invalid {key} SHA")
    require(data["decision"] in ("Fix first", "Check before merging", "No blocking issues"),
            "invalid decision")
    for key in ("sources", "rules_and_limits", "out_of_scope", "notes", "footprint", "maintenance"):
        strings(data, key)
    policy = data["policy"]
    fields(policy, "", status="none required unknown")
    if policy["status"] == "unknown":
        print("Policy unavailable: resolve missing rules before automation.", file=sys.stderr)
        sys.exit(3)
    require(bool(strings(policy, "reasons")) == (policy["status"] != "none"),
            "review reasons disagree with policy")
    coverage = data["coverage"]
    require(isinstance(coverage, dict) and coverage["complete"] is True, "partial coverage")
    paths = strings(coverage, "reviewed_paths")
    require(len(paths) == len(set(paths)), "duplicate path")

    seen = set()
    for key in ("goals", "checks", "findings", "tests", "unrequested_changes"):
        require(isinstance(data[key], list), f"invalid {key}")
        if key in ("goals", "checks", "findings"):
            for item in data[key]:
                fields(item, "id")
                require(item["id"] not in seen, "duplicate ID: " + item["id"])
                seen.add(item["id"])
    require(data["goals"], "missing intent")
    for goal in data["goals"]:
        fields(goal, "text evidence", trust="stated inferred", status="met partial not_met")
    goals = {g["id"] for g in data["goals"]}
    for check in data["checks"]:
        fields(check, "text evidence goal_id", trust="stated inferred",
               status="verified failed unproven blocked")
        require(check["goal_id"] in goals, "unknown goal")
    require({c["goal_id"] for c in data["checks"]} == goals, "goal without a check")
    for change in data["unrequested_changes"]:
        fields(change, "text evidence", rating="beneficial neutral harmful")
    for test in data["tests"]:
        fields(test, "command evidence", result="pass fail not_run environment_blocked")
    for finding in data["findings"]:
        fields(finding, "path claim trigger evidence verify fix",
               severity="critical high medium low", confidence="high medium low",
               category="correctness security performance intent test-integrity docs",
               origin="new pre-existing", action="fix ask protected remove ignore")
        require(finding["symbol"] is None or text(finding["symbol"]), "invalid symbol")
        require(finding["path"] in paths, "finding outside reviewed paths")
        action = finding["action"]
        if finding["origin"] == "pre-existing":
            high_risk = finding["severity"] in ("critical", "high")
            allowed = ("ask", "protected", "remove") if high_risk else ("ignore",)
            require(action in allowed, "invalid pre-existing action")
        else:
            require(action != "ignore", "new defect cannot be ignored")
        if action == "protected":
            require(policy["status"] == "required", "protected repair needs review")
    return data


def git(*args):
    return os.fsdecode(subprocess.check_output(["git", "--no-optional-locks", *args])).rstrip("\n")


def changed(start, end):
    paths = git("diff", "--name-only", "--no-renames", "-z", start, end, "--")
    return set(paths.split("\0")) - {""}


def intent(data):
    return (sorted(data["sources"]), sorted(data["out_of_scope"]), sorted(data["rules_and_limits"]),
            {item["id"]: (kind, item["text"], item["trust"], item.get("goal_id"))
             for kind in ("goals", "checks") for item in data[kind]})


def validate(args):
    evidence = records(args)
    data = read(args.file)
    if evidence and not args.previous and evidence["head"] != data["head"]:
        raise RecordError("evidence head differs from the baseline review head")
    target = git("rev-parse", "--verify", "--end-of-options", args.base + "^{commit}")
    base = git("merge-base", target, "HEAD")
    head = git("rev-parse", "HEAD")
    branch = git("branch", "--show-current")
    require(branch and data["branch"] == branch, "wrong checkout branch")
    require(data["base"] == base and data["head"] == head, "stale base or head")
    require(not git("status", "--porcelain", "--untracked-files=all"), "dirty checkout")
    paths = changed(base, head)
    if args.previous:
        previous = read(args.previous)
        old = previous["head"]
        require(previous["base"] == base and previous["branch"] == branch, "target changed")
        require(old != head and git("merge-base", old, head) == old, "invalid repair ancestry")
        require(intent(previous) == intent(data), "intent or trust changed across rounds")
        paths |= changed(old, head)
    reviewed = set(data["coverage"]["reviewed_paths"])
    require(paths and paths <= reviewed, "empty diff or missing changed paths")
    context = reviewed - paths
    if context:
        require(all(not Path(p).is_absolute() and ".." not in Path(p).parts for p in context),
                "invalid context path")
        tracked = git("--literal-pathspecs", "ls-tree", "-r", "--name-only", "-z", head, "--", *context)
        require(context == set(tracked.split("\0")) - {""}, "unknown context path")

    routes = {"fix": [], "ask": [], "ignore": [], "gaps": []}
    for item in data["findings"]:
        action = "ask" if item["action"] in ("protected", "remove") else item["action"]
        routes[action].append(item["id"])
    routes["gaps"] = [g["id"] for g in data["goals"] if g["status"] != "met"]
    routes["gaps"] += [c["id"] for c in data["checks"] if c["status"] != "verified"]
    return routes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--base", required=True, help="independently resolved target ref")
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--ledger", type=Path, help="ledger v1 of settled human decisions")
    parser.add_argument("--evidence", type=Path, help="builder evidence v1 for the baseline head")
    try:
        print(json.dumps(validate(parser.parse_args())))
    except RecordError as exc:
        print(f"Record rejected: {exc}", file=sys.stderr)
        sys.exit(4)
    except (KeyError, ValueError, TypeError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Review rejected: {exc}")
