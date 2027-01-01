"""F93: the ledger adds its one path to the repo's .gitignore and leaves the rest of the file as the repo has it:
the same bytes, line endings and encoding; a .gitignore it cannot write stops nothing (decision 0005). The cases
came from the hostile reviews of F21 and F95."""
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "flow" / "scripts" / "flow.py"


class LedgerKeepsTheGitignoreTest(unittest.TestCase):
    def repo(self, gitignore: bytes):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        (self.dir / ".claude").mkdir()
        (self.dir / "docs").mkdir()
        (self.dir / ".claude" / "flow.json").write_text(json.dumps({"title": "Test", "ids": "F", "version": "version.txt", "language": "pt"}))
        (self.dir / "version.txt").write_text('version = "0.1.0"\n')
        (self.dir / "docs" / "ROADMAP.md").write_text("| Id | Item | Release |\n|---|---|---|\n| F1 | one | |\n")
        (self.dir / ".gitignore").write_bytes(gitignore)
        for args in (["init", "-q", "-b", "main"], ["config", "user.email", "t@t"], ["config", "user.name", "t"],
                     ["config", "core.autocrlf", "false"], ["add", "-A"], ["commit", "-qm", "base"]):
            subprocess.run(["git", *args], cwd=self.dir, check=True, capture_output=True)

    def flow(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.dir, capture_output=True, encoding="utf-8")

    def notes_lines(self):
        path = self.dir / ".claude" / "flow-ledger.jsonl"
        return [l for l in map(json.loads, path.read_text(encoding="utf-8").splitlines()) if l["kind"] == "notes"]

    def test_the_first_ledger_line_only_adds_to_the_gitignore(self):
        for eol in (b"\n", b"\r\n"):
            with self.subTest(eol=eol):
                before = eol.join([b"node_modules/", b"*.log", b"dist/"]) + eol
                self.repo(before)
                out = self.flow("--notes", "0.1.0", "--fates", "aprovou=1")
                self.assertEqual(out.returncode, 0, out.stderr)
                after = (self.dir / ".gitignore").read_bytes()
                self.assertTrue(after.startswith(before), f"the lines the repo had were rewritten: {after!r}")
                self.assertTrue(after.endswith(b"/.claude/flow-ledger.jsonl" + eol), after)
                self.assertEqual(after.count(b"\r\n"), after.count(b"\n") if eol == b"\r\n" else 0)

    def test_a_gitignore_in_another_encoding_neither_breaks_nor_changes(self):
        before = "# configuração local\nbuild/\n".encode("cp1252")
        self.repo(before)
        out = self.flow("--notes", "0.1.0", "--fates", "aprovou=1")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("Sₜ", out.stdout)
        self.assertEqual(len(self.notes_lines()), 1)
        self.assertTrue((self.dir / ".gitignore").read_bytes().startswith(before))

    def test_a_tracked_ledger_adds_its_lines_once(self):
        """F98, found by the hostile review of F93: a ledger committed by an older Flow is tracked, and git's
        check-ignore never says a tracked file is ignored; decision 0005 says "the first time"."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo(b"dist/\n")
        (self.dir / ".claude" / "flow-ledger.jsonl").write_text("")
        for args in (["add", "-A"], ["commit", "-qm", "an older Flow committed the ledger"]):
            subprocess.run(["git", *args], cwd=self.dir, check=True, capture_output=True)
        outs = [self.flow("--notes", "0.1.0", "--fates", "aprovou=1") for _ in range(3)]
        self.assertEqual([o.returncode for o in outs], [0, 0, 0], outs[0].stderr)
        self.assertEqual((self.dir / ".gitignore").read_bytes().count(b"/.claude/flow-ledger.jsonl"), 1)
        self.assertIn('o ledger está no git: git rm --cached ".claude/flow-ledger.jsonl"', outs[0].stderr)
        self.assertNotIn("o ledger está no git", outs[1].stderr, "said once, when the lines are written")

    def test_a_ledger_in_a_folder_with_brackets_is_ignored_for_real(self):
        """F98, a hypothesis of the same review: `[` and `]` are a pattern in .gitignore, so they are escaped."""
        self.repo(b"dist/\n")
        cfg = self.dir / ".claude" / "flow.json"
        cfg.write_text(json.dumps({**json.loads(cfg.read_text()), "ledger": ".claude/run [1]/flow-ledger.jsonl"}))
        for _ in range(2):
            out = self.flow("--notes", "0.1.0", "--fates", "aprovou=1")
            self.assertEqual(out.returncode, 0, out.stderr)
        ignored = subprocess.run(["git", "check-ignore", "-q", ".claude/run [1]/flow-ledger.jsonl"], cwd=self.dir)
        self.assertEqual(ignored.returncode, 0, (self.dir / ".gitignore").read_bytes())
        self.assertEqual((self.dir / ".gitignore").read_bytes().count(b"flow-ledger.jsonl"), 1)

    def test_the_way_to_untrack_a_ledger_can_be_pasted_as_it_is(self):
        """Found by the hostile review of F98: the hint, unquoted, breaks on a path with a space."""
        self.repo(b"dist/\n")
        cfg = self.dir / ".claude" / "flow.json"
        cfg.write_text(json.dumps({**json.loads(cfg.read_text()), "ledger": ".claude/run 1/flow-ledger.jsonl"}))
        (self.dir / ".claude" / "run 1").mkdir()
        (self.dir / ".claude" / "run 1" / "flow-ledger.jsonl").write_text("")
        for args in (["add", "-A"], ["commit", "-qm", "tracked"]):
            subprocess.run(["git", *args], cwd=self.dir, check=True, capture_output=True)
        out = self.flow("--notes", "0.1.0", "--fates", "aprovou=1")
        self.assertIn('git rm --cached ".claude/run 1/flow-ledger.jsonl"', out.stderr)

    def test_a_gitignore_that_cannot_be_written_does_not_stop_the_ledger(self):
        self.repo(b"dist/\n")
        ignore = self.dir / ".gitignore"
        ignore.chmod(stat.S_IREAD)
        self.addCleanup(ignore.chmod, stat.S_IREAD | stat.S_IWRITE)
        if os.access(ignore, os.W_OK):
            self.skipTest("this system lets the owner write a read-only file")
        out = self.flow("--notes", "0.1.0", "--fates", "aprovou=1")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(len(self.notes_lines()), 1)
        self.assertIn("não consegui pôr o ledger no .gitignore", out.stderr)


if __name__ == "__main__":
    unittest.main()
