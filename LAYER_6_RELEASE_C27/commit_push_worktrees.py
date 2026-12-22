#!/usr/bin/env python3
"""Commit changes in each Git worktree and push its branch."""

import argparse
from pathlib import Path
import subprocess
import sys


def git(repo, *args, capture=False):
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        text=True,
        capture_output=capture,
        check=False,
    )


def worktrees(repo):
    result = git(repo, "worktree", "list", "--porcelain", "-z", capture=True)
    if result.returncode:
        raise RuntimeError(result.stderr.strip())
    entries = []
    for record in result.stdout.split("\0\0"):
        if not record:
            continue
        fields = {}
        for item in record.split("\0"):
            key, _, value = item.partition(" ")
            fields[key] = value
        entries.append(fields)
    return entries


def commit_changes(path, message, dry_run):
    status = git(
        path,
        "status",
        "--porcelain=v1",
        "--untracked-files=normal",
        capture=True,
    )
    if status.returncode:
        print(
            f"{path}: cannot inspect worktree: {status.stderr.strip()}",
            file=sys.stderr,
        )
        return False
    if not status.stdout:
        return True
    conflicts = git(path, "ls-files", "--unmerged", capture=True)
    if conflicts.returncode or conflicts.stdout:
        print(f"{path}: unresolved conflicts or index error", file=sys.stderr)
        return False
    if dry_run:
        print(f"{path}: would commit changes")
        return True
    print(f"{path}: committing changes", flush=True)
    if git(path, "add", "-A").returncode:
        return False
    return git(path, "commit", "-m", message).returncode == 0


def remote_refs(repo, remote, branches):
    refs = [f"refs/heads/{branch}" for branch in branches]
    result = git(repo, "ls-remote", "--heads", remote, *refs, capture=True)
    if result.returncode:
        raise RuntimeError(result.stderr.strip())
    return dict(
        line.split("\t", 1)[::-1] for line in result.stdout.splitlines()
    )


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo", type=Path, default=Path(__file__).resolve().parents[1]
    )
    parser.add_argument("--remote", default="origin")
    parser.add_argument("--message", default="chore: save worktree changes")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    if not args.message.strip():
        parser.error("--message must not be empty")
    return args


def prepare_branches(entries, message, dry_run, failures):
    branches = {}
    for entry in entries:
        path = Path(entry["worktree"])
        branch = entry.get("branch", "").removeprefix("refs/heads/")
        if not branch:
            if "bare" not in entry:
                failures.append(f"{path}: detached worktree requires a branch")
            continue
        if "prunable" in entry:
            print(
                f"{path}: stale worktree; branch will still be pushed",
                file=sys.stderr,
            )
            branches[branch] = None
        elif not path.is_dir():
            failures.append(
                f"{path}: worktree unavailable; branch will still be pushed"
            )
            branches[branch] = None
        elif commit_changes(path, message, dry_run):
            branches[branch] = path
        else:
            failures.append(f"{path}: commit failed; branch not pushed")
    return branches


def verify_branches(repo, remote_name, branches, failures):
    remote = remote_refs(repo, remote_name, branches)
    for branch, path in branches.items():
        ref = f"refs/heads/{branch}"
        local = git(repo, "rev-parse", "--verify", ref, capture=True)
        if local.returncode or remote.get(ref) != local.stdout.strip():
            failures.append(f"{branch}: remote tip does not match local tip")
        elif path is None:
            print(f"{branch}: pushed; worktree unavailable")
        else:
            status = git(
                path,
                "status",
                "--porcelain=v1",
                "--untracked-files=normal",
                capture=True,
            )
            if status.returncode or status.stdout:
                failures.append(
                    f"{path}: worktree changed or could not be rechecked"
                )
            else:
                print(f"{branch}: pushed and clean")


def main(argv=None):
    args = parse_args(argv)
    repo = args.repo.resolve()
    try:
        entries = worktrees(repo)
    except (OSError, RuntimeError) as error:
        print(f"Cannot list worktrees: {error}", file=sys.stderr)
        return 1
    failures = []
    branches = prepare_branches(entries, args.message, args.dry_run, failures)
    if args.dry_run:
        for branch in branches:
            print(f"Would push {branch} to {args.remote}")
    elif branches:
        refs = [f"refs/heads/{b}:refs/heads/{b}" for b in branches]
        if git(repo, "push", args.remote, *refs).returncode:
            failures.append("Push failed; checking remote branch tips")
        try:
            verify_branches(repo, args.remote, branches, failures)
        except (OSError, RuntimeError) as error:
            failures.append(f"Cannot verify remote tips: {error}")
    for failure in failures:
        print(failure, file=sys.stderr)
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
