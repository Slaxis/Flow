"""What is underway is finished before anything else: a new test is not asked over a correction already `doing` (F70), and another correction does not
start before it (F124). `semi` asks for the yes of a round once."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow  # noqa: E402


class UnderwayTest(unittest.TestCase):
    setUp, tearDown = test_flow.FlowTest.setUp, test_flow.FlowTest.tearDown
    run_flow, set_states = test_flow.FlowTest.run_flow, test_flow.FlowTest.set_states
    auto, direct = test_flow.FlowTest.auto, test_flow.FlowTest.direct

    def asked_two_corrections(self, mode, *named, inside=False):
        """The release waits only for its test, and the test of its version asked two corrections: F5 and F6, `inside` its pack or in none."""
        self.direct()
        path = self.dir / ".claude" / "flow.json"
        path.write_text(path.read_text().replace('"mode": "auto"', f'"mode": "{mode}"'))
        road = self.dir / "docs" / "ROADMAP.md"
        text = road.read_text().replace("| F5 | loose one | |", "| F5 | loose one | |\n| F6 | another | |")
        road.write_text(text.replace("| F2, F3, F4 |", "| F2, F3, F4, F5, F6 |") if inside else text)
        self.states("todo", "todo")
        self.run_flow("--notes", "0.2.0", "--fates", "entrou=2", "--kinds", "correção=2", *named)

    def states(self, f5, f6):
        self.set_states(F2="dev", F3="dev", F4="dev", F5=f5, F6=f6)

    def test_auto_finishes_the_correction_underway_before_asking_a_new_test(self):
        self.asked_two_corrections("auto")
        self.assertTrue(self.auto()["run"].startswith("/feature"), "the setup: the correction is to build")
        self.states("doing", "dev")
        self.assertEqual(self.auto()["run"], "/feature [F5] --dont-ask")

    def test_every_mode_finishes_the_one_underway_with_another_to_do(self):
        for mode in ("auto", "semi"):
            self.asked_two_corrections(mode)
            self.states("doing", "todo")
            st = self.auto()
            self.assertEqual((st["run"], st["ids"], st["stop"]), ("/feature [F5] --dont-ask", ["F5"], False), f"{mode}: its plan had the yes")
        self.asked_two_corrections("manual")
        self.states("doing", "todo")
        self.assertTrue(self.run_flow("--next").startswith("👉 `/feature [F5]` ·"))

    def test_semi_asks_for_the_yes_of_the_round_once(self):
        self.asked_two_corrections("semi", "--round", "F5,F6", inside=True)
        st = self.auto()
        self.assertEqual((st["run"], st["kind"], st["then"]), (None, "plan", "/feature [F5, F6] --dont-ask --release"))
        self.states("doing", "todo")
        self.assertEqual((st := self.auto())["run"], "/feature [F5] --dont-ask", st)
        self.states("dev", "todo")
        (self.dir / "version.txt").write_text('version = "0.2.1"\n')  # a batch in dev moves the version
        self.assertEqual((st := self.auto())["run"], "/feature [F6] --dont-ask --release", st)


if __name__ == "__main__":
    unittest.main()
