"""F97: `--sync` sees a merge into the local dev, pushed or not (found by the hostile review of F93)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_flow import CHECKLIST, ROADMAP, SCRIPT, sh  # noqa: E402


class SyncSeesTheLocalMergeTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name) / "repo"
        remote = Path(tmp.name) / "remote.git"
        (self.dir / ".claude").mkdir(parents=True)
        (self.dir / "docs").mkdir()
        (self.dir / ".claude" / "flow.json").write_text(json.dumps({
            "title": "Test", "ids": "F", "version": "version.txt", "git": True, "ship": "pr",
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

    def test_a_merge_into_local_dev_not_pushed_is_dev(self):
        # the same hand merge as test_sync_moves_a_merged_branch_to_dev_and_fix_writes_it, in a repo with a remote
        sh(self.dir, "git", "checkout", "-qb", "feature/F3-third")
        (self.dir / "f3.txt").write_text("x")
        sh(self.dir, "git", "add", "-A")
        sh(self.dir, "git", "commit", "-qm", "F3")
        sh(self.dir, "git", "checkout", "-q", "dev")
        sh(self.dir, "git", "merge", "-q", "--no-ff", "-m", "merge F3", "feature/F3-third")
        out = subprocess.run([sys.executable, str(SCRIPT), "--sync"], cwd=self.dir, capture_output=True,
                             text=True, encoding="utf-8")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("F3: todo -> dev", out.stdout)


if __name__ == "__main__":
    unittest.main()
