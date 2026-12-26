"""Synchronous checkout and fast-forward only updates for the SWG repositories."""
from contextlib import contextmanager
import fcntl
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import config
import install_profile
import server

MODULES = ("src", "dsrc", "exe", "serverdata", "stationapi")


def git(repo, *args, **kwargs):
    command = ["git", "-c", "submodule.recurse=false", "-C", repo] + list(args)
    if kwargs.get("test"):
        return subprocess.call(command, stdout=subprocess.DEVNULL) == 0
    if kwargs.get("raw"):
        return subprocess.check_output(command)
    return subprocess.check_output(command).decode("utf-8", "surrogateescape").rstrip("\n")


def java_block(data, vm):
    """Match a VM's path pair only when both lines are enabled or both disabled."""
    match = re.search(rb"^#These two lines are for VM " + re.escape(vm) + rb" Bit Java[^\n]*\n"
                      rb"(?P<pair>(?P<prefix>#?)environmentVariable=PATH\+=[^\n]+\n"
                      rb"(?P=prefix)environmentVariable=LD_LIBRARY_PATH\+=[^\n]+\n)",
                      data, re.M)
    return match.group("pair") if match else None


def commented(block):
    return b"".join(b"#" + line for line in block.splitlines(True))


def merge_config(repo, old, target, name):
    """Reconcile only installed, unstaged config files. Never stash credentials in Git."""
    path = Path(repo) / name
    if (repo != "exe" or path not in [config.CONFIG / f for f in config.FILES] or
            not install_profile.rendered() or not path.is_file() or path.is_symlink() or
            not git(repo, "diff", "--quiet", "--cached", "HEAD", "--", name, test=True)):
        return None
    for ref in (old, target):
        if not git(repo, "ls-tree", ref, "--", name).startswith("100"):
            return None
    before = path.read_bytes()
    local = before.replace(b"\r\n", b"\n")
    base = git(repo, "show", old + ":" + name, raw=True).replace(b"\r\n", b"\n")
    incoming = git(repo, "show", target + ":" + name, raw=True).replace(b"\r\n", b"\n")
    # The old template hard-coded Oracle. Its replacement token must not
    # turn an already configured connection back into an unset one.
    if name == "linux/default.cfg" and b"DSN=DBSERVICE\n" in incoming:
        base = base.replace(b"\nDSN=//127.0.0.1/swg\n", b"\nDSN=DBSERVICE\n")
    if name == "linux/servercommon.cfg":
        # VM 4.0 moves the active pair. Carry the installed paths to their
        # new location so Git can merge the rest of the file normally.
        original = java_block(base, b"3.0.2 32")
        installed = java_block(local, b"3.0.2 32")
        replacement = java_block(incoming, b"4.0 64")
        if original and not original.startswith(b"#") and replacement and not replacement.startswith(b"#"):
            if not installed:
                return None
            base = base.replace(original, installed, 1)
            if installed.startswith(b"#"):
                # An operator may have selected another VM block.
                incoming = incoming.replace(commented(original), installed, 1)
                incoming = incoming.replace(replacement, commented(replacement), 1)
            elif installed != original:
                incoming = incoming.replace(replacement, installed, 1)
    with tempfile.TemporaryDirectory(dir=".swg") as directory:
        files = []
        for filename, data in (("local", local), ("old", base), ("new", incoming)):
            files.append(str(Path(directory) / filename))
            Path(files[-1]).write_bytes(data)
        result = subprocess.run(["git", "merge-file", "-p"] + files, stdout=subprocess.PIPE)
    if result.returncode:
        return None
    merged = result.stdout
    if b"\r\n" in before and b"\n" not in before.replace(b"\r\n", b""):
        merged = merged.replace(b"\n", b"\r\n")
    return before, merged


@contextmanager
def carry_configs(repo, edits):
    if not edits:
        yield
        return
    # Preserve the same recovery layout as a build interrupted by a power loss.
    backup = Path(".swg/previous")
    backup.mkdir(mode=0o700)
    try:
        for name, (before, _) in edits.items():
            path = Path(repo) / name
            if path.read_bytes() != before or path.is_symlink():
                sys.exit("Config changed during update. Retry after saving edits to " + str(path))
            config.write_file(backup / path, before)
    except BaseException:
        shutil.rmtree(str(backup))
        raise
    applied = False
    try:
        git(repo, "checkout-index", "--force", "--", *edits)
        yield
        applied = True
    finally:
        for name, (before, merged) in edits.items():
            config.write_file(Path(repo) / name, merged if applied else before)
        shutil.rmtree(str(backup))


def plan(repo, branch, update, remote=False):
    """Resolve every ref before checking out any of them. Keep local tags offline."""
    git(repo, "check-ref-format", "--branch", branch)
    local = "refs/heads/" + branch
    tracking = "refs/remotes/origin/" + branch
    tag = "refs/tags/" + branch
    has_local = git(repo, "show-ref", "--quiet", "--verify", local, test=True)
    current = git(repo, "symbolic-ref", "--short", "HEAD") if git(
        repo, "symbolic-ref", "-q", "HEAD", test=True) else None
    if repo == "." and current != branch:
        sys.exit("Update stopped. Check out the configured swg_main_branch ({}) first.".format(branch))
    if remote:
        git(repo, "fetch", "--no-recurse-submodules", "origin", local)
        ref = "FETCH_HEAD"
    elif not has_local and git(repo, "show-ref", "--quiet", "--verify", tag, test=True):
        ref = tag
    elif update:
        git(repo, "fetch", "--no-recurse-submodules", "origin", local + ":" + tracking)
        ref = tracking
    else:
        ref = local if has_local else tracking
    target = git(repo, "rev-parse", "--verify", ref + "^{commit}")
    if has_local and not remote and not git(repo, "merge-base", "--is-ancestor", local, target, test=True):
        sys.exit("{} has local commits. Reconcile {} and origin/{} before updating.".format(repo, branch, branch))
    if current != branch and current and update and not remote and ref != tag:
        sys.exit("{} is on {}. Select it in local.properties or switch to {} first.".format(repo, current, branch))
    old = git(repo, "rev-parse", "HEAD")
    edits = {}
    if old != target:
        incoming = set(git(repo, "diff", "--no-renames", "--name-only", "-z", old, target).split("\0"))
        dirty = set(git(repo, "diff", "--ignore-submodules=all", "--name-only", "-z", "HEAD").split("\0"))
        dirty.update(git(repo, "diff", "--cached", "--name-only", "-z", "HEAD").split("\0"))
        dirty.update(git(repo, "ls-files", "-z", "--others", "--exclude-standard").split("\0"))
        conflicts = []
        for name in sorted((incoming & dirty) - {""}):
            change = merge_config(repo, old, target, name)
            if change is None:
                conflicts.append(name)
            else:
                edits[name] = change
        if conflicts:
            sys.exit("Update stopped. Reconcile local changes in {} first: {}".format(repo, ", ".join(conflicts[:8])))
    return (repo, branch, target, remote or ref == tag, has_local, edits)


def apply(repo, branch, target, detached, has_local, edits):
    with carry_configs(repo, edits):
        if detached:
            git(repo, "checkout", "--detach", target)
        elif has_local:
            git(repo, "checkout", branch)
            git(repo, "merge", "--ff-only", target)
        else:
            git(repo, "checkout", "--track", "-b", branch, "origin/" + branch)
        if git(repo, "rev-parse", "HEAD") != target:
            sys.exit("Unexpected revision in " + repo)
    print("{} {} {}".format(repo, branch, target))


def main(mode, *refs):
    if mode == "legacy":
        # An older Ant process may already be updating the database in
        # parallel with Git. Do not start another pull or discard its index.
        for repo in MODULES:
            pin = git(".", "rev-parse", "--verify", "HEAD:" + repo)
            if (not (Path(repo) / ".git").exists() or
                    not git(repo, "merge-base", "--is-ancestor", pin, "HEAD", test=True) or
                    not git(repo, "diff", "--cached", "--quiet", "HEAD", test=True)):
                sys.exit("Old Ant update stopped. Check {} for an incomplete pull or staged changes. "
                         "Keep the server stopped, review Git and the database, then follow the first "
                         "update instructions in docs/postgresql/INSTALL.md.".format(repo))
        return
    if mode == "parent":
        apply(*plan(".", refs[0], True))
        return
    if mode not in ("checkout", "update") or len(refs) != len(MODULES) + 2:
        sys.exit("Expected checkout or update, five revisions and two Docker override flags")
    missing = [repo for repo in MODULES if not (Path(repo) / ".git").exists()]
    if missing:
        git(".", "submodule", "update", "--init", "--recursive", "--", *missing)
    force_remote = {"dsrc": refs[-2], "serverdata": refs[-1]}
    changes = [plan(repo, branch, mode == "update",
                    force_remote.get(repo, "").lower() in ("yes", "true", "on"))
               for repo, branch in zip(MODULES, refs)]
    for change in changes:
        apply(*change)
    revisions = ["{} {}\n".format(repo, git(repo, "rev-parse", "HEAD")) for repo in (".",) + MODULES]
    Path(".swg").mkdir(mode=0o700, exist_ok=True)
    Path(".swg/revisions").write_text("".join(revisions))


if __name__ == "__main__":
    try:
        Path(".swg").mkdir(mode=0o700, exist_ok=True)
        with open(".swg/lock", "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            server.require_stopped()
            if Path(".swg/previous").exists():
                sys.exit("Recover the interrupted build in .swg/previous before changing revisions.")
            main(*sys.argv[1:])
    except BlockingIOError:
        sys.exit("Another SWG installation or server operation is active")
    except (OSError, ValueError) as error:
        sys.exit(str(error))
    except subprocess.CalledProcessError as error:
        sys.exit("Git operation failed in {}. Nothing will be built.".format(error.cmd[4]))
