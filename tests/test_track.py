"""F105 and F106: the track, the order the author left, and the pointer of the release on it."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "flow" / "scripts" / "flow.py"


class TrackTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        (self.dir / ".claude").mkdir()
        (self.dir / "docs").mkdir()
        (self.dir / "version.txt").write_text("0.1.0\n")
        self.config()
        self.plan("F3", "F2, F1, F3, F4, F5")

    def config(self, mode="manual", **more):
        (self.dir / ".claude" / "flow.json").write_text(json.dumps(
            {"title": "Test", "ids": "FT", "version": "version.txt", "hand_proof": ["T1"], "ship": "direct", "mode": mode,
             "branches": {"integration": "dev", "stable": "main", "feature": "feature/"}, **more}))

    def plan(self, pointer, track, states=(), deps=(), n=5, releases=""):
        states, deps = dict(states), dict(deps)
        ids = [f"F{i}" for i in range(1, n + 1)]
        table = f"## Trilha\n\n| Ponteiro | Trilha |\n|---|---|\n| {pointer} | {track} |\n\n" if track is not None else ""
        (self.dir / "docs" / "ROADMAP.md").write_text(
            f"# Roadmap\n\n| Release | Packs | O que o autor vê |\n|---|---|---|\n{releases}\n{table}"
            f"| Id | Pack | Features | Release |\n|---|---|---|---|\n| P1 | One | {', '.join(ids)} | |\n\n"
            "| Id | Item | Release |\n|---|---|---|\n| T1 | the hand test | |\n"
            + "".join(f"| {i} | item {i} | {'0.0.9' if states.get(i) == 'done' else ''} |\n" for i in ids), encoding="utf-8")
        (self.dir / "docs" / "CHECKLIST.md").write_text(
            "| Id | Feature | Depende de | Estado | Prova |\n|---|---|---|---|---|\n| T1 | the hand test | | todo | |\n"
            + "".join(f"| {i} | item {i} | {deps.get(i, '')} | {states.get(i, 'todo')} | |\n" for i in ids), encoding="utf-8")

    def flow(self, *args, ok=True):
        out = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.dir, capture_output=True, encoding="utf-8")
        self.assertEqual(out.returncode == 0, ok, out.stdout + out.stderr)
        return out.stdout if ok else out.stderr

    def leap(self, *args):
        return json.loads(self.flow("--leap", *args, "--json"))

    # ------------------------------------------------ F105, the track

    def test_the_track_is_read_in_the_order_the_author_left_it(self):
        self.assertEqual(json.loads(self.flow("--json"))["track"], {"pointer": "F3", "ids": ["F2", "F1", "F3", "F4", "F5"]})
        self.assertEqual(self.leap()["stretch"], ["F2", "F1", "F3"])
        self.assertIn("◆ **F3** · faltam 3 até ele", self.flow())

    def test_what_is_in_dev_or_done_leaves_the_stretch_by_itself(self):
        self.plan("F3", "F2, F1, F3, F4, F5", {"F2": "done", "F1": "dev"})
        self.assertEqual(self.leap()["stretch"], ["F3"])
        self.assertIn("◆ **F3** · falta 1 até ele", self.flow())

    def test_what_a_feature_depends_on_comes_before_it(self):
        self.plan("F1", "F2, F1, F3, F4, F5", deps={"F1": "F5, R2", "F5": "F4"})
        self.assertEqual(self.leap()["stretch"], ["F2", "F4", "F5", "F1"])

    def test_a_dependency_in_a_circle_does_not_hang(self):
        self.plan("F1", "F1, F2, F3, F4, F5", deps={"F1": "F2", "F2": "F1"})
        self.assertEqual(self.leap()["stretch"], ["F2", "F1"])

    def test_what_is_wrong_in_the_track_is_warned_about(self):
        self.plan("F9", "F1, F2, F1, F77", {"F6": "dev"}, n=6)
        out = self.flow()
        self.assertIn("repetida na trilha: F1", out)
        self.assertIn("na trilha, sem item no Backlog: F77", out)
        self.assertIn("o ponteiro F9 não está na trilha", out)
        self.assertIn("fora da trilha: F3, F4, F5", out)

    def test_since_says_what_changed_place(self):
        self.flow("--save", str(self.dir / "s.json"))
        self.plan("F1", "F2, F4, F1, F3, F5")
        out = self.flow("--since", str(self.dir / "s.json"))
        self.assertIn("mudaram de lugar na trilha: F4\n", out)
        self.assertIn("o ponteiro andou: F3→F1", out)

    def test_a_plan_with_no_track_answers_as_before(self):
        self.plan("", None)
        self.assertNotIn("track", json.loads(self.flow("--json")))
        self.assertNotIn("◆", self.flow())
        self.assertNotIn("trilha", self.flow())
        self.assertIn("nenhuma trilha", self.flow("--leap"))

    def test_with_no_integration_branch_the_pointer_stands_until_the_release_closes(self):
        self.config(branches={"stable": "main"})
        self.plan("F3", "F1, F2, F3, F4, F5")
        checklist = self.dir / "docs" / "CHECKLIST.md"
        checklist.write_text(checklist.read_text(encoding="utf-8").replace("| F3 | item F3 |  | todo |", "| F3 | item F3 |  | done |"),
                             encoding="utf-8")
        self.assertEqual(self.leap()["stretch"], ["F1", "F2"])

    def test_after_the_pointer_too_a_feature_comes_after_what_it_depends_on_and_the_hand_test_is_no_work(self):
        self.plan("F1", "F1, F2, F4, T1, F5, F3", deps={"F4": "F5"})
        out = self.flow("--leap")
        self.assertLess(out.index("| F5 |"), out.index("| F4 |"))
        self.assertNotIn("| T1 |", out)

    def test_the_table_has_at_least_the_first_ten(self):
        self.plan("F1", ", ".join(f"F{i}" for i in range(1, 13)), n=12)
        out = self.flow("--leap")
        self.assertIn("| 10 | F10 |", out)
        self.assertIn("mais 2 depois", out)


if __name__ == "__main__":
    unittest.main()
