"""F99, found by its hostile review (collision): a commit of dev and the tip of a branch just cut from it are the same key (a
sha). Once another feature catches up with dev by a merge, that dev commit is a parent of a merge in dev's history,
and the copy of a feature pushed right after it was cut from there reads as merged, though its work is local."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_flow import CHECKLIST, ROADMAP, SCRIPT, sh  # noqa: E402


class ABranchPushedWhenCutIsNotMergedTest(unittest.TestCase):
    def test_the_pushed_copy_of_a_branch_cut_from_a_caught_up_dev_commit_is_not_dev(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        d = Path(tmp.name) / "repo"
        remote = Path(tmp.name) / "remote.git"
        (d / ".claude").mkdir(parents=True)
        (d / "docs").mkdir()
        (d / ".claude" / "flow.json").write_text(json.dumps({
            "title": "Test", "ids": "F", "version": "version.txt", "git": True, "ship": "pr", "provider": "none",
            "branches": {"integration": "dev", "stable": "main", "feature": "feature/"},
            "limits": {"built": 1, "review": 3}}))
        (d / "version.txt").write_text('version = "0.2.0"\n')
        (d / "docs" / "ROADMAP.md").write_text(ROADMAP)
        (d / "docs" / "CHECKLIST.md").write_text(CHECKLIST)
        sh(tmp.name, "git", "init", "-q", "--bare", str(remote))
        for args in (["init", "-q", "-b", "main"], ["config", "user.email", "t@t"], ["config", "user.name", "t"],
                     ["add", "-A"], ["commit", "-qm", "base"], ["branch", "dev"],
                     ["remote", "add", "origin", str(remote)],
                     ["checkout", "-qb", "feature/F2-second", "dev"]):  # F2 is built on the dev of then
            sh(d, "git", *args)
        (d / "f2.txt").write_text("F2")
        for args in (["add", "-A"], ["commit", "-qm", "F2"], ["checkout", "-q", "dev"]):
            sh(d, "git", *args)
        (d / "version.txt").write_text('version = "0.2.1"\n')  # dev moves: a bump of an earlier batch
        for args in (["commit", "-qam", "bump 0.2.1"],
                     # F3 is cut from that dev and pushed at once, as many do; its work stays local for now
                     ["checkout", "-qb", "feature/F3-third", "dev"], ["push", "-q", "-u", "origin", "feature/F3-third"]):
            sh(d, "git", *args)
        (d / "f3.txt").write_text("F3, in progress")
        for args in (["add", "-A"], ["commit", "-qm", "F3 wip"],
                     # F2 catches up with dev by a merge, and is merged into dev with a merge commit
                     ["checkout", "-q", "feature/F2-second"], ["merge", "-q", "--no-edit", "dev"],
                     ["checkout", "-q", "dev"], ["merge", "-q", "--no-ff", "-m", "merge F2", "feature/F2-second"],
                     ["push", "-q", "origin", "main", "dev"]):
            sh(d, "git", *args)
        # F3 was never merged: dev holds no commit of its own
        self.assertNotEqual(subprocess.run(["git", "merge-base", "--is-ancestor", "feature/F3-third", "dev"],
                                           cwd=d).returncode, 0)
        out = subprocess.run([sys.executable, str(SCRIPT), "--sync"], cwd=d, capture_output=True, text=True,
                             encoding="utf-8")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertNotIn("F3: todo -> dev", out.stdout)
        self.assertIn("F3: todo -> doing", out.stdout)


if __name__ == "__main__":
    unittest.main()
