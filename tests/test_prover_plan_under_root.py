"""F113, found by its hostile review (promise): "only the roadmap and the checklist may change after the tag"
(contract, section 10). The plan files are read from `root` ("root": where the docs live, from the folder of
.claude/), and the prover looks for them from the folder of `.claude/`: in a library whose repo is a folder below
its `.claude/`, a line added to the roadmap after the rc reads as code that changed, and the proof is lost."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_rc  # noqa: E402
from test_rc import GAME_ROADMAP, LIB_CHECKLIST, LIB_ROADMAP, sh  # noqa: E402


class ALibraryWhoseRepoIsBelowItsClaudeFolderTest(test_rc.Arcade):
    """The library keeps `.claude/` in `lib` and its repo, with the docs, in `lib/repo` (`root: repo`)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name).resolve()
        self.lib, self.one = self.dir / "lib", self.dir / "games" / "one"
        self.repo = self.lib / "repo"
        (self.dir / ".claude").mkdir()
        (self.dir / ".claude" / "flow-workspace.json").write_text(json.dumps(
            {"title": "Arcade", "home": "lib", "projects": {"lib": "lib", "one": "games/one"}}))
        (self.lib / ".claude").mkdir(parents=True)
        (self.repo / "docs").mkdir(parents=True)
        (self.lib / ".claude" / "flow.json").write_text(json.dumps(
            {"title": "Lib", "root": "repo", "version": "VERSION", "language": "pt", "ids": "FT", "hand_proof": ["T1"],
             "ship": "direct", "branches": {"integration": "dev", "stable": "main", "feature": "feature/"},
             "provers": ["one"]}))
        (self.repo / "docs" / "ROADMAP.md").write_text(LIB_ROADMAP)
        (self.repo / "docs" / "CHECKLIST.md").write_text(LIB_CHECKLIST)
        (self.repo / "VERSION").write_text("0.3.0\n")
        for args in (["init", "-q", "-b", "main"], ["config", "user.email", "t@example.com"],
                     ["config", "user.name", "t"], ["config", "core.autocrlf", "false"], ["add", "-A"],
                     ["commit", "-qm", "base"], ["switch", "-qc", "dev"]):
            sh(self.repo, "git", *args)
        self.write(self.one, {"title": "One", "ids": "G", "uses": {"lib": "addons/lib"}}, GAME_ROADMAP,
                   "| Id | Feature | State |\n|---|---|---|\n", "0.1.0")
        sh(self.one, "git", "clone", "-q", str(self.repo), "addons/lib")

    def test_the_plan_changed_after_the_rc_keeps_the_proof(self):
        (self.repo / "rc1.txt").write_text("rc1")
        for args in (["add", "-A"], ["commit", "-qm", "rc1"], ["tag", "v0.3.0-rc1"]):
            sh(self.repo, "git", *args)
        self.move(self.one, "v0.3.0-rc1")
        self.notes(self.one)
        self.assertEqual(self.flow(self.lib).count("🔴"), 0, "the config of the library has no red warning")
        self.assertIn("`v0.3.0-rc1` foi provada por one", self.flow(self.lib, "--next"))  # the proof holds here
        for doc in ("ROADMAP.md", "CHECKLIST.md"):
            with (self.repo / "docs" / doc).open("a") as f:
                f.write("\n")
        sh(self.repo, "git", "commit", "-qam", "the plan")
        self.assertIn("`/release --close`", self.flow(self.lib, "--next"))


if __name__ == "__main__":
    unittest.main()
