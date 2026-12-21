"""F99: --sync reads every copy of a feature's branch (found by the hostile review of F98, there before it)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_flow import CHECKLIST, ROADMAP, SCRIPT, sh  # noqa: E402


class SyncReadsTheRemoteTipTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name) / "repo"
        other = Path(tmp.name) / "other"
        remote = Path(tmp.name) / "remote.git"
        (self.dir / ".claude").mkdir(parents=True)
        (self.dir / "docs").mkdir()
        (self.dir / ".claude" / "flow.json").write_text(json.dumps({
            "title": "Test", "ids": "F", "version": "version.txt", "git": True, "ship": "pr", "provider": "none",
            "branches": {"integration": "dev", "stable": "main", "feature": "feature/"},
            "limits": {"built": 1, "review": 3}}))
        (self.dir / "version.txt").write_text('version = "0.2.0"\n')
        (self.dir / "docs" / "ROADMAP.md").write_text(ROADMAP)
        (self.dir / "docs" / "CHECKLIST.md").write_text(CHECKLIST)
        sh(tmp.name, "git", "init", "-q", "--bare", str(remote))
        for args in (["git", "init", "-q", "-b", "main"], ["git", "config", "user.email", "t@t"],
                     ["git", "config", "user.name", "t"], ["git", "add", "-A"], ["git", "commit", "-qm", "base"],
                     ["git", "branch", "dev"], ["git", "remote", "add", "origin", str(remote)],
                     ["git", "push", "-q", "origin", "main", "dev"]):
            sh(self.dir, *args)
        # the author builds F3 and pushes it
        sh(self.dir, "git", "checkout", "-qb", "feature/F3-third")
        (self.dir / "f3.txt").write_text("x")
        sh(self.dir, "git", "add", "-A")
        sh(self.dir, "git", "commit", "-qm", "F3")
        sh(self.dir, "git", "push", "-q", "-u", "origin", "feature/F3-third")
        sh(self.dir, "git", "checkout", "-q", "main")
        # a reviewer adds a commit to the branch and merges it into dev with a merge commit, elsewhere
        sh(tmp.name, "git", "clone", "-q", str(remote), str(other))
        for args in (["git", "config", "user.email", "r@r"], ["git", "config", "user.name", "r"],
                     ["git", "checkout", "-q", "feature/F3-third"]):
            sh(other, *args)
        (other / "f3.txt").write_text("y")
        sh(other, "git", "commit", "-qam", "review fix")
        sh(other, "git", "push", "-q", "origin", "feature/F3-third")
        sh(other, "git", "checkout", "-q", "dev")
        sh(other, "git", "merge", "-q", "--no-ff", "-m", "merge F3", "feature/F3-third")
        sh(other, "git", "push", "-q", "origin", "dev")
        # the author fetches: origin/dev and origin/feature/F3-third are current, the local branch is not
        sh(self.dir, "git", "fetch", "-q", "origin")

    def test_a_branch_whose_remote_tip_was_merged_is_dev(self):
        out = subprocess.run([sys.executable, str(SCRIPT), "--sync"], cwd=self.dir, capture_output=True,
                             text=True, encoding="utf-8")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("F3: todo -> dev", out.stdout)



class SyncReadsEveryLocalCopyTest(unittest.TestCase):
    def test_a_leftover_branch_of_the_same_id_does_not_hide_the_merged_one(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        d = Path(tmp.name)
        (d / ".claude").mkdir()
        (d / "docs").mkdir()
        (d / ".claude" / "flow.json").write_text(json.dumps({
            "title": "Test", "ids": "F", "version": "version.txt", "git": True, "ship": "pr", "provider": "none",
            "branches": {"integration": "dev", "stable": "main", "feature": "feature/"},
            "limits": {"built": 1, "review": 3}}))
        (d / "version.txt").write_text('version = "0.2.0"\n')
        (d / "docs" / "ROADMAP.md").write_text(ROADMAP)
        (d / "docs" / "CHECKLIST.md").write_text(CHECKLIST)
        for args in (["init", "-q", "-b", "main"], ["config", "user.email", "t@t"], ["config", "user.name", "t"],
                     ["add", "-A"], ["commit", "-qm", "base"], ["branch", "dev"],
                     ["checkout", "-qb", "feature/F3"]):  # a first try, left behind
            sh(d, "git", *args)
        (d / "f3.txt").write_text("first try")
        for args in (["add", "-A"], ["commit", "-qm", "F3 first try"], ["checkout", "-qb", "feature/F3-third", "dev"]):
            sh(d, "git", *args)
        (d / "f3.txt").write_text("second try")
        for args in (["add", "-A"], ["commit", "-qm", "F3"], ["checkout", "-q", "dev"],
                     ["merge", "-q", "--no-ff", "-m", "merge F3", "feature/F3-third"]):
            sh(d, "git", *args)
        out = subprocess.run([sys.executable, str(SCRIPT), "--sync"], cwd=d, capture_output=True, text=True,
                             encoding="utf-8")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("F3: todo -> dev", out.stdout)


if __name__ == "__main__":
    unittest.main()
