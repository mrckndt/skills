"""Validate a v3 review against Git. Output candidate IDs, never edit the checkout."""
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


def read(path):
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    fields(data, "branch base head")
    require(type(data["schema_version"]) is int and data["schema_version"] == 3, "expected v3")
    require(data["dirty"] is False, "dirty handoff")
    for key in ("head", "base"):
        require(re.fullmatch(r"[0-9a-f]{40}([0-9a-f]{24})?", data[key]), f"invalid {key} SHA")
    require(data["decision"] in ("Fix first", "Check before merging", "No blocking issues"),
            "invalid decision")
    for key in ("sources", "rules_and_limits", "out_of_scope", "notes", "footprint", "maintenance"):
        strings(data, key)
    policy = data["policy"]
    fields(policy, "", status="none required unknown")
    require(bool(strings(policy, "reasons")) == (policy["status"] != "none"),
            "review reasons disagree with policy")
    if policy["status"] == "unknown":
        print("Policy unavailable: resolve missing rules before automation.", file=sys.stderr)
        sys.exit(3)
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
    data = read(args.file)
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

    routes = {"fix": [], "ask": [], "hold": [], "ignore": [], "gaps": []}
    for item in data["findings"]:
        action = item["action"]
        if action in ("protected", "remove") or (action == "ask" and item["origin"] == "pre-existing"):
            action = "hold" if args.yolo else "ask"
        elif action == "ask" and args.yolo:
            action = "fix"
        routes[action].append(item["id"])
    routes["gaps"] = [g["id"] for g in data["goals"] if g["status"] != "met"]
    routes["gaps"] += [c["id"] for c in data["checks"] if c["status"] != "verified"]
    return routes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--base", required=True, help="independently resolved target ref")
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--yolo", action="store_true")
    try:
        print(json.dumps(validate(parser.parse_args())))
    except (KeyError, ValueError, TypeError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Review rejected: {exc}")
