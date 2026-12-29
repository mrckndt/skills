"""Print the selected checkout path without moving session cwd or switching branches."""
import argparse
import json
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


def list_refs(source, *patterns):
    return set(git("for-each-ref", "--format=%(refname)", *patterns, cwd=source).splitlines())


def registered(cwd=None):
    try:
        listing = git("worktree", "list", "--porcelain", "-z", cwd=cwd, stderr=subprocess.PIPE)
    except subprocess.CalledProcessError as exc:
        if exc.returncode != 129:
            raise
        # Older Git lacks -z. Reject ambiguous records rather than guessing a path.
        listing = git("-c", "core.quotePath=false", "worktree", "list", "--porcelain", cwd=cwd)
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
        return subprocess.run(["git", "check-ignore", "-q", "--", directory + "/"],
                              cwd=root).returncode == 0

    if not ignored():
        if git("status", "--porcelain", "--untracked-files=all", "--", directory, cwd=root):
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
        exclude = (root / git("rev-parse", "--git-path", "info/exclude", cwd=root)).resolve()
        if exclude != (root / ".git/info/exclude").resolve():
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
    if path.is_symlink() or path.resolve() != path:
        sys.exit("Input crosses a symlink.")
    return path


def workspace_input(name, source, roots):
    path = Path(name)
    if not path.parts or ".." in path.parts:
        sys.exit("Use checkout-relative input paths or a path inside a workspace checkout.")
    root_set = set(roots)
    if path.is_absolute():
        matched_root = matched_anc = None
        for anc in (*reversed(path.parents), path):
            if matched_root is not None and anc.is_symlink():
                sys.exit("Input crosses a symlink.")
            resolved = anc.resolve()
            if resolved in root_set:
                matched_root = resolved
                matched_anc = anc
        if matched_root is None:
            sys.exit("Use checkout-relative input paths or a path inside a workspace checkout.")
        rel = path.relative_to(matched_anc)
        input_path(matched_root, rel)
        return str(rel), matched_root
    raw = source / path
    matches = [root for root in roots if root != source and root.is_relative_to(source) and raw.is_relative_to(root)]
    if matches:
        matched_root = max(matches, key=lambda candidate: len(candidate.parts))
        rel = raw.relative_to(matched_root)
        input_path(matched_root, rel)
        return str(rel), matched_root
    return str(input_path(source, path).relative_to(source)), None


def check_inputs(root, inputs, start=None, accept_task_input=False):
    for name in inputs:
        path = input_path(root, name)
        if git("--literal-pathspecs", "status", "--porcelain", "--ignored",
               "--untracked-files=all", "--", name, cwd=root):
            sys.exit(f"Required input is dirty or ignored: {name}")
        if start is None:
            continue
        try:
            version = git("rev-parse", "--verify", "--quiet", f"{start}:{name}", cwd=root)
        except subprocess.CalledProcessError:
            sys.exit(f"Required input not found in the task's start revision: {name}")
        if (not accept_task_input and path.exists()
                and git("rev-parse", "--verify", f"HEAD:{name}", cwd=root) != version):
            sys.exit(f"Required input differs from the task revision: {name}. Update the task branch, "
                     "or rerun with --accept-task-input to use the task revision's version.")


def check_current(source, ref, inputs):
    def differs(*revisions):
        return subprocess.run(["git", "--literal-pathspecs", "diff", "--quiet", "--no-ext-diff",
                               *revisions, "--", name], cwd=source).returncode != 0

    for name in inputs:
        # The task may edit its own inputs. Only newer changes on this side make them stale.
        if differs(ref + "...HEAD") and differs(ref, "HEAD"):
            sys.exit(f"Required input changed since the task branched: {name}. Update the task branch, "
                     "or rerun with --accept-task-input to use the task checkout's version.")


def start_point(source, branch, requested_base):
    local = "refs/heads/" + branch
    refs = list_refs(source, "refs/heads", "refs/remotes")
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
        default = git("for-each-ref", "--format=%(symref)", "refs/remotes/origin/HEAD", cwd=source)
        defaults = {default.removeprefix("refs/remotes/origin/")} if default else {
            name for name in ("main", "master") if "refs/heads/" + name in refs}
        if len(defaults) != 1 or git("branch", "--show-current", cwd=source) not in defaults:
            sys.exit("Specify --base before creating from a non-default or unclear branch.")
    return git("rev-parse", "--verify", "--end-of-options",
               (requested_base or "HEAD") + "^{commit}", cwd=source), False


def select(args):
    # source is the session's checkout (current branch, HEAD and input state); main_root owns placement.
    source = Path(git("rev-parse", "--show-toplevel", cwd=Path.cwd())).resolve()
    trees = list(registered(cwd=source))
    main_root = trees[0][0].resolve()
    if common_dir(main_root) != common_dir(source):
        sys.exit("Main checkout belongs to a different repository.")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", args.task):
        sys.exit("Use a short lowercase task slug.")
    linked_trees = [
        (resolved, name) for path, name in trees[1:]
        if (resolved := path.resolve()) == path and resolved.is_relative_to(main_root) and resolved != main_root
    ]
    roots = list(dict.fromkeys([source, main_root] + [path for path, _ in linked_trees]))
    plan, plan_owner = workspace_input(args.plan, source, roots) if args.plan else (None, None)
    inputs = [workspace_input(name, source, roots)[0] for name in args.input]
    if plan:
        inputs.append(plan)
    inputs = [str(input_path(source, name).relative_to(source)) for name in inputs]
    linked_branches = {path: name for path, name in linked_trees if name}
    owner_branches = dict(linked_branches)
    for path, name in trees[1:]:
        if name and path.resolve() == source:
            owner_branches[source] = name
    branch = args.branch or "feat/" + args.task
    if plan and plan_owner in owner_branches:
        owner_branch = owner_branches[plan_owner].removeprefix("refs/heads/")
        if args.branch and args.branch != owner_branch:
            sys.exit("Plan path checkout and --branch conflict.")
        if not args.branch and not args.base:
            branch = owner_branch
    elif plan and not args.branch and not args.base and not input_path(source, plan).exists():
        # A collision-safe plan filename need not match its original task slug.
        owners = [name for path, name in linked_branches.items()
                  if input_path(path, plan).exists()]
        if len(owners) > 1:
            sys.exit("Multiple checkouts contain the plan. Specify --branch.")
        if owners:
            branch = owners[0].removeprefix("refs/heads/")
    ref = "refs/heads/" + branch
    if branch.startswith("-") or branch == "HEAD":
        sys.exit("Invalid task branch.")
    git("check-ref-format", ref, cwd=source)
    if args.existing and ref not in list_refs(source, "refs/heads"):
        sys.exit(f"Local branch does not exist: {branch}")
    matches = [path for path, name in trees if name == ref]
    if len(matches) > 1:
        sys.exit("Multiple matching checkouts.")
    if matches:
        path = matches[0]
        if args.linked and path.resolve() == main_root:
            sys.exit("Branch is checked out in the main checkout; switch it off or choose another task.")
        if args.base:
            sys.exit("Existing checkout and explicit base conflict.")
        if path != source and not path.is_relative_to(main_root):
            sys.exit("Task checkout outside this workspace; open it separately.")
        if (path.resolve() != path or Path(git("rev-parse", "--show-toplevel", cwd=path)) != path
                or git("symbolic-ref", "HEAD", cwd=path) != ref):
            sys.exit("Registered checkout does not match the task.")
        if common_dir(path) != common_dir(source):
            sys.exit("Registered checkout belongs to a different repository.")
        if path != source:
            check_inputs(source, inputs)
        for name in inputs:
            if not input_path(path, name).exists():
                sys.exit(f"Missing task input: {name}")
        if path != source and not args.accept_task_input:
            check_current(source, ref, inputs)
        return path
    if not re.fullmatch(r"\.?[a-zA-Z0-9_-]+", args.directory) or args.directory.lower() == ".git":
        sys.exit("Use a single, dedicated worktree directory under the main checkout root.")
    parent = main_root / args.directory
    target = parent / args.task
    if parent.is_symlink() or target.is_symlink() or target.exists():
        sys.exit("Destination exists or crosses a symlink.")
    if any(path == parent or path == target or target in path.parents for path, _ in trees):
        sys.exit("Destination overlaps another worktree.")
    if git("ls-files", "--", args.directory, cwd=main_root):
        sys.exit("Worktree folder contains tracked content.")
    start, track = start_point(source, branch, args.base)
    existing = start == ref
    if existing and not args.branch:
        sys.exit("Branch already exists. Confirm its identity with --branch.")
    check_inputs(source, inputs, start, args.accept_task_input)
    ensure_ignored(main_root, args.directory, trees,
                   args.allow_exclude or args.directory == DEFAULT_DIRECTORY)
    options = [target, branch] if existing else ["-b", branch, target, start]
    if track:
        options.insert(0, "--track")
    git("worktree", "add", *options, cwd=main_root)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task")
    parser.add_argument("--branch")
    parser.add_argument("--base")
    parser.add_argument("--existing", action="store_true",
                        help="require the local branch to already exist")
    parser.add_argument("--linked", action="store_true",
                        help="require a linked worktree, refusing the main checkout")
    parser.add_argument("--accept-task-input", action="store_true",
                        help="use the task branch or base revision's input version when it differs from the session checkout")
    parser.add_argument("--plan",
                        help="plan file or OpenSpec change directory, checkout-relative or workspace-absolute")
    parser.add_argument("--input", action="append", default=[],
                        help="required input path, checkout-relative or workspace-absolute")
    parser.add_argument("--directory", default=DEFAULT_DIRECTORY)
    parser.add_argument("--allow-exclude", action="store_true",
                        help="permit adding a custom worktree directory to the shared local Git exclude file")
    parser.add_argument("--json", action="store_true",
                        help="print JSON with path, branch and head instead of only the path")
    args = parser.parse_args()
    try:
        path = select(args)
        if args.json:
            print(json.dumps({
                "path": str(path),
                "branch": git("branch", "--show-current", cwd=path),
                "head": git("rev-parse", "HEAD", cwd=path),
            }))
        else:
            print(path)
    except (OSError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
