"""Exercise worktree commits and pushes against a local Git remote."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "commit_push_worktrees.py"


class WorktreePushTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        self.repo = base / "repo"
        self.remote = base / "remote.git"
        self.other = base / "other"
        self.run_git(base, "init", "--bare", str(self.remote))
        self.run_git(base, "init", "-b", "main", str(self.repo))
        self.run_git(self.repo, "config", "user.name", "Test")
        self.run_git(self.repo, "config", "user.email", "test@example.invalid")
        (self.repo / "file.txt").write_text("initial\n")
        self.run_git(self.repo, "add", "file.txt")
        self.run_git(self.repo, "commit", "-m", "initial")
        self.run_git(self.repo, "remote", "add", "origin", str(self.remote))
        self.run_git(
            self.repo, "worktree", "add", "-b", "other", str(self.other)
        )

    def run_git(self, cwd, *args):
        return subprocess.run(
            ["git", "-C", str(cwd), *args],
            check=True,
            capture_output=True,
            text=True,
        ).stdout

    def run_script(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--repo", str(self.repo), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_commits_and_pushes_each_branch(self):
        (self.repo / "file.txt").write_text("main change\n")
        (self.other / "new.txt").write_text("other change\n")
        result = self.run_script("--message", "test: save changes")
        self.assertEqual(result.returncode, 0, result.stderr)
        for branch, path in (("main", self.repo), ("other", self.other)):
            self.assertEqual(self.run_git(path, "status", "--porcelain"), "")
            local = self.run_git(path, "rev-parse", "HEAD").strip()
            remote = self.run_git(
                self.remote, "rev-parse", f"refs/heads/{branch}"
            ).strip()
            self.assertEqual(local, remote)

    def test_dry_run_does_not_commit_or_push(self):
        (self.repo / "file.txt").write_text("pending\n")
        before = self.run_git(self.repo, "rev-parse", "HEAD")
        result = self.run_script("--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.run_git(self.repo, "rev-parse", "HEAD"), before)
        self.assertTrue(self.run_git(self.repo, "status", "--porcelain"))
        self.assertEqual(self.run_git(self.remote, "for-each-ref"), "")

    def test_stale_worktree_pushes_branch_without_failure(self):
        shutil.rmtree(self.other)
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("stale worktree", result.stderr)
        self.assertEqual(
            self.run_git(self.repo, "rev-parse", "other"),
            self.run_git(self.remote, "rev-parse", "refs/heads/other"),
        )

    def test_locked_missing_worktree_reports_failure(self):
        self.run_git(self.repo, "worktree", "lock", str(self.other))
        shutil.rmtree(self.other)
        result = self.run_script()
        self.assertEqual(result.returncode, 1)
        self.assertIn("worktree unavailable", result.stderr)

    def test_conflicted_branch_is_not_committed_or_pushed(self):
        self.run_git(self.repo, "checkout", "-b", "conflicting")
        (self.repo / "file.txt").write_text("conflicting\n")
        self.run_git(self.repo, "commit", "-am", "conflicting")
        self.run_git(self.repo, "checkout", "main")
        (self.repo / "file.txt").write_text("main\n")
        self.run_git(self.repo, "commit", "-am", "main")
        subprocess.run(
            ["git", "-C", str(self.repo), "merge", "conflicting"],
            capture_output=True,
            check=False,
        )
        result = self.run_script()
        self.assertEqual(result.returncode, 1)
        self.assertIn("unresolved conflicts", result.stderr)
        self.assertTrue(self.run_git(self.repo, "ls-files", "--unmerged"))
        self.assertEqual(
            self.run_git(self.remote, "for-each-ref", "refs/heads/main"), ""
        )


if __name__ == "__main__":
    unittest.main()
