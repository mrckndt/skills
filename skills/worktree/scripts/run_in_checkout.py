"""Verify a checkout and run a command in it without moving session cwd."""

import argparse
import os
import subprocess
import sys
from pathlib import Path


PROG = "run_in_checkout"
GUARD_EXIT = 125
# Git sets these inside hooks. Inherited values would redirect commands to another repository.
GIT_LOCATION_VARS = (
    "GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_SUPER_PREFIX", "GIT_GRAFT_FILE",
)


def git(*args, cwd):
    return os.fsdecode(subprocess.check_output(
        ["git", *args], cwd=cwd, stderr=subprocess.PIPE)).rstrip("\n")


def fail(message):
    sys.stderr.write(f"{PROG}: {message}".rstrip("\n") + "\n")
    sys.exit(GUARD_EXIT)


def is_linked(path):
    return ((path / git("rev-parse", "--git-dir", cwd=path)).resolve(strict=True)
            != (path / git("rev-parse", "--git-common-dir", cwd=path)).resolve(strict=True))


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
    if args.linked and not is_linked(path):
        fail(f"Checkout must be a linked worktree, not the main checkout: {path}")
    if args.branch is not None:
        branch = git("branch", "--show-current", cwd=path)
        if branch != args.branch:
            fail(f"Checkout branch mismatch: expected {args.branch}, found {branch or 'detached HEAD'}.")
    if args.head is not None:
        head = git("rev-parse", "HEAD", cwd=path)
        try:
            expected = git("rev-parse", "--verify", "--end-of-options", f"{args.head}^{{commit}}", cwd=path)
        except subprocess.CalledProcessError:
            fail(f"Expected HEAD revision does not resolve in checkout: {args.head}")
        if head != expected:
            fail(f"Checkout HEAD mismatch: expected {expected}, found {head}.")
    if args.clean and git("status", "--porcelain", "--untracked-files=all", cwd=path):
        fail(f"Checkout working tree is not clean: {path}")
    return path


def main(argv):
    has_sep = "--" in argv
    split = argv.index("--") if has_sep else len(argv)
    options, command = argv[:split], argv[split + 1:]
    parser = argparse.ArgumentParser(
        prog=PROG,
        description=__doc__,
        epilog=f"Runner failures print '{PROG}:' on stderr and exit {GUARD_EXIT}, or 2 for invalid arguments, "
               "without running the command. With no command or --shell, exit 0 after verification passes; "
               "otherwise return the command's exit status.")
    parser.add_argument("checkout", help="path to a checkout root")
    parser.add_argument("--branch", help="require this current branch")
    parser.add_argument("--head", help="require HEAD to resolve to this commit")
    parser.add_argument("--clean", action="store_true", help="require a clean working tree")
    parser.add_argument("--linked", action="store_true", help="require a linked worktree, not main checkout")
    parser.add_argument("--shell", help="run this command line via the shell instead of argv after --")
    args = parser.parse_args(options)
    if args.shell is not None and command:
        parser.error("pass either --shell or a command after --, not both")
    if has_sep and not command:
        parser.error("pass a command after --, or omit -- to verify only")
    for variable in GIT_LOCATION_VARS:
        os.environ.pop(variable, None)
    try:
        cwd = verify(args)
    except (OSError, subprocess.CalledProcessError) as exc:
        fail(exc)
    if args.shell is None and not command:
        sys.exit(0)
    try:
        completed = subprocess.run(args.shell if args.shell is not None else command,
                                   shell=args.shell is not None, cwd=cwd, env=dict(os.environ, PWD=str(cwd)))
    except OSError as exc:
        fail(f"Failed to start command: {exc}")
    sys.exit(completed.returncode if completed.returncode >= 0 else 128 - completed.returncode)


if __name__ == "__main__":
    main(sys.argv[1:])
