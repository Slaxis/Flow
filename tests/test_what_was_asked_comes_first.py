"""F257: the correction the last test asked for in the release under test is work underway, and comes before the remedy of the doctor."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow  # noqa: E402
import test_packs_of_the_release as packs_of  # noqa: E402

TODO, DOING, DEV = ("todo", ""), ("doing", ""), ("dev", "")
MODES = ("auto", "semi", "manual")
RELEASE = [("Barco", "P1, P2")]


class Asked(packs_of.Written):
    def plan(self, features, packs, mode, pointer=None, releases=RELEASE):
        """A project under test at 0.1.0 whose last release measured a cycle, so the doctor asks for a remedy."""
        self.write(features, packs, releases, mode)
        if pointer:
            to, ids = pointer
            self.road.write_text(self.road.read_text(encoding="utf-8") + f"\n## Trilha\n\n| Ponteiro | Trilha |\n|---|---|\n| {to} | {ids} |\n",
                                 encoding="utf-8")
        self.version("0.1.0")
        self.ledger = self.dir / ".claude/flow-ledger.jsonl"
        self.ledger.write_text(json.dumps({"kind": "canon", "release": "Casco", "version": "0.1.0",
                                           "summary": {**test_flow.FlowTest.CLEAN, "module_cycles": 3, "modules_in_cycles": 6}}) + "\n", encoding="utf-8")

    def version(self, v):
        (self.dir / "VERSION").write_text(v + "\n", encoding="utf-8")

    def built(self, *ids, version):
        """A batch in dev: the version moves, and the ledger keeps its line."""
        for i in ids:
            self.set_state(i, "dev")
        self.version(version)
        with self.ledger.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"kind": "feature", "version": version, "ids": list(ids)}) + "\n")

    def notes(self, n, *named, version="0.1.0"):
        self.flow("--notes", version, "--fates", f"entrou={n}", "--kinds", f"correção={n}", *(["--round", ",".join(named)] if named else []))

    def asked(self):
        """What the next step builds: the ids it names, or `remedy`. The line of `--next` and, out of `manual`, the step say the same."""
        line, step = self.flow("--next"), json.loads(self.flow("--auto"))
        run = step["run"] or step.get("then") or ""
        said = "remedy" if "/flow doctor" in run or step["kind"] == "remedy" else ", ".join(step["ids"] or [])
        self.assertEqual("doctor" in line, said == "remedy", line)
        if said != "remedy" and not step.get("then"):  # in `semi` the line is of the yes the plan waits for
            self.assertIn(said, line)
        return said


class AskedFirst(Asked):
    def test_the_correction_comes_before_the_remedy_in_every_mode(self):
        cases = {"with no pointer": ([("P1", "Casco", "F1, F2", "Barco"), ("P2", "Vela", "F3", "Barco")], None),
                 "at the pointer": ([("P1", "Casco", "F1, F2", "Barco"), ("P2", "Vela", "F3", "")], ("F1", "F2, F1, F3"))}
        for mode in MODES:
            for name, (packs, pointer) in cases.items():
                for state in (TODO, DOING):
                    for named in ((), ("F2",)):
                        with self.subTest(mode=mode, where=name, state=state[0], named=named):
                            self.plan({"F1": DEV, "F2": state, "F3": TODO}, packs, mode, pointer)
                            self.notes(1, *named)
                            self.assertEqual(self.asked(), "F2")

    def test_the_remedy_comes_right_after_it(self):
        for mode in MODES:
            with self.subTest(mode):
                self.plan({"F1": DEV, "F2": TODO, "F3": TODO}, [("P1", "Casco", "F1, F2", "Barco"), ("P2", "Vela", "F3", "Barco")], mode)
                self.notes(1)
                self.assertEqual(self.asked(), "F2")
                self.built("F2", version="0.1.1")
                self.assertEqual(self.asked(), "remedy", "F3 is new, and waits for the doctor")

    def test_a_second_correction_waits_for_no_remedy_after_the_version_moved(self):
        for mode in MODES:
            for named in ((), ("F2", "F4")):
                with self.subTest(mode=mode, named=named):
                    self.plan({"F1": DEV, "F2": TODO, "F3": TODO, "F4": TODO},
                              [("P1", "Casco", "F1, F2, F4", "Barco"), ("P2", "Vela", "F3", "Barco")], mode)
                    self.notes(2, *named)
                    self.built("F2", version="0.1.1")
                    self.assertEqual(self.asked(), "F4")
                    self.built("F4", version="0.1.2")
                    self.assertEqual(self.asked(), "remedy")

    def test_what_is_new_still_waits_for_the_doctor(self):
        packs = [("P1", "Casco", "F1", "Barco"), ("P2", "Vela", "F2, F3", "Barco")]
        for mode in MODES:
            with self.subTest(mode, why="a test that asked for nothing"):
                self.plan({"F1": DEV, "F2": TODO, "F3": TODO}, packs, mode)
                self.flow("--notes", "0.1.0", "--fates", "aprovou=1")
                self.assertEqual(self.asked(), "remedy")
            with self.subTest(mode, why="a correction left for another release"):
                self.plan({"F1": DEV, "F2": TODO, "F3": TODO, "F4": TODO}, [*packs, ("P3", "Depois", "F4", "")], mode)
                self.notes(1, "F4")
                self.assertEqual(self.asked(), "remedy")
            with self.subTest(mode, why="a correction named beside what is new in the same pack and stretch"):
                for pointer in (None, ("F3", "F1, F2, F3")):
                    self.plan({"F1": DEV, "F2": TODO, "F3": TODO}, packs, mode, pointer)
                    self.notes(1, "F3")
                    self.assertEqual(self.asked(), "F3", "only it, and F2 waits")

    def test_what_it_needs_comes_with_it(self):
        self.plan({"F1": DEV, "F2": TODO, "F3": ("todo", "F2")}, [("P1", "Casco", "F1, F2, F3", "Barco")], "auto", releases=[("Barco", "P1")])
        self.notes(1, "F3")
        self.assertEqual(self.asked(), "F2, F3")

    def test_the_table_marks_the_same_line(self):
        packs = [("P1", "Mastro", "F3", "Barco"), ("P2", "Casco", "F1, F2", "Barco")]
        for mode in MODES:
            with self.subTest(mode):
                self.plan({"F1": DEV, "F2": TODO, "F3": TODO}, packs, mode)
                self.assertIn("/pack P1", self.flow("--pack"))
                self.notes(1)
                self.assertEqual(self.asked(), "F2")
                self.assertIn("/pack P2", self.flow("--pack"))

    def test_only_an_approval_or_the_build_ends_the_round(self):
        for mode in MODES:
            for named in ((), ("F2",)):
                for fates, kinds in (("answered=1", ""), ("entrou=1", "expansão=1")):
                    with self.subTest(mode=mode, named=named, fates=fates):
                        self.plan({"F1": DEV, "F2": TODO, "F3": TODO}, [("P1", "Casco", "F1, F2", "Barco"), ("P2", "Vela", "F3", "Barco")], mode)
                        self.notes(1, *named)
                        self.flow("--notes", "0.1.0", "--fates", fates, "--kinds", kinds)
                        self.assertEqual(self.asked(), "F2")
                        self.flow("--notes", "0.1.0", "--fates", "aprovou=1")
                        self.assertEqual(self.asked(), "remedy")

    def test_corrections_with_no_name_are_the_last_items_open_at_the_test(self):
        """Another feature built does not pay for one, each test adds its own, and the letter of an id says nothing."""
        one = [("P1", "Casco", "F1, {}", "Barco"), ("P2", "Vela", "F3", "Barco")]
        for new in (("F9", "F2"), ("F10", "F10a")):
            with self.subTest(new):
                self.plan({"F1": DEV, "F3": TODO, "F5": TODO, **{i: TODO for i in new}},
                          [(k, n, f.format(", ".join(("F5", *new))), r) for k, n, f, r in one], "auto")
                self.notes(1)
                self.assertEqual(self.asked(), new[1])
                self.built("F5", version="0.1.1")
                self.assertEqual(self.asked(), new[1], "F5 was another thing")
                self.notes(1, version="0.1.1")
                self.assertEqual(self.asked(), ", ".join(new), "one of each test")
                self.built(*new, version="0.1.2")
                self.assertEqual(self.asked(), "remedy")

    def test_with_a_request_waiting_only_what_is_underway_goes_before_it(self):
        """A game of the workspace asked for something, and nobody adopted it: what is new beside the correction waits for the answer."""
        cases = {"the correction": (TODO, False), "the correction, on the track": (TODO, True),
                 "what was started, on the track": (DOING, True)}
        for name, (state, track) in cases.items():
            with self.subTest(name):
                self.plan({"F1": DEV, "F2": TODO, "F3": state}, [("P1", "Casco", "F1, F2, F3", "Barco")], "auto", ("F3", "F1, F2, F3") if track else None,
                          [("Barco", "P1")])
                self.ledger.unlink()  # the doctor has nothing to say
                (self.dir / ".claude/flow-workspace.json").write_text(json.dumps({"title": "W", "projects": {"lib": ".", "game": "game"}}), encoding="utf-8")
                for folder in (".claude", "docs"):
                    (self.dir / "game" / folder).mkdir(parents=True, exist_ok=True)
                (self.dir / "game/.claude/flow.json").write_text(json.dumps({"title": "G", "ids": "F", "language": "pt"}), encoding="utf-8")
                (self.dir / "game/docs/ROADMAP.md").write_text("| Id | Para | Pedido | Espera por ele | Estado |\n|---|---|---|---|---|\n"
                                                               "| R1 | lib | um som | F9 | open |\n", encoding="utf-8")
                if state == TODO:
                    self.assertIn("/roadmap", json.loads(self.flow("--auto"))["run"], "all is new")
                    self.notes(1, "F3")
                self.assertEqual(json.loads(self.flow("--auto"))["ids"], ["F3"])

    def test_an_item_of_a_release_nobody_began_is_not_of_the_round(self):
        self.plan({"F1": DEV, "F2": TODO, "F3": TODO}, [("P1", "Casco", "F1, F2", "Barco"), ("P2", "Vela", "F3", "Canoa")], "auto",
                  releases=[("Barco", "P1"), ("Canoa", "P2")])
        self.notes(1, "F3")
        self.assertEqual(self.asked(), "remedy")

    def test_a_correction_that_left_the_plan_is_said(self):
        packs = [("P1", "Casco", "F1, F2, F3", "Barco")]
        self.plan({"F1": DEV, "F2": TODO, "F3": TODO}, packs, "auto")
        self.notes(1, "F3")
        self.assertNotIn("pedido no último teste", self.flow())
        kept = self.ledger.read_text(encoding="utf-8")
        self.plan({"F1": DEV, "F2": TODO}, [("P1", "Casco", "F1, F2", "Barco")], "auto")
        self.ledger.write_text(kept, encoding="utf-8")
        self.assertRegex(self.flow(), "🔴 pedido no último teste e fora do plano: .*: F3")

    def test_an_id_the_plan_does_not_have_is_refused(self):
        self.plan({"F1": DEV, "F2": TODO}, [("P1", "Casco", "F1, F2", "Barco")], "auto")
        before = self.ledger.read_text(encoding="utf-8")
        said = self.flow("--notes", "0.1.0", "--fates", "entrou=1", "--kinds", "correção=1", "--round", "F2,F9", ok=False)
        self.assertIn("F9", said)
        self.assertEqual(self.ledger.read_text(encoding="utf-8"), before)


if __name__ == "__main__":
    unittest.main()
