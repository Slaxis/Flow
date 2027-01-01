"""F257: in a project of a few files the propagation is high by nature: it has no number, asks for no remedy, and the screen says why."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_canon_what_was_not_read as not_read  # noqa: E402

sys.path.insert(0, str(not_read.FLOW.parent))
from health.scoreboard import FEW, canon_score, too_small  # noqa: E402

TEST = "from pkg import main\n\ndef test_it():\n    assert main\n"


def star(n, more=None):
    """A program of `n` files in order: the one that runs imports `rules`, and each other file too. No cycle."""
    files = {"pkg/rules.py": "X = 1\n", "pkg/main.py": "".join(f"from pkg import f{i}\n" for i in range(n - 2)) + "from pkg import rules\n"}
    return {**files, **{f"pkg/f{i}.py": "from pkg import rules\nY = rules.X\n" for i in range(n - 2)}, "tests/test_it.py": TEST, **(more or {})}


class Project(not_read.Repo):
    def setUp(self):
        super().setUp()
        self.write({".claude/flow.json": json.dumps({"title": "T", "ids": "F", "language": "en", "version": "VERSION"}), "VERSION": "0.0.1\n",
                    "docs/CHECKLIST.md": "| Id | Feature | Depends on | State | Proof |\n|---|---|---|---|---|\n| F1 | a | | todo | |\n",
                    "docs/ROADMAP.md": "## Backlog\n\n| Id | Item | Release |\n|---|---|---|\n| F1 | a | |\n"})

    def flow(self, *args):
        out = subprocess.run([sys.executable, str(not_read.FLOW), *args], cwd=self.root, capture_output=True, encoding="utf-8")
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout


class SmallTest(Project):
    def test_a_few_files_in_order_ask_for_no_remedy_and_the_screen_says_why(self):
        self.write(star(7))
        block = self.flow("--canon", "One")
        self.assertIn("| propagation | — → 22% ⚪ |", block)
        for said in (block, self.flow("--doctor")):
            line = next(l for l in said.splitlines() if "still small" in l)
            self.assertIn("7 code files", line)
            self.assertIn("propagation looks high without being a problem", line)
        self.assertNotIn("/canon", said)
        self.assertNotIn("not read", said, "it was read: what is said is that it says nothing yet")
        self.assertNotIn("without those names", said)
        self.assertIn("✅", said.splitlines()[2])
        self.assertNotIn("/flow doctor", self.flow("--next"))

    def test_a_rise_of_it_is_no_measure_that_got_worse(self):
        """`/test-notes` makes a note of each row marked worse."""
        self.write(star(9))
        self.flow("--canon", "One")
        for name in ("f5", "f6"):
            (self.root / f"pkg/{name}.py").unlink()
        self.write(star(7))
        said = self.flow("--canon", "Two")
        self.assertRegex(said, r"\| propagation \| 19% → 22% ⚪ \| = \|")
        self.assertIn("0 worse", said)

    def test_a_small_project_with_a_cycle_is_still_told(self):
        self.write(star(7, {"pkg/rules.py": "from pkg import f1\nX = 1\n"}))
        self.flow("--canon", "One")
        said = self.flow("--doctor")
        self.assertRegex(said, r"\| 1 \| `/canon modularize` \| cycles \|")
        self.assertIn("🛑", said)

    def test_a_small_project_no_test_reaches_is_still_told(self):
        self.write(star(7, {"tests/test_it.py": "def test_it():\n    assert True\n"}))
        self.flow("--canon", "One")
        self.assertRegex(self.flow("--doctor"), r"\| 1 \| `/canon test` \| test coverage \|")

    def test_it_counts_again_from_the_size_on(self):
        chain = {f"pkg/f{i}.py": f"from pkg import f{i + 1}\n" for i in range(FEW)}
        whole = {**chain, f"pkg/f{FEW - 1}.py": "X = 1\n"}
        found = self.canon(whole)["summary"]
        self.assertEqual(found["source_files"], FEW)
        self.assertGreater(found["propagation_cost"], 0.3)
        self.assertEqual(too_small(found), set())
        (self.root / "pkg/f0.py").unlink()
        fewer = self.canon()["summary"]
        self.assertEqual((fewer["source_files"], too_small(fewer)), (FEW - 1, {"propagation_cost"}))
        self.assertGreater(canon_score(fewer), canon_score(found), "out of the score, as nobody can act on it")

    def test_a_low_one_stands_at_any_size(self):
        found = self.canon({f"pkg/f{i}.py": "X = 1\n" for i in range(5)})["summary"]
        self.assertEqual((found["propagation_cost"], too_small(found)), (0, set()))


class DiagnosisTest(Project):
    """A remedy whose diagnosis was not confirmed is never written as accepted, and is not asked again until the next measure."""
    def test_it_is_kept_as_what_it_is(self):
        self.write(star(7, {"pkg/rules.py": "from pkg import f1\nX = 1\n"}))
        self.flow("--canon", "One")
        self.assertIn("/flow doctor", self.flow("--next"))
        self.assertIn("Nothing was accepted", self.flow("--doctor", "unconfirmed"))
        line = [json.loads(l) for l in (self.root / ".claude/flow-ledger.jsonl").read_text(encoding="utf-8").splitlines()][-1]
        self.assertEqual((line["kind"], line["answer"]), ("remedy", "unconfirmed"))
        self.assertNotIn("/flow doctor", self.flow("--next") + self.flow())
        screen = self.flow("--doctor")
        self.assertIn("remedy 1 not confirmed on", screen)
        self.assertNotIn("accepted on", screen)
        self.flow("--canon", "Two")
        self.assertIn("/flow doctor", self.flow("--next"), "measured again, it asks again")


if __name__ == "__main__":
    unittest.main()
