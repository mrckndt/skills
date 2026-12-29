"""Verify a checkout and run a command in it without moving session cwd."""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path


VERIFY_EXIT = 125


def git(*args, cwd):
    return os.fsdecode(subprocess.check_output(
        ["git", *args], cwd=cwd, stderr=subprocess.PIPE)).rstrip("\n")


def fail(message):
    sys.stderr.write(str(message).rstrip("\n") + "\n")
    sys.exit(VERIFY_EXIT)


def main_checkout(path):
    try:
        listing = git("worktree", "list", "--porcelain", "-z", cwd=path)
    except subprocess.CalledProcessError as exc:
        if exc.returncode != 129:
            raise
        # Older Git lacks -z. Reject ambiguous records rather than guessing a path.
        listing = git("-c", "core.quotePath=false", "worktree", "list", "--porcelain", cwd=path)
        match = re.fullmatch(
            r"worktree (/[^\r\n]+)\n(?:bare|HEAD [0-9a-f]+\n(?:branch refs/heads/[^\r\n]+|detached))"
            r"(?:\n(?:locked|prunable)(?: [^\r\n]*)?)*", listing.split("\n\n", 1)[0])
        if not match:
            fail("Ambiguous worktree listing. Use Git with worktree list --porcelain -z.")
        return Path(match[1]).resolve()
    for field in listing.split("\0\0", 1)[0].split("\0"):
        if field.startswith("worktree "):
            return Path(field[len("worktree "):]).resolve()
    fail("Could not read the main checkout from git worktree list.")


def verify(args):
    path = Path(args.checkout).expanduser().resolve()
    if not path.is_dir():
        fail(f"Checkout does not exist or is not a directory: {path}")
    try:
        top = Path(git("rev-parse", "--show-toplevel", cwd=path)).resolve()
    except (OSError, subprocess.CalledProcessError) as exc:
        fail(f"Checkout is not a Git checkout: {path} ({exc})")
    if top != path:
        fail(f"Expected checkout root {path}, but its root is {top}.")
    if args.linked and path == main_checkout(path):
        fail(f"Checkout must be a linked worktree, not the main checkout: {path}")
    if args.branch is not None:
        branch = git("branch", "--show-current", cwd=path)
        if branch != args.branch:
            fail(f"Checkout branch mismatch: expected {args.branch}, found {branch or 'detached HEAD'}.")
    if args.head is not None:
        head = git("rev-parse", "HEAD", cwd=path)
        try:
            expected = git("rev-parse", "--verify", f"{args.head}^{{commit}}", cwd=path)
        except subprocess.CalledProcessError:
            fail(f"Expected HEAD revision does not resolve in checkout: {args.head}")
        if head != expected:
            fail(f"Checkout HEAD mismatch: expected {expected}, found {head}.")
    if args.clean and git("status", "--porcelain", cwd=path):
        fail(f"Checkout working tree is not clean: {path}")
    return path


def main(argv):
    split = argv.index("--") if "--" in argv else len(argv)
    options, command = argv[:split], argv[split + 1:]
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog=f"Verification failures exit {VERIFY_EXIT} without running the command. "
               "Otherwise the command's exit status is returned.")
    parser.add_argument("checkout", help="path to a checkout root")
    parser.add_argument("--branch", help="require this current branch")
    parser.add_argument("--head", help="require HEAD to resolve to this commit")
    parser.add_argument("--clean", action="store_true", help="require a clean working tree")
    parser.add_argument("--linked", action="store_true", help="require a linked worktree, not main checkout")
    parser.add_argument("--shell", help="run this command line via the shell instead of argv after --")
    args = parser.parse_args(options)
    if args.shell is not None and command:
        parser.error("pass either --shell or a command after --, not both")
    if args.shell is None and not command:
        parser.error("pass --shell or a command after --")
    try:
        cwd = verify(args)
    except (OSError, subprocess.CalledProcessError) as exc:
        fail(str(exc))
    try:
        completed = subprocess.run(args.shell if args.shell is not None else command,
                                   shell=args.shell is not None, cwd=cwd)
    except OSError as exc:
        sys.exit(f"Failed to start command: {exc}")
    sys.exit(completed.returncode if completed.returncode >= 0 else 128 - completed.returncode)


if __name__ == "__main__":
    main(sys.argv[1:])
