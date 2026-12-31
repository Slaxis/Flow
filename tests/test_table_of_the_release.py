"""F232: the table of a release. Its packs are the lines, drawn by the script, and it comes back each time one is built."""
import json
import random
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow  # noqa: E402
from test_packs_of_the_release import TODO, Written  # noqa: E402

SKILLS = test_flow.SCRIPT.parents[2]


class TableTest(Written):
    def table(self, *args):
        """The rows of the table by the id of the pack, and the last line of the screen."""
        out = self.flow("--pack", *args).rstrip()
        rows = {re.search(r"\((P\d+)\) \|", line)[1]: [c.strip() for c in re.split(r"(?<!\\)\|", line)[1:-1]]
                for line in out.splitlines() if line.startswith("| ") and re.search(r"\(P\d+\) \|", line)}
        return rows, out.splitlines()[-1], out

    def states(self, *args):
        return {k: row[0].split(" ", 1)[1] for k, row in self.table(*args)[0].items()}

    BOAT = [("P2", 'Casco ([D] "forte")', "F1, F2", "Barco"), ("P5", "Vela", "F3", "Barco"), ("P3", "Leme", "F4", "Barco")]

    def boat(self, **features):
        self.write({"F1": TODO, "F2": TODO, "F3": ("todo", "F2"), "F4": TODO, **features}, self.BOAT, [("Barco", "P2, P5, P3")])

    def test_a_line_for_each_pack_with_its_state_what_the_author_gets_what_is_built_and_what_it_waits_for(self):
        self.boat(F1=("dev", ""))
        rows, last, out = self.table()
        self.assertEqual(rows, {"P2": ["▶️ próximo", "**Casco** (P2)", "nome F1; nome F2", "1/2", ""],
                                "P5": ["⏳ esperando", "Vela (P5)", "nome F3", "0/1", "Casco (P2)"],
                                "P3": ["⏳ esperando", "Leme (P3)", "nome F4", "0/1", "a vez dele"]})
        self.assertEqual(last, "👉 `/pack P2`")
        self.assertIn("### 📋 Barco · 0 de 3 packs prontos · 1 de 4 features", out)

    def test_after_a_line_is_built_the_same_table_comes_back_with_it_done_and_the_next_one_marked(self):
        self.boat()
        self.assertEqual(json.loads(self.flow("--pack", "P2"))["run"], "/feature [F1, F2] --delegate")
        before = self.table()[0]
        for i in ("F1", "F2"):
            self.set_state(i, "dev")
        rows, last, _ = self.table()
        self.assertEqual(list(rows), list(before), "the same lines, in the same order")
        self.assertEqual((self.states(), last), ({"P2": "pronto", "P5": "próximo", "P3": "esperando"}, "👉 `/pack P5`"))

    def test_the_story_says_what_the_author_gets(self):
        self.write({"F1": TODO, "F2": TODO})
        out = self.accept({"F1": ["a"], "F2": ["b"]})
        self.assertIn("| ▶️ próximo | **🎵 Pack de F1** (P1) | o fim de F1 | 0/1 |  |", out)
        self.assertEqual(out.rstrip().splitlines()[-1], "👉 `/pack [P1, P2]`", "the step of the pipeline: two lines at once")
        self.assertEqual(self.states(), {"P1": "próximo", "P2": "próximo"})

    def test_a_table_asked_by_the_name_of_the_release_is_the_same_with_no_suggestion(self):
        self.boat()
        bare = self.table()[2]
        for name in ("Barco", "barco", "BÁRCO"):
            self.assertEqual(self.table(name)[2], bare.rsplit("\n\n", 1)[0])
        self.assertNotIn("👉", self.table("Barco")[2])
        self.write({"F1": TODO}, [("P1", "Um", "F1", "Pão")], [("Pão", "P1")])
        self.assertIn("Pão", self.flow("--brief", "Pa\u0303o"), "the plan of a release too, however the accent is typed (F221)")

    def test_a_release_of_one_pack_and_one_with_every_pack_done(self):
        self.write({"F1": TODO}, [("P1", "Casco", "F1", "Barco")], [("Barco", "P1")])
        self.assertIn("0 de 1 pack pronto", self.table()[2])
        self.set_state("F1", "dev")
        rows, last, out = self.table()
        self.assertEqual((rows["P1"][0], out.count("👉")), ("✅ pronto", 1))
        self.assertIn("1 de 1 pack pronto · 1 de 1 features", out)
        self.assertIn("/test-notes", last, "nothing to build: the plan says what comes")

    def test_with_no_release_or_one_with_no_pack_the_next_features_come_to_be_cut(self):
        self.write({"F1": TODO})
        self.assertEqual([c["id"] for c in json.loads(self.flow("--pack"))["candidates"]], ["F1"])
        self.write({"F1": TODO}, releases=[("Barco", "—")])
        self.assertEqual([c["id"] for c in json.loads(self.flow("--pack"))["candidates"]], ["F1"])
        self.assertIn("Ainda sem packs: `/pack new`", self.flow("--pack", "Barco"))
        self.assertIn("nenhum pack aberto", self.flow("--pack", "Canoa", ok=False))

    def test_the_release_shown_is_the_first_open_one_with_something_left_and_the_others_are_named(self):
        self.write({"F1": ("dev", ""), "F2": TODO, "F3": TODO}, [("P1", "Um", "F1", "Barco"), ("P2", "Dois", "F2", "Canoa"), ("P3", "Velho", "F3", "")],
                   [("Barco", "P1"), ("Canoa", "P2"), ("0.1.0 Bote", "P3")])
        rows, _, out = self.table()
        self.assertEqual(list(rows), ["P2"])
        self.assertIn("Também aberto: Barco.", out)
        many = [(f"Barco {c}", f"P{n}") for n, c in enumerate("abcdef", 1)]
        self.write({"F1": TODO}, [(k, k, "F1" if k == "P1" else "", name) for name, k in many], many)
        self.assertIn("Também aberto: Barco b, Barco c, Barco d +2.", self.table()[2], "a plan with twenty of them does not fill the screen")

    def test_a_pack_underway_is_finished_before_a_next_one_is_marked(self):
        self.boat(F1=("doing", ""))
        rows, last, _ = self.table()
        self.assertEqual(self.states(), {"P2": "em obra", "P5": "esperando", "P3": "esperando"})
        self.assertNotIn("`/pack", last)

    def test_a_pack_with_no_feature_says_so_and_alone_it_is_what_comes(self):
        self.write({"F1": TODO}, [("P1", "Casco", "F1", "Barco"), ("P2", "Vela", "", "Barco")], [("Barco", "P1, P2")])
        rows, last, _ = self.table()
        self.assertEqual((rows["P2"][0], rows["P2"][4], last), ("📝 a detalhar", "as features dele", "👉 `/pack P1`"))
        self.set_state("F1", "dev")
        self.assertEqual(self.table()[1], "👉 `/roadmap unfold P2`")

    def test_what_is_out_of_the_release_is_waited_for_by_its_name_and_a_pack_the_plan_lacks_is_said(self):
        self.write({"F1": ("todo", "F2"), "F2": TODO}, [("P1", "Casco", "F1", "Barco")], [("Barco", "P1, P9")])
        rows, _, out = self.table()
        self.assertEqual(rows["P1"][4], "nome F2 (F2)")
        self.assertIn("O release cita packs que o plano não tem: P9.", out)

    def test_a_pack_with_two_rows_says_so_and_is_never_the_next(self):
        self.write({"F1": ("dev", ""), "F2": TODO, "F3": TODO}, [("P1", "Casco", "F2", "Barco"), ("P1", "Vela", "F1", "Barco"), ("P3", "Leme", "F3", "Barco")], [("Barco", "P1, P3")])
        rows, last, _ = self.table()
        self.assertEqual((rows["P1"][0], rows["P1"][4]), ("⏳ esperando", "duas linhas do roadmap têm este id: deixe uma"))
        self.assertEqual(last, "👉 `/pack P3`")
        self.assertTrue(json.loads(self.flow("--pack", "P3"))["run"])

    def test_a_feature_the_backlog_does_not_have_is_what_the_pack_waits_for(self):
        self.write({"F1": TODO}, [("P1", "Casco", "F1, F9", "Barco")], [("Barco", "P1")])
        self.assertIn("F9", self.flow("--pack", "P1", ok=False))
        self.assertEqual(self.table()[0]["P1"][4], "F9, que o backlog não tem")

    def test_two_open_releases_of_one_name_are_two(self):
        """The one typed as it is written wins; the other is named; a pack opens and builds from the table it is in."""
        for first, second in (("Avó", "Avô"), ("Barco", "Barco")):
            with self.subTest(second):
                self.write({"F1": TODO, "F2": TODO}, [("P1", "Casco", "F1", first), ("P2", "Vela", "F2", second)], [(first, "P1"), (second, "P2")], "auto")
                self.assertIn(f"Também aberto: {second}.", self.table()[2])
                self.assertIn(f"Vela (P2) · {second}", self.flow("--pack", "P2", "--show"))
                self.assertEqual(json.loads(self.flow("--auto"))["ids"], ["F1"])
                if first != second:
                    self.assertEqual((list(self.table("Avô")[0]), list(self.table("avó")[0]), list(self.table("AVO")[0])), (["P2"], ["P1"], ["P1"]))
                    self.assertIn("| P2 |", self.flow("--brief", "Avô"))

    def test_what_runs_is_the_line_marked_in_the_table_of_its_own_release(self):
        self.write({"F1": ("done", ""), "F2": ("todo", "F3"), "F3": TODO}, [("P1", "Casco", "F1", "Barco"), ("P2", "Vela", "F2", "Barco"), ("P3", "Leme", "F3", "Barco")],
                   [("Barco", "P1"), ("Barco", "P2, P3")], "auto")
        self.assertEqual((self.table()[1], json.loads(self.flow("--auto"))["ids"]), ("👉 `/pack P3`", ["F3"]))

    def test_an_id_in_lower_case_in_the_row_of_the_release_is_the_pack(self):
        self.write({"F1": ("dev", ""), "F2": TODO}, [("P1", "Casco", "F1", "Barco"), ("P2", "Vela", "F2", "Barco")], [("Barco", "P1, p2")])
        rows, last, _ = self.table()
        self.assertEqual((list(rows), last), (["P1", "P2"], "👉 `/pack P2`"))

    def test_two_packs_that_wait_for_each_other_have_no_next_line_and_run_together(self):
        self.write({"F1": ("todo", "F3"), "F2": TODO, "F3": ("todo", "F2")}, [("P1", "Um", "F1, F2", "Barco"), ("P2", "Dois", "F3", "Barco")], [("Barco", "P1, P2")])
        self.assertEqual(self.states(), {"P1": "esperando", "P2": "esperando"})
        self.assertEqual(json.loads(self.flow("--pack", "P1,P2"))["run"], "/feature [F2, F3, F1] --delegate")

    def test_the_table_with_the_ids_beside_the_names_ends_what_an_old_proposal_showed(self):
        self.boat()
        (self.dir / ".claude/flow-packs").mkdir()
        old = self.dir / ".claude/flow-packs/last.json"
        old.write_text(json.dumps({"packs": [{"n": 2, "name": "Som novo", "ids": ["F4"]}]}), encoding="utf-8")
        self.assertIn('P2 era "Som novo"', self.flow("--pack", "P2", ok=False))
        self.flow("--pack", "Barco")
        self.assertTrue(old.is_file(), "a table read by /checklist or by the loop is not the author's look at /pack")
        self.table()
        self.assertEqual(json.loads(self.flow("--pack", "P2"))["packs"], ["P2 Casco"])

    def test_the_line_marked_always_runs_and_the_screen_has_one_suggestion(self):
        rnd = random.Random(232)
        for round_ in range(25):
            ids = [f"F{n}" for n in range(1, rnd.randint(3, 9))]
            state = {i: (rnd.choice(("todo", "todo", "todo", "dev")), ", ".join(rnd.sample(ids[:n], min(n, rnd.choice((0, 0, 1)))))) for n, i in enumerate(ids)}
            left, packs = ids[:], []
            rnd.shuffle(left)
            while left:
                packs.append((f"P{len(packs) + 1}", f"pack {len(packs)}", ", ".join(left.pop(0) for _ in range(min(len(left), rnd.randint(1, 3)))), "Barco"))
            self.write(state, packs, [("Barco", ", ".join(k for k, *_ in packs))])
            before = self.road.read_bytes(), self.check.read_bytes()
            rows, last, out = self.table()
            with self.subTest(round_, out=out):
                self.assertEqual((len(rows), out.count("👉")), (len(packs), 1))
                coming = [k for k, r in rows.items() if "próximo" in r[0]]
                self.assertEqual(last == f"👉 `/pack {coming[0]}`" if coming else "`/pack" not in last, True)
                for k, row in rows.items():
                    if "próximo" in row[0]:
                        self.assertTrue(json.loads(self.flow("--pack", k))["run"])
                    elif "pronto" in row[0]:
                        self.assertEqual(*row[3].split("/"))
                self.assertEqual((self.road.read_bytes(), self.check.read_bytes()), before, "a read writes nothing")


class SkillsTest(unittest.TestCase):
    def test_the_skills_paste_the_table_and_none_draws_it(self):
        read = lambda name: " ".join((SKILLS / name / "SKILL.md").read_text(encoding="utf-8").split())
        self.assertIn("**`FLOW --pack`** prints the table of the open release", read("pack"))
        self.assertIn("never drawn by hand", read("pack"))
        self.assertIn('`FLOW --pack "<release>"`', read("checklist"))
        self.assertIn("the table of the release, as `FLOW --pack` printed it, and no next command", read("feature"))


if __name__ == "__main__":
    unittest.main()
