"""Select, find, exclude or remove a task checkout. Session cwd and branches stay put."""
import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


DEFAULT_DIRECTORY = ".worktrees"
# Git sets these inside hooks. Inherited values would redirect commands to another repository.
GIT_LOCATION_VARS = (
    "GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_SUPER_PREFIX", "GIT_GRAFT_FILE",
)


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


def workspace():
    # source is the session's checkout (current branch, HEAD and input state); main_root owns placement.
    source = Path(git("rev-parse", "--show-toplevel", cwd=Path.cwd())).resolve()
    trees = list(registered(cwd=source))
    main_root = trees[0][0].resolve()
    if common_dir(main_root) != common_dir(source):
        sys.exit("Main checkout belongs to a different repository.")
    linked = [
        (resolved, name) for path, name in trees[1:]
        if (resolved := path.resolve()) == path and resolved.is_relative_to(main_root) and resolved != main_root
    ]
    roots = list(dict.fromkeys([source, main_root] + [path for path, _ in linked]))
    return source, trees, main_root, linked, roots


def verify_registered(path, ref, source, main_root):
    if path != source and not path.is_relative_to(main_root):
        sys.exit("Task checkout outside this workspace; open it separately.")
    if not path.is_dir():
        sys.exit(f"Registered checkout is missing: {path}. Restore it, or run git worktree prune if it is stale.")
    if (path.resolve() != path or Path(git("rev-parse", "--show-toplevel", cwd=path)) != path
            or (ref and git("symbolic-ref", "HEAD", cwd=path) != ref)):
        sys.exit("Registered checkout does not match the task.")
    if common_dir(path) != common_dir(source):
        sys.exit("Registered checkout belongs to a different repository.")


def ensure_ignored(main_root, checkout, directory, trees, allow_exclude):
    def ignored():
        return subprocess.run(["git", "check-ignore", "-q", "--", directory + "/"],
                              cwd=checkout).returncode == 0

    def in_use(tree):
        return (git("status", "--porcelain", "--untracked-files=all", "--", directory, cwd=tree)
                or git("ls-files", "--", directory, cwd=tree))

    if ignored():
        return
    remedy = f"ignore /{directory}/ in .gitignore"
    if in_use(checkout):
        sys.exit(f"Refusing to hide unrelated files in {checkout / directory}. Move them, or {remedy}.")
    # info/exclude applies to every linked checkout, not just this one.
    for tree, _ in trees:
        if tree.resolve() == checkout:
            continue
        inside = tree == main_root or main_root in tree.parents
        if not inside or tree.resolve() != tree or not tree.is_dir():
            sys.exit(f"Cannot check shared exclusion: checkout unavailable or outside workspace: {tree}. "
                     f"Run git worktree prune if it is stale, or {remedy}.")
        if in_use(tree):
            sys.exit(f"Refusing to exclude a path used by another checkout: {tree / directory}. "
                     f"Move its files, or {remedy}.")
    exclude = (main_root / git("rev-parse", "--git-path", "info/exclude", cwd=main_root)).resolve()
    if exclude != (main_root / ".git/info/exclude").resolve():
        sys.exit(f"Cannot safely update the local Git exclude file. Instead, {remedy}.")
    if not allow_exclude:
        sys.exit(f"Permission needed to add /{directory}/ to {exclude}, shared by all worktrees. "
                 "Once granted, rerun with --allow-exclude.")
    exclude.parent.mkdir(exist_ok=True)
    try:
        before = exclude.read_bytes()
    except FileNotFoundError:
        before = None
    with exclude.open("a", encoding="utf-8") as stream:
        stream.write(f"\n/{directory}/\n")
    if not ignored():
        if before is None:
            exclude.unlink()
        else:
            exclude.write_bytes(before)
        sys.exit(f"/{directory}/ must be ignored first. Check .gitignore for a rule that overrides the local exclude.")


class IncludeError(Exception):
    pass


def worktree_includes(main_root):
    include = main_root / ".worktreeinclude"
    if not include.exists() and not include.is_symlink():
        return []
    if include.is_symlink() or not include.is_file():
        sys.exit(f"{include} must be a regular file.")
    ignored = set(git("ls-files", "--others", "--ignored", "--exclude-standard", "-z",
                      cwd=main_root).split("\0"))
    matched = set(git("ls-files", "--others", "--ignored", "--exclude-from=.worktreeinclude", "-z",
                      cwd=main_root).split("\0"))
    selected = []
    for name in sorted((ignored & matched) - {""}):
        relative = Path(name)
        if (not relative.parts or relative.is_absolute() or ".." in relative.parts
                or ".git" in relative.parts):
            sys.exit(f"Unsafe path in .worktreeinclude result: {name}")
        source = main_root / relative
        try:
            if source.is_symlink():
                os.readlink(source)
            elif source.is_file():
                with source.open("rb"):
                    pass
            elif source.is_dir():
                # Git reports nested repositories, including linked checkouts, as directory entries.
                continue
            else:
                sys.exit(f"Could not copy .worktreeinclude path: {name}")
        except OSError as exc:
            sys.exit(f"Could not read .worktreeinclude file {name}: {exc}")
        selected.append(name)
    return selected


def copy_worktree_includes(main_root, checkout, names):
    copies = []
    for name in names:
        relative = Path(name)
        if (not relative.parts or relative.is_absolute() or ".." in relative.parts
                or ".git" in relative.parts):
            raise IncludeError(f"Unsafe path in .worktreeinclude result: {name}")
        source = main_root / relative
        destination = checkout / relative
        parent = checkout
        for part in relative.parts[:-1]:
            parent /= part
            if parent.is_symlink():
                raise IncludeError(f"Cannot copy .worktreeinclude path across a symlink: {parent}")
            if parent.exists() and not parent.is_dir():
                raise IncludeError(f"Cannot copy .worktreeinclude path over a file: {parent}")
        if destination.exists() or destination.is_symlink():
            continue
        try:
            ignored = subprocess.run(["git", "check-ignore", "-q", "--", name], cwd=checkout,
                                     stderr=subprocess.DEVNULL).returncode == 0
        except OSError as exc:
            raise IncludeError(f"Could not check .worktreeinclude path {name}: {exc}")
        if not ignored:
            raise IncludeError(f".worktreeinclude path is not ignored in the new checkout: {name}. "
                               "Commit its ignore rule or remove it from .worktreeinclude.")
        copies.append((name, relative, source, destination))
    for name, relative, source, destination in copies:
        parent = checkout
        for part in relative.parts[:-1]:
            parent /= part
            if parent.is_symlink():
                raise IncludeError(f"Cannot copy .worktreeinclude path across a symlink: {parent}")
            if parent.exists():
                if not parent.is_dir():
                    raise IncludeError(f"Cannot copy .worktreeinclude path over a file: {parent}")
            else:
                try:
                    parent.mkdir()
                except OSError as exc:
                    raise IncludeError(f"Could not create .worktreeinclude directory {parent}: {exc}")
        try:
            if source.is_symlink():
                destination.symlink_to(os.readlink(source))
            elif source.is_file():
                shutil.copy2(source, destination)
            else:
                raise IncludeError(f"Could not copy .worktreeinclude path: {name}")
        except OSError as exc:
            raise IncludeError(f"Could not copy .worktreeinclude file {name}: {exc}")


def discard_partial_checkout(main_root, target, branch):
    commands = [["worktree", "remove", "--force", str(target)]]
    if branch:
        commands.append(["branch", "-D", branch])
    for command in commands:
        result = subprocess.run(["git", *command], cwd=main_root,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if result.returncode:
            return False
    return True


def input_path(tree, name):
    relative = Path(name)
    if not relative.parts or relative.is_absolute() or ".." in relative.parts:
        sys.exit("Use checkout-relative input paths.")
    path = tree / relative
    if path.is_symlink() or path.resolve() != path:
        sys.exit("Input crosses a symlink.")
    return path


def input_repository(path):
    probe = path if path.is_dir() else path.parent
    while not probe.exists():
        probe = probe.parent
    return Path(git("rev-parse", "--show-toplevel", cwd=probe)).resolve()


def workspace_input(name, source, roots):
    """Return the checkout-relative path and the checkout an explicit path names (None for a relative path)."""
    path = Path(name)
    if not path.parts or ".." in path.parts:
        sys.exit("Use checkout-relative input paths or a path inside a workspace checkout.")
    owner = None
    if path.is_absolute():
        for anc in (*reversed(path.parents), path):
            if owner is not None and anc.is_symlink():
                sys.exit("Input crosses a symlink.")
            resolved = anc.resolve()
            if resolved in roots:
                owner, relative = resolved, path.relative_to(anc)
        if owner is None:
            sys.exit("Use checkout-relative input paths or a path inside a workspace checkout.")
    else:
        relative = path
        raw = source / path
        nested = [root for root in roots
                  if root != source and root.is_relative_to(source) and raw.is_relative_to(root)]
        if nested:
            owner = max(nested, key=lambda root: len(root.parts))
            relative = raw.relative_to(owner)
    root = owner or source
    located = input_path(root, relative)
    repository = input_repository(located)
    if repository != root:
        sys.exit(f"Required input is inside a nested Git repository: {repository}. "
                 "Open a session in that repository and rerun.")
    if owner is not None and not located.exists():
        sys.exit(f"Required input not found: {located}")
    return str(relative), owner


def check_clean(owner, name, hint=""):
    if git("--literal-pathspecs", "status", "--porcelain", "--ignored",
           "--untracked-files=all", "--", name, cwd=owner):
        sys.exit(f"Required input is dirty or ignored: {owner / name}.{hint}")


def check_start(owner, name, start, accept_task_input):
    check_clean(owner, name)
    try:
        version = git("rev-parse", "--verify", "--quiet", f"{start}:{name}", cwd=owner)
    except subprocess.CalledProcessError:
        sys.exit(f"Required input not found in the task's start revision: {name}")
    if (not accept_task_input and (owner / name).exists()
            and git("rev-parse", "--verify", f"HEAD:{name}", cwd=owner) != version):
        sys.exit(f"Required input differs from the task revision: {owner / name}. Update the task branch, "
                 "or rerun with --accept-task-input to use the task revision's version.")


def check_current(owner, name, ref):
    def differs(*revisions):
        return subprocess.run(["git", "--literal-pathspecs", "diff", "--quiet", "--no-ext-diff",
                               *revisions, "--", name], cwd=owner).returncode != 0

    # The task may edit its own inputs. Only newer changes on this side make them stale.
    if differs(ref + "...HEAD") and differs(ref, "HEAD"):
        sys.exit(f"Required input changed since the task branched: {owner / name}. Update the task branch, "
                 "or rerun with --accept-task-input to use the task checkout's version.")


def default_branch(source, refs):
    default = git("for-each-ref", "--format=%(symref)", "refs/remotes/origin/HEAD", cwd=source)
    if default:
        return default.removeprefix("refs/remotes/origin/")
    names = {name for name in ("main", "master") if "refs/heads/" + name in refs}
    return names.pop() if len(names) == 1 else None


def default_ref(source, refs):
    name = default_branch(source, refs)
    if not name:
        return None
    for ref in ("refs/heads/" + name, "refs/remotes/origin/" + name):
        if ref in refs:
            return ref
    return None


def short_ref(ref):
    for prefix in ("refs/heads/", "refs/remotes/"):
        if ref.startswith(prefix):
            return ref[len(prefix):]
    return ref


def branch_merged(source, ref, target):
    return subprocess.run(["git", "merge-base", "--is-ancestor", ref, target], cwd=source,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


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
        default = default_branch(source, refs)
        if not default or git("branch", "--show-current", cwd=source) != default:
            sys.exit("Specify --base before creating from a non-default or unclear branch.")
    return git("rev-parse", "--verify", "--end-of-options",
               (requested_base or "HEAD") + "^{commit}", cwd=source), False


def find(args):
    if bool(args.branch) == bool(args.plan):
        sys.exit("Pass --find with either --branch or --plan.")
    source, trees, main_root, _, roots = workspace()
    if args.branch:
        if git("branch", "--show-current", cwd=source) == args.branch:
            return source
        matches = [path for path, name in trees if name == "refs/heads/" + args.branch]
        missing = f"No checkout has branch {args.branch}."
    else:
        plan, owner = workspace_input(args.plan, source, roots)
        if owner or input_path(source, plan).exists():
            matches = [owner or source]
        else:
            matches = [root for root in roots if input_path(root, plan).exists()]
        missing = f"No checkout contains {plan}."
    if not matches:
        sys.exit(missing)
    if len(matches) > 1:
        sys.exit("Multiple checkouts match. Specify --branch.")
    path = matches[0]
    verify_registered(path, dict(trees).get(path), source, main_root)
    return path


def remove(args):
    source, trees, main_root, _, _ = workspace()
    branch = args.remove
    if not branch or branch.startswith("-") or branch == "HEAD":
        sys.exit("Use a branch name with --remove.")
    ref = "refs/heads/" + branch
    if subprocess.run(["git", "check-ref-format", ref], cwd=source,
                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
        sys.exit(f"Invalid branch name: {branch}")
    refs = list_refs(source, "refs/heads", "refs/remotes")
    if ref not in refs:
        sys.exit(f"No local branch named {branch}.")
    default = default_ref(source, refs)
    if default and ref == default:
        sys.exit(f"Refusing to remove the default branch: {branch}.")
    matches = [path for path, name in trees if name == ref]
    if len(matches) > 1:
        sys.exit("Multiple matching checkouts.")
    removed = None
    if matches:
        path = matches[0]
        if path == main_root or path.resolve() == main_root:
            sys.exit(f"Refusing to remove the main checkout: {main_root}.")
        if path == source or path.resolve() == source:
            sys.exit(f"Refusing to remove the current session checkout: {path}.")
        verify_registered(path, ref, source, main_root)
        if git("status", "--porcelain", "--untracked-files=all", cwd=path):
            sys.exit(f"Checkout is not clean: {path}. Commit, stash or move changes before cleanup.")
        result = subprocess.run(["git", "worktree", "remove", str(path)], cwd=main_root,
                                capture_output=True)
        if result.returncode:
            detail = os.fsdecode(result.stderr or result.stdout).strip()
            sys.exit(f"Could not remove checkout {path}: {detail or 'git worktree remove failed'}")
        removed = path
    lines = [f"Removed checkout {removed}."] if removed else []
    if args.keep_branch:
        lines.append(f"Kept branch {branch} (--keep-branch).")
        return "\n".join(lines)
    if default is None:
        lines.append(f"Kept branch {branch}: default branch could not be resolved.")
        return "\n".join(lines)
    if not branch_merged(source, ref, default):
        lines.append(f"Kept branch {branch}: not merged into {short_ref(default)}.")
        return "\n".join(lines)
    result = subprocess.run(["git", "branch", "-D", branch], cwd=source, capture_output=True)
    if result.returncode:
        detail = os.fsdecode(result.stderr or result.stdout).strip()
        lead = f"Removed checkout {removed}, but could" if removed else "Could"
        sys.exit(f"{lead} not delete branch {branch}: {detail}")
    lines.append(f"Deleted merged branch {branch}.")
    return "\n".join(lines)


def exclude(args):
    directory = args.exclude.rstrip("/")
    if (not re.fullmatch(r"[A-Za-z0-9_.-]+(/[A-Za-z0-9_.-]+)*", directory)
            or {".", "..", ".git"} & set(directory.lower().split("/"))):
        sys.exit("Use a plain checkout-relative directory to exclude.")
    source, trees, main_root, _, _ = workspace()
    path = input_path(source, directory)
    ensure_ignored(main_root, source, directory, trees, args.allow_exclude)
    return path


def select(args):
    source, trees, main_root, linked, roots = workspace()
    if git("rev-parse", "--show-superproject-working-tree", cwd=source):
        sys.exit("Task checkouts are unsupported inside a submodule. Work in place if the user agrees.")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", args.task):
        sys.exit("Use a short lowercase task slug.")
    plan, plan_owner = workspace_input(args.plan, source, roots) if args.plan else (None, None)
    inputs = [workspace_input(name, source, roots) for name in args.input]
    if plan:
        inputs.append((plan, plan_owner))
    inputs = [(name, owner or source) for name, owner in inputs]
    linked_branches = {path: name for path, name in linked if name}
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
    elif (plan and plan_owner in (None, source) and not args.branch and not args.base
          and not input_path(source, plan).exists()):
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
        verify_registered(path, ref, source, main_root)
        for name, owner in inputs:
            compare = owner != path and not args.accept_task_input
            if compare:
                check_clean(owner, name, " Clean it, or rerun with --accept-task-input "
                                         "to use the task checkout's version.")
            if not input_path(path, name).exists():
                sys.exit(f"Missing task input: {name}")
            if compare:
                check_current(owner, name, ref)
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
    if (existing or track) and not args.branch:
        sys.exit(f"Branch already exists{' on a remote' if track else ''}: {branch}. "
                 "Confirm its identity with --branch.")
    for name, owner in inputs:
        check_start(owner, name, start, args.accept_task_input)
    include_files = worktree_includes(main_root)
    ensure_ignored(main_root, main_root, args.directory, trees,
                   args.allow_exclude or args.directory == DEFAULT_DIRECTORY)
    options = [target, branch] if existing else ["-b", branch, target, start]
    if track:
        options.insert(0, "--track")
    try:
        git("worktree", "add", *options, cwd=main_root)
    except subprocess.CalledProcessError as exc:
        sys.exit(f"git worktree add failed with exit {exc.returncode}. Branch {branch} or checkout {target} "
                 "may already exist. Fix the cause, such as a post-checkout hook, then rerun to resume.")
    try:
        copy_worktree_includes(main_root, target, include_files)
    except IncludeError as exc:
        if not discard_partial_checkout(main_root, target, None if existing else branch):
            leftover = f"checkout {target}" + ("" if existing else f" and branch {branch}")
            sys.exit(f"{exc} Cleanup failed; remove {leftover} manually.")
        sys.exit(str(exc))
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", nargs="?", help="task slug to select or create a checkout for")
    parser.add_argument("--find", action="store_true",
                        help="print the registered checkout for --branch or --plan and change nothing")
    parser.add_argument("--exclude", metavar="DIRECTORY",
                        help="ensure this directory is git-ignored in the current checkout")
    parser.add_argument("--remove", metavar="BRANCH",
                        help="remove a clean task checkout and delete its local branch if merged")
    parser.add_argument("--keep-branch", action="store_true",
                        help="keep the local branch when using --remove")
    parser.add_argument("--branch")
    parser.add_argument("--base")
    parser.add_argument("--existing", action="store_true",
                        help="require the local branch to already exist")
    parser.add_argument("--linked", action="store_true",
                        help="require a linked worktree, refusing the main checkout")
    parser.add_argument("--accept-task-input", action="store_true",
                        help="use the task's input version when it differs from the named or session checkout")
    parser.add_argument("--plan",
                        help="plan file or OpenSpec change directory, checkout-relative or workspace-absolute")
    parser.add_argument("--input", action="append", default=[],
                        help="required input path, checkout-relative or workspace-absolute")
    parser.add_argument("--directory", default=DEFAULT_DIRECTORY)
    parser.add_argument("--allow-exclude", action="store_true",
                        help="permit adding a directory to the shared local Git exclude file")
    args = parser.parse_args()
    if args.keep_branch and args.remove is None:
        parser.error("--keep-branch requires --remove")
    if ((args.task is not None) + args.find + (args.exclude is not None)
            + (args.remove is not None) != 1):
        parser.error("pass exactly one of a task slug, --find, --exclude or --remove")
    for variable in GIT_LOCATION_VARS:
        os.environ.pop(variable, None)
    try:
        print(remove(args) if args.remove is not None
              else find(args) if args.find
              else exclude(args) if args.exclude is not None
              else select(args))
    except (OSError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
