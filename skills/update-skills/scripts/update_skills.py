#!/usr/bin/env python3
"""Update the shared .agents/skills clone to a released tag."""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Optional, Tuple


PROG = "update-skills"
MANIFEST_PATH = ".claude-plugin/plugin.json"
TAG_RE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")
VERSION_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")


class UpdateError(Exception):
    pass


def result_detail(result: subprocess.CompletedProcess) -> str:
    return result.stderr.strip() or result.stdout.strip() or f"exit {result.returncode}"


def git(root: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env.setdefault("LC_ALL", "C")
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        encoding="utf-8",
        env=env,
    )
    if check and result.returncode != 0:
        raise UpdateError(f"git {' '.join(args)} failed: {result_detail(result)}")
    return result


def repo_root() -> Path:
    script_dir = Path(__file__).resolve().parent
    result = git(script_dir, "rev-parse", "--show-toplevel", check=False)
    if result.returncode != 0:
        raise UpdateError(f"could not locate the skills clone: {result_detail(result)}")
    root = Path(result.stdout.strip()).resolve()
    if not (root / MANIFEST_PATH).is_file():
        raise UpdateError(f"{root} does not look like a skills clone")
    return root


def ensure_clean(root: Path) -> None:
    result = git(root, "status", "--porcelain", "--untracked-files=all")
    if result.stdout.strip():
        raise UpdateError(
            "the skills clone has local changes or untracked files; refusing to update:\n"
            + result.stdout.rstrip()
        )


def fetch_tags(root: Path) -> None:
    result = git(root, "fetch", "--tags", "origin", check=False)
    if result.returncode != 0:
        raise UpdateError(f"could not fetch tags from origin: {result_detail(result)}")


def parse_version(value: str, label: str) -> Tuple[str, Tuple[int, int, int]]:
    normalized = value[1:] if value.startswith("v") else value
    match = VERSION_RE.match(normalized)
    if not match:
        raise UpdateError(f"{label} has invalid version {value!r} in {MANIFEST_PATH}")
    return normalized, tuple(int(part) for part in match.groups())


def read_version(
    root: Path, revision: str, label: Optional[str] = None
) -> Tuple[str, Tuple[int, int, int]]:
    result = git(root, "show", f"{revision}:{MANIFEST_PATH}", check=False)
    if result.returncode != 0:
        raise UpdateError(f"could not read {MANIFEST_PATH} at {revision}: {result_detail(result)}")
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise UpdateError(f"invalid JSON in {MANIFEST_PATH} at {revision}: {exc}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("version"), str):
        raise UpdateError(f"{MANIFEST_PATH} at {revision} has no string version")
    return parse_version(data["version"].strip(), label or revision)


def verify_tag(root: Path, tag: str) -> None:
    result = git(root, "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}^{{commit}}", check=False)
    if result.returncode != 0:
        raise UpdateError(f"tag {tag!r} does not exist; run git fetch --tags or choose another tag")


def latest_tag(root: Path) -> str:
    result = git(root, "tag", "--list")
    tags = []
    for line in result.stdout.splitlines():
        tag = line.strip()
        match = TAG_RE.match(tag)
        if match:
            tags.append((tuple(int(part) for part in match.groups()), tag))
    if not tags:
        raise UpdateError("no vMAJOR.MINOR.PATCH release tags found; pass --tag explicitly")
    return max(tags)[1]


def short_commit(root: Path, revision: str = "HEAD") -> str:
    return git(root, "rev-parse", "--short", revision).stdout.strip()


def update(root: Path, tag_arg: Optional[str]) -> str:
    ensure_clean(root)
    fetch_tags(root)
    tag = tag_arg if tag_arg is not None else latest_tag(root)
    verify_tag(root, tag)
    local_version, local_key = read_version(root, "HEAD")
    target_version, target_key = read_version(root, f"refs/tags/{tag}", f"tag {tag}")
    if local_key == target_key:
        return f"Already at v{target_version}."
    if tag_arg is None and target_key < local_key:
        raise UpdateError(
            f"local version v{local_version} is newer than latest tag {tag} "
            f"(v{target_version}); refusing to downgrade. Pass --tag explicitly to choose a tag."
        )
    old_commit = short_commit(root)
    result = git(root, "checkout", "--quiet", "--detach", f"refs/tags/{tag}", check=False)
    if result.returncode != 0:
        raise UpdateError(f"git checkout {tag} failed: {result_detail(result)}")
    new_commit = short_commit(root)
    return f"Updated v{local_version} -> v{target_version} ({tag}, {old_commit} -> {new_commit})."


def parse_args(argv: list) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog=PROG, description=__doc__)
    parser.add_argument("--tag", help="target release tag to check out")
    return parser.parse_args(argv)


def main(argv: Optional[list] = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        root = repo_root()
        print(update(root, args.tag))
        return 0
    except UpdateError as exc:
        sys.stderr.write(f"{PROG}: {exc}\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
