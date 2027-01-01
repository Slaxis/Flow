"""F242: a value of the ledger a hand broke stops no hand test. The line with it is left out and said, and what is typed again counts once."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow  # noqa: E402


def project():
    """The class of the project these tests borrow, not named here: the loader would run all its tests again."""
    return next(c for c in vars(test_flow).values() if isinstance(c, type)
                and "test_a_line_of_the_ledger_nobody_can_read_is_left_out_and_the_rest_is_read" in vars(c))


class ANumberInQuotesTest(unittest.TestCase):
    setUp, tearDown = project().setUp, project().tearDown

    def hand_test_after(self, line):
        """The hand test typed after this line, and the lines the ledger has then."""
        ledger = self.dir / ".claude" / "flow-ledger.jsonl"
        ledger.write_text(json.dumps(line) + "\n", encoding="utf-8")
        out = subprocess.run([sys.executable, str(test_flow.SCRIPT), "--notes", "0.2.0", "--fates", "approved=1"],
                             cwd=self.dir, capture_output=True, text=True, encoding="utf-8")
        return out, ledger.read_text(encoding="utf-8").count("\n")

    def only_the_broken_one_is_left_out(self, good, bad):
        out, kept = self.hand_test_after(good)
        self.assertEqual((out.returncode, kept), (0, 2), out.stderr)
        self.assertNotIn("não foi lida", out.stdout)
        out, kept = self.hand_test_after(bad)
        self.assertEqual((out.returncode, kept), (0, 2), out.stderr)
        self.assertIn("1 linha do histórico não foi lida (1); nada foi apagado", out.stdout)

    def test_the_accepted_findings_of_a_batch(self):
        line = lambda n: {"kind": "feature", "version": "0.2.0", "ids": ["F2"], "hostile": {"bugs": 1, "accepted": n}}
        self.only_the_broken_one_is_left_out(line(1), line("1"))

    def test_the_reviews_of_a_batch_that_are_no_counts(self):
        self.only_the_broken_one_is_left_out({"kind": "feature", "version": "0.2.0", "hostile": {}}, {"kind": "feature", "version": "0.2.0", "hostile": 3})

    def test_the_satisfaction_of_the_test_before(self):
        line = lambda s: {"kind": "notes", "version": "0.1.0", "approve": 1, "expand": 0, "correct": 1, "satisfaction": s}
        self.only_the_broken_one_is_left_out(line(0.5), line("0.5"))
        self.only_the_broken_one_is_left_out(line(None), line("0.5"))  # a test of only questions has no score, and is read

    def test_what_entered_the_round_written_with_no_list(self):
        line = lambda **named: {"kind": "notes", "version": "0.1.0", "approve": 0, "expand": 1, "correct": 1, **named}
        self.only_the_broken_one_is_left_out(line(round=["F2"], ideas={"F3": "Second"}), line(round="F2"))
        self.only_the_broken_one_is_left_out(line(round=["F2"], ideas={"F3": "Second"}), line(round=["F2"], ideas=["F3"]))


if __name__ == "__main__":
    unittest.main()
