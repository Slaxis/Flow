"""`flow.py --config --language=en --no-tips`: the language typed with `=`, as argparse takes any option, is written
beside the flag typed after it, as `--language en` is (F47); and `--effort=low` the same (F103)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FLOW = ROOT / "skills" / "flow" / "scripts" / "flow.py"
PLAN_PT = "| Id | Feature | Depende de | Estado | Prova |\n|---|---|---|---|---|\n| F1 | one | | todo | |\n"


class ValuedWithEqualsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name) / "p"
        (self.dir / ".claude").mkdir(parents=True)
        (self.dir / "docs").mkdir()
        self.cfg = self.dir / ".claude" / "flow.json"
        self.cfg.write_text(json.dumps({"title": "T", "ids": "F"}), encoding="utf-8")
        (self.dir / "docs" / "CHECKLIST.md").write_text(PLAN_PT, encoding="utf-8")

    def flow(self, *args):
        return subprocess.run([sys.executable, str(FLOW), *args], cwd=self.dir, capture_output=True, text=True,
                              encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))

    def kept(self) -> dict:
        return json.loads(self.cfg.read_text(encoding="utf-8"))

    def test_the_setup_each_spelling_is_taken_where_no_flag_follows_it(self):
        self.assertEqual(self.flow("--config", "--language=en").returncode, 0)
        self.assertEqual(self.kept()["language"], "en")
        self.assertEqual(self.flow("--config", "--no-tips", "--language=pt").returncode, 0)
        self.assertEqual((self.kept()["language"], self.kept()["flags"]), ("pt", {"tips": False}))
        self.assertEqual(self.flow("--config", "--language", "en", "--tips").returncode, 0, "with a space, a flag after it")

    def test_the_language_typed_with_equals_is_written_beside_the_flag_after_it(self):
        done = self.flow("--config", "--language=en", "--no-tips")
        self.assertEqual(done.returncode, 0, done.stderr.strip().splitlines()[-1:])
        self.assertEqual((self.kept().get("language"), self.kept().get("flags")), ("en", {"tips": False}))
        self.assertIn("| language | English (`en`) | kept in the project |", done.stdout)

    def test_the_effort_typed_with_equals_is_written_beside_the_flag_after_it(self):
        done = self.flow("--config", "--effort=low", "--verify")
        self.assertEqual(done.returncode, 0, done.stderr.strip().splitlines()[-1:])
        self.assertEqual((self.kept().get("effort"), self.kept().get("flags")), ("low", {"verify": True}))


if __name__ == "__main__":
    unittest.main()
