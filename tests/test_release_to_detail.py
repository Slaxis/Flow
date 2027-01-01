"""F210: an open release whose packs all wait for their features is still of the plan: the header lists it, `--brief` opens it, and to detail it is the
next step when nothing before it is left to build."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow  # noqa: E402

CHECKLIST = "| Id | Feature | Depende de | Estado | Prova |\n|---|---|---|---|---|\n"


class ToDetailTest(unittest.TestCase):
    setUp, tearDown = test_flow.FlowTest.setUp, test_flow.FlowTest.tearDown
    run_flow = test_flow.FlowTest.run_flow

    def plan(self, second="", first=None, mode="manual", loose=False):
        """Second, one pack of the author's words; with `first`, a release before it with a feature in that state."""
        path = self.dir / ".claude" / "flow.json"
        path.write_text(json.dumps({**json.loads(path.read_text()), "mode": mode, "ship": "direct"}))
        rows = [("First", "P1", "F1")] * bool(first) + [("Second", "P2", second)]
        items = ["F1"] * bool(first) + [second] * bool(second) + ["F9"] * loose
        (self.dir / "docs" / "ROADMAP.md").write_text(
            "| Release | Packs | What |\n|---|---|---|\n" + "".join(f"| {r} | {k} | the story of the client |\n" for r, k, _ in rows)
            + "\n| Id | Pack | Features | Release |\n|---|---|---|---|\n" + "".join(f"| {k} | Export {k} | {f} | {r} |\n" for r, k, f in rows)
            + "\n| Id | Item | Release |\n|---|---|---|\n" + "".join(f"| {i} | the words of {i} | |\n" for i in items))
        (self.dir / "docs" / "CHECKLIST.md").write_text(CHECKLIST + (f"| F1 | one | | {first} | |\n" if first else ""))

    def test_with_a_feature_the_release_is_shown(self):  # the control
        self.plan("F2")
        self.assertIn("🚀 **Second** · 0/1 feitas", self.run_flow())
        self.assertIn("P2", self.run_flow("--brief", "Second"))

    def test_the_header_and_the_brief_show_the_release_to_detail(self):
        self.plan()
        self.assertIn("🚀 **Second** · 📝 a detalhar", self.run_flow())
        self.assertEqual(self.run_flow("--brief", "second").count("Export P2"), 1)
        self.assertIn("| P2 | | Export P2 | 📝 a detalhar | |", self.run_flow("--brief", "P2"))

    def test_the_next_step_is_to_detail_it_and_never_an_empty_plan(self):
        for loose in (False, True):
            self.plan(loose=loose)
            self.assertIn("👉 `/roadmap unfold Second` · o pack P2 ainda não tem features", self.run_flow("--next"))
            self.assertIn("👉 `/roadmap unfold P2`", self.run_flow("--pack"), "the table says the same")
            self.plan(mode="auto", loose=loose)
            step = json.loads(self.run_flow("--auto"))
            self.assertEqual((step["run"], step["stop"]), (None, True))
            self.assertIn("o pack P2 de Second ainda não tem features", step["why"])

    def test_what_a_release_before_it_lacks_comes_first(self):
        for state, run in (("todo", "/feature [F1] --dont-ask --release"), ("doing", "/feature [F1] --dont-ask --release"), ("dev", None)):
            with self.subTest(state):
                self.plan(first=state, mode="auto")
                step = json.loads(self.run_flow("--auto"))
                self.assertEqual(step["run"], run)
                self.assertEqual(step["kind"], "build" if run else "test")
                self.plan(first=state)
                self.assertNotIn("unfold", self.run_flow("--next"))

    def test_a_correction_asked_in_no_release_is_still_built_by_its_id(self):
        self.plan(mode="auto", loose=True)
        self.run_flow("--notes", "0.2.0", "--fates", "entrou=1", "--kinds", "correção=1", "--round", "F9")
        self.assertEqual(json.loads(self.run_flow("--auto"))["ids"], ["F9"])


if __name__ == "__main__":
    unittest.main()
