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

    # ------------------------------------------------ F106, the leap

    def roadmap(self):
        return (self.dir / "docs" / "ROADMAP.md").read_bytes()

    def test_leap_moves_the_pointer_and_only_that_line_changes(self):
        path = self.dir / "docs" / "ROADMAP.md"
        path.write_bytes(self.roadmap().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
        before = self.roadmap()
        self.assertEqual(self.leap("f4")["stretch"], ["F2", "F1", "F3", "F4"])
        self.assertEqual(self.roadmap(), before.replace(b"| F3 | F2, F1", b"| F4 | F2, F1"))

    def test_leap_in_manual_goes_one_by_one_and_dont_ask_takes_them_all(self):
        self.assertEqual(self.leap("F1")["step"]["run"], "/feature F2")
        self.assertTrue(self.flow("--next").startswith("👉 `/feature F2` · a próxima da trilha; faltam 2 até o ponteiro F1"))
        self.assertEqual(self.leap("F1", "--flags", "dont-ask")["step"]["run"], "/feature [F2, F1] --dont-ask --release")
        self.config(flags={"dont-ask": True})
        self.assertIn("`/feature [F2, F1] --dont-ask --release`", self.flow("--next"))

    def test_leap_in_semi_and_auto_takes_the_whole_stretch_and_composes(self):
        run = "/feature [F2, F1, F3] --dont-ask --release"
        self.config("auto")
        self.assertEqual((self.leap()["step"]["run"], self.leap()["step"]["stop"]), (run, False))
        self.config("semi")
        st = self.leap()["step"]
        self.assertEqual((st["run"], st["then"], st["stop"], st["brief"]), (None, run, True, "trilha"))
        self.assertIn("| 1 | F2 |", self.flow("--brief", "trilha"))
        self.assertEqual(self.leap("F3", "--go")["step"]["run"], run)

    def test_the_flags_and_the_effort_go_on_to_the_build(self):
        run = self.leap("F1", "--flags", "verify", "--effort", "low")["step"]["run"]
        self.assertEqual(run, "/feature F2 --effort low --verify --no-hostile")

    def test_the_pointer_may_go_back_and_what_is_in_dev_stays(self):
        self.plan("F4", "F2, F1, F3, F4, F5", {"F2": "dev", "F3": "dev"})
        self.assertEqual(self.leap("F2")["stretch"], [])
        self.assertIn("`/feature --release`", self.flow("--next"))
        self.assertIn("alcançado", self.flow())
        self.assertIn("👉 `/feature --release` ·", self.flow("--leap"))

    def test_leap_to_an_id_closed_unknown_or_out_of_the_track_writes_nothing(self):
        self.plan("F3", "F2, F1, F3", {"F2": "done"})
        before = self.roadmap()
        for to, why in (("F2", "já está feita"), ("F99", "não está no Backlog"), ("F4", "não está na trilha")):
            self.assertIn(why, self.flow("--leap", to, ok=False))
        self.assertEqual(self.roadmap(), before)
        self.plan("", None)
        self.assertIn("nenhuma trilha", self.flow("--leap", "F1", ok=False))

    def test_a_correction_before_the_pointer_is_the_next_step_after_the_test(self):
        release = "| Um | P1 | o primeiro |\n"
        dev = {f"F{i}": "dev" for i in range(1, 5)}
        self.plan("F3", "F2, F1, F3, F4", dev, n=4, releases=release)
        self.assertIn("/test-notes", self.flow("--next"), "reached and composed: the hand test")
        self.flow("--notes", "0.1.0", "--fates", "entrou=1", "--kinds", "correção=1")
        self.plan("F3", "F2, F1, F5, F3, F4", dev, n=5, releases=release)
        self.assertIn("`/feature F5`", self.flow("--next"))

    def test_the_pointer_beats_a_planned_release(self):
        self.plan("F1", "F1, F2, F3, F4", {"F2": "dev", "F3": "dev", "F4": "dev"}, n=4,
                  releases="| Um | P1 | o primeiro |\n")
        self.assertIn("`/feature F1`", self.flow("--next"))

    def test_the_estimate_comes_from_what_was_measured_in_this_mode_and_effort(self):
        self.assertIsNone(self.leap()["estimate"])
        line = lambda mode, energy: json.dumps({"kind": "feature", "mode": mode, "effort": "medium", "ids": ["F9"],
                                                "cost": {"energy": energy, "talk": 0}})
        path = self.dir / ".claude" / "flow-ledger.jsonl"
        path.write_text(line("auto", 200000) + "\n")
        self.assertIn("**600k**", self.leap()["estimate"])
        self.assertIn("de todos os modos", self.leap()["estimate"])
        path.write_text(line("auto", 200000) + "\n" + line("manual", 500000) + "\n")
        self.assertIn("cerca de **1.5M** de energia: 500k por feature, a média de 1 em `manual` × medium", self.leap()["estimate"])

    def test_with_no_pointer_everything_answers_as_before(self):
        self.plan("", None)
        plain = self.flow("--next"), self.flow("--auto")
        self.plan("—", "F2, F1, F3, F4, F5")
        self.assertEqual((self.flow("--next"), self.flow("--auto")), plain)

    def test_leap_goes_to_an_id_with_a_letter_in_any_case(self):
        path = self.dir / "docs" / "ROADMAP.md"
        path.write_text(path.read_text(encoding="utf-8").replace("F4", "F4a"), encoding="utf-8")
        self.assertEqual(self.leap("f4A")["track"]["pointer"], "F4a")

    def test_a_request_of_another_project_comes_before_a_new_feature_of_the_track_and_after_one_underway(self):
        (self.dir / ".claude" / "flow-workspace.json").write_text(json.dumps(
            {"title": "W", "projects": {"lib": ".", "game": "game"}}))
        for d in (".claude", "docs"):
            (self.dir / "game" / d).mkdir(parents=True)
        (self.dir / "game" / ".claude" / "flow.json").write_text(json.dumps({"title": "Game", "ids": "FT"}))
        (self.dir / "game" / "docs" / "ROADMAP.md").write_text(
            "| Id | Para | Pedido | Espera | Estado |\n|---|---|---|---|---|\n| R1 | lib | a louder horn | | |\n", encoding="utf-8")
        self.assertIn("`/roadmap` · 1 pedido", self.flow("--next"))
        self.assertEqual(self.leap()["step"]["run"], "/feature F2", "the author asked for the leap now")
        self.config("auto")
        self.assertEqual(json.loads(self.flow("--auto"))["run"], "/roadmap --dont-ask")
        self.config()
        self.plan("F3", "F2, F1, F3, F4, F5", {"F2": "doing"})
        self.assertIn("`/feature F2`", self.flow("--next"))

    def test_what_is_underway_in_the_stretch_is_finished_first(self):
        self.plan("F3", "F2, F1, F3, F4, F5", {"F3": "doing"})
        self.assertIn("`/feature F3`", self.flow("--next"))

    def test_with_no_integration_branch_the_pointer_reached_composes_tests_and_closes(self):
        done = {"F1": "todo", "F2": "todo", "F3": "todo"}

        def at(releases):
            self.plan("F3", "F2, F1, F3, F4", done, n=4, releases=releases)
            path = self.dir / "docs" / "CHECKLIST.md"
            text = path.read_text(encoding="utf-8")
            for i in done:
                text = text.replace(f"| {i} | item {i} |  | todo |", f"| {i} | item {i} |  | done |")
            path.write_text(text, encoding="utf-8")
            road = self.dir / "docs" / "ROADMAP.md"
            road.write_text(road.read_text(encoding="utf-8").replace("| F1, F2, F3, F4 |", "| F1, F2, F3 |"), encoding="utf-8")
            return json.loads(self.flow("--auto"))

        self.config("auto", branches={"stable": "main"})
        self.assertEqual(at("")["run"], "/feature --release --dont-ask")
        st = at("| Um | P1 | o primeiro |\n")
        self.assertEqual((st["run"], st["stop"], st["kind"]), (None, True, "test"))
        self.flow("--notes", "0.1.0", "--fates", "aprovou=1")
        self.assertEqual(at("| Um | P1 | o primeiro |\n")["run"], "/release --close")

    def test_of_two_tracks_the_first_is_read_and_written(self):
        path = self.dir / "docs" / "ROADMAP.md"
        path.write_text(path.read_text(encoding="utf-8") + "\n| Ponteiro | Trilha |\n|---|---|\n| F5 | F5, F4 |\n", encoding="utf-8")
        self.assertEqual(self.leap("F1")["stretch"], ["F2", "F1"])
        self.assertIn("é o teste na mão", self.flow("--leap", "T1", ok=False))

    def test_what_was_built_up_to_the_pointer_enters_the_release_already_composed(self):
        one = "| Um | P1 | o primeiro |\n"
        dev = {f"F{i}": "dev" for i in range(1, 5)}
        self.plan("F4", "F2, F1, F3, F4", dev, n=4, releases=one)
        road = self.dir / "docs" / "ROADMAP.md"
        road.write_text(road.read_text(encoding="utf-8").replace("| F1, F2, F3, F4 |", "| F1, F2, F3 |"), encoding="utf-8")
        self.assertIn("`/feature --release`", self.flow("--next"), "F4 is in no release yet")
        self.flow("--notes", "0.1.0", "--fates", "aprovou=1")
        self.assertNotIn("/release --close", self.flow("--next"))

    # ------------------------------------------------ F167, the doctor before the new ones of the stretch

    def due(self):
        """One release measured with a remedy due, and the author said nothing yet."""
        (self.dir / ".claude" / "flow-ledger.jsonl").write_text(json.dumps(
            {"kind": "canon", "release": "R0", "version": "0.0.9", "summary": {
                "module_cycles": 0, "propagation_cost": 0.05, "complexity_excess_over_10": 250,
                "reached_by_tests_ratio": 0.9, "file_excess_over_4k_tokens": 0}}) + "\n", encoding="utf-8")
        self.assertIn("⚠️ hora do remédio · em alerta há 1 release: `/flow doctor`", self.flow())

    def test_a_stretch_with_one_underway_finishes_it_and_starts_nothing_new_before_the_doctor(self):
        """Found by the hostile review of F167 (promise): "before anything new starts the next step is `/flow doctor`".
        With a pointer, one feature underway and two new, the stretch was built in one go and the release composed,
        the question never asked."""
        for mode in ("auto", "semi"):
            self.config(mode)
            self.plan("F3", "F2, F1, F3, F4, F5", {"F2": "doing"})
            self.due()
            st = json.loads(self.flow("--auto"))
            self.assertEqual((st["run"], st["ids"], st["stop"]), ("/feature [F2] --dont-ask", ["F2"], False), mode)
            self.plan("F3", "F2, F1, F3, F4, F5", {"F2": "dev"})
            st = json.loads(self.flow("--auto"))
            self.assertEqual(st.get("then") or st["run"], "/flow doctor yes", f"{mode}: then the doctor, before the new ones")
            self.plan("F3", "F2, F1, F3, F4, F5", {"F2": "doing"})
            self.flow("--doctor", "no")
            st = json.loads(self.flow("--auto"))
            self.assertEqual(st.get("then") or st["run"], "/feature [F2, F1, F3] --dont-ask --release",
                             f"{mode}: answered, the stretch is built at once")
        self.config("manual", flags={"dont-ask": True})
        self.plan("F3", "F2, F1, F3, F4, F5", {"F2": "doing"})
        self.due()
        self.assertIn("👉 `/feature [F2] --dont-ask` · termina o que está em andamento", self.flow("--next"))


if __name__ == "__main__":
    unittest.main()
