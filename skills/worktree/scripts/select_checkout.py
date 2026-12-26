"""Print the selected checkout path, or fail without switching the current branch."""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path


DEFAULT_DIRECTORY = ".worktrees"


def git(*args, cwd=None, stderr=None):
    return os.fsdecode(subprocess.check_output(["git", *args], cwd=cwd, stderr=stderr)).rstrip("\n")


def common_dir(checkout):
    return (checkout / git("rev-parse", "--git-common-dir", cwd=checkout)).resolve(strict=True)


def registered():
    try:
        listing = git("worktree", "list", "--porcelain", "-z", stderr=subprocess.PIPE)
    except subprocess.CalledProcessError as exc:
        if exc.returncode != 129:
            raise
        # Older Git lacks -z. Reject ambiguous records rather than guessing a path.
        listing = git("-c", "core.quotePath=false", "worktree", "list", "--porcelain")
        for record in listing.split("\n\n"):
            match = re.fullmatch(
                r"worktree (/[^\r\n]+)\n(?:bare|HEAD [0-9a-f]+\n(?:branch (refs/heads/[^\r\n]+)|detached))"
                r"(?:\n(?:locked|prunable)(?: [^\r\n]*)?)*", record)
            if not match:
                sys.exit("Ambiguous worktree listing. Use Git with worktree list --porcelain -z.")
            yield Path(match[1]), match[2]
        return
    for record in listing.split("\0\0"):
        if record:
            fields = dict(line.split(" ", 1) for line in record.split("\0") if " " in line)
            yield Path(fields["worktree"]), fields.get("branch")


def ensure_ignored(root, directory, trees, allow_exclude):
    def ignored():
        return subprocess.run(["git", "check-ignore", "-q", "--", directory + "/"]).returncode == 0

    if not ignored():
        if git("status", "--porcelain", "--untracked-files=all", "--", directory):
            sys.exit("Refusing to hide unrelated files in the worktree directory.")
        # info/exclude applies to every linked checkout, not just this one.
        for tree, _ in trees[1:]:
            if root not in tree.parents or tree.resolve() != tree or not tree.is_dir():
                sys.exit(f"Cannot check shared exclusion: checkout unavailable or outside workspace: {tree}")
            try:
                (tree / directory).lstat()
            except FileNotFoundError:
                continue
            sys.exit(f"Refusing to exclude a path used by another checkout: {tree / directory}")
        exclude = root / git("rev-parse", "--git-path", "info/exclude")
        if exclude.resolve() != root / ".git/info/exclude":
            sys.exit("Cannot safely update the local Git exclude file.")
        if not allow_exclude:
            sys.exit(f"Permission needed to add /{directory}/ to {exclude}, shared by all worktrees. "
                     "Once granted, rerun with --allow-exclude.")
        exclude.parent.mkdir(exist_ok=True)
        with exclude.open("a", encoding="utf-8") as stream:
            stream.write(f"\n/{directory}/\n")
    if not ignored():
        sys.exit("Worktree directory must be ignored before creation.")


def input_path(tree, name):
    relative = Path(name)
    if not relative.parts or relative.is_absolute() or ".." in relative.parts:
        sys.exit("Use checkout-relative input paths.")
    path = tree / relative
    if path.resolve() != path:
        sys.exit("Input crosses a symlink.")
    return path


def check_inputs(root, inputs, start=None):
    for name in inputs:
        path = input_path(root, name)
        if git("--literal-pathspecs", "status", "--porcelain", "--ignored",
               "--untracked-files=all", "--", name):
            sys.exit(f"Required input is dirty or ignored: {name}")
        if start is None:
            continue
        try:
            version = git("rev-parse", "--verify", "--quiet", f"{start}:{name}")
        except subprocess.CalledProcessError:
            sys.exit(f"Required input not found in the task's start revision: {name}")
        if path.exists() and git("rev-parse", "--verify", f"HEAD:{name}") != version:
            sys.exit(f"Required input differs from the task revision: {name}")


def check_current(ref, inputs):
    def differs(*revisions):
        return subprocess.run(["git", "--literal-pathspecs", "diff", "--quiet", "--no-ext-diff",
                               *revisions, "--", name]).returncode != 0

    for name in inputs:
        # The task may edit its own inputs. Only newer changes on this side make them stale.
        if differs(ref + "...HEAD") and differs(ref, "HEAD"):
            sys.exit(f"Required input changed since the task branched: {name}. Update the task branch, "
                     "or run from the task checkout to keep its version.")


def start_point(branch, requested_base):
    local = "refs/heads/" + branch
    refs = set(git("for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes").splitlines())
    if local in refs:
        if requested_base:
            sys.exit("Existing branch and explicit base conflict.")
        return local, False
    remotes = [ref for ref in refs if ref.startswith("refs/remotes/") and
               ref.split("/", 3)[-1] == branch]
    if len(remotes) > 1:
        sys.exit("Multiple remote branches match. Confirm the intended tracking branch.")
    if remotes:
        if requested_base:
            sys.exit("Remote branch and explicit base conflict.")
        return remotes[0], True
    if not requested_base:
        default = git("for-each-ref", "--format=%(symref)", "refs/remotes/origin/HEAD")
        defaults = {default.removeprefix("refs/remotes/origin/")} if default else {
            name for name in ("main", "master") if "refs/heads/" + name in refs}
        if len(defaults) != 1 or git("branch", "--show-current") not in defaults:
            sys.exit("Specify --base before creating from a non-default or unclear branch.")
    return git("rev-parse", "--verify", "--end-of-options", (requested_base or "HEAD") + "^{commit}"), False


def select(args):
    root = Path.cwd().resolve()
    if root != Path(git("rev-parse", "--show-toplevel")):
        sys.exit("Run from the checkout root.")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", args.task):
        sys.exit("Use a short lowercase task slug.")
    trees = list(registered())
    inputs = args.input + ([args.plan] if args.plan else [])
    inputs = [str(input_path(root, name).relative_to(root)) for name in inputs]
    branch = args.branch or "feat/" + args.task
    if args.plan and not args.branch and not args.base and not (root / args.plan).exists():
        # A collision-safe plan filename need not match its original task slug.
        owners = [name for path, name in trees if name and root in path.parents
                  and path.resolve() == path and input_path(path, args.plan).exists()]
        if len(owners) > 1:
            sys.exit("Multiple checkouts contain the plan. Specify --branch.")
        if owners:
            branch = owners[0].removeprefix("refs/heads/")
    ref = "refs/heads/" + branch
    if branch.startswith("-") or branch == "HEAD":
        sys.exit("Invalid task branch.")
    git("check-ref-format", ref)
    matches = [path for path, name in trees if name == ref]
    if len(matches) > 1:
        sys.exit("Multiple matching checkouts.")
    if matches:
        if args.base:
            sys.exit("Existing checkout and explicit base conflict.")
        path = matches[0]
        if root != path and trees[0][0] != root:
            sys.exit(f"Run from the main checkout to switch tasks: {trees[0][0]}")
        if root != path and root not in path.parents:
            sys.exit("Task checkout outside this workspace; open it separately.")
        if (path.resolve() != path or Path(git("rev-parse", "--show-toplevel", cwd=path)) != path
                or git("symbolic-ref", "HEAD", cwd=path) != ref):
            sys.exit("Registered checkout does not match the task.")
        if common_dir(path) != common_dir(root):
            sys.exit("Registered checkout belongs to a different repository.")
        if path != root:
            check_inputs(root, inputs)
        for name in inputs:
            if not input_path(path, name).exists():
                sys.exit(f"Missing task input: {name}")
        if path != root:
            check_current(ref, inputs)
        return path
    if trees[0][0] != root:
        sys.exit(f"Cannot create a nested checkout from a linked worktree. "
                 f"Switch to the main checkout: {trees[0][0]}")
    if not re.fullmatch(r"\.?[a-zA-Z0-9_-]+", args.directory) or args.directory.lower() == ".git":
        sys.exit("Use a single, dedicated worktree directory under the checkout root.")
    parent = root / args.directory
    target = parent / args.task
    if parent.is_symlink() or target.is_symlink() or target.exists():
        sys.exit("Destination exists or crosses a symlink.")
    if any(path == parent or path == target or target in path.parents for path, _ in trees):
        sys.exit("Destination overlaps another worktree.")
    if git("ls-files", "--", args.directory):
        sys.exit("Worktree folder contains tracked content.")
    start, track = start_point(branch, args.base)
    existing = start == ref
    if existing and not args.branch:
        sys.exit("Branch already exists. Confirm its identity with --branch.")
    check_inputs(root, inputs, start)
    ensure_ignored(root, args.directory, trees,
                   args.allow_exclude or args.directory == DEFAULT_DIRECTORY)
    options = [target, branch] if existing else ["-b", branch, target, start]
    if track:
        options.insert(0, "--track")
    git("worktree", "add", *options)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task")
    parser.add_argument("--branch")
    parser.add_argument("--base")
    parser.add_argument("--plan", help="checkout-relative plan file or OpenSpec change directory")
    parser.add_argument("--input", action="append", default=[], help="required checkout-relative input")
    parser.add_argument("--directory", default=DEFAULT_DIRECTORY)
    parser.add_argument("--allow-exclude", action="store_true",
                        help="permit adding a custom worktree directory to the shared local Git exclude file")
    try:
        print(select(parser.parse_args()))
    except (OSError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
