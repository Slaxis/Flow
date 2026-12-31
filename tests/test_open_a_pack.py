"""F233: `/pack P1 --show` opens a line of the table and builds nothing; `semi` and `auto` go by the same table."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow  # noqa: E402
from test_packs_of_the_release import TODO, Written  # noqa: E402

SKILLS = test_flow.SCRIPT.parents[2]


class ShowTest(Written):
    def show(self, k, **more):
        return self.flow("--pack", k, "--show", **more)

    def files(self):
        return {f: f.read_bytes() for f in self.dir.rglob("*") if f.is_file()}

    def test_it_prints_the_graph_and_the_story_and_builds_nothing(self):
        self.write({"F1": TODO, "F2": ("todo", "F1"), "F3": TODO})
        self.accept({"F1": ["a"], "F2": ["a"], "F3": ["b"]})
        before = self.files()
        out = self.show("p1")
        self.assertEqual(self.files(), before)
        self.assertIn("### 🎵 Pack de F1 (P1) · Barco\n", out)
        self.assertIn("▶️ próximo · 0 de 2 features prontas\n", out)
        self.assertIn("```\n⬜ nome F1 (F1) ──► ⬜ nome F2 (F2)\n```", out)
        for line in ("**O que é:** o que é", "**Ordem:** a ordem", "**No fim:** o fim de F1", "Teste:** faça X / veja Y"):
            self.assertIn(line, out)
        self.assertEqual((out.count("👉"), out.rstrip().splitlines()[-1]), (1, "👉 `/pack P1` constrói"))
        self.assertNotIn("/feature", out)

    def test_a_pack_with_no_story_says_so_and_one_that_waits_sends_to_the_line_that_is_free(self):
        self.write({"F1": ("dev", ""), "F2": TODO, "F3": ("todo", "F2")}, [("P1", 'Casco ([D] "forte")', "F1, F2", "Barco"), ("P2", "Vela", "F3", "Barco")],
                   [("Barco", "P1, P2")])
        out = self.show("P2")
        self.assertIn("⏳ esperando · 0 de 1 feature pronta · espera Casco (P1)", out)
        self.assertIn("Ainda sem história escrita", out)
        self.assertEqual(out.rstrip().splitlines()[-1], "👉 `/pack P1`")
        self.assertIn("✅ nome F1 (F1)\n⬜ nome F2 (F2)", self.show("P1"))
        self.set_state("F2", "doing")
        self.assertIn("🔨 nome F2 (F2)", self.show("P1"))

    def test_a_pack_built_one_empty_and_one_of_no_release(self):
        self.write({"F1": ("dev", ""), "F2": TODO, "F9": TODO}, [("P1", "Um", "F1", "Barco"), ("P2", "Dois", "", "Barco"), ("P3", "Solto", "F2, F7", "")], [("Barco", "P1, P2")])
        self.assertIn("✅ pronto · 1 de 1 feature pronta", self.show("P1"))
        self.assertNotIn("`/pack P1`", self.show("P1"))
        self.assertEqual(self.show("P2").rstrip().splitlines()[-1], "👉 `/roadmap unfold P2`")
        self.assertIn("### Solto (P3)\n", self.show("P3"))

    def test_two_features_that_differ_only_in_the_brackets_are_told_apart(self):
        self.write({"F1": TODO, "F2": TODO}, [("P1", "Exportar", "F1, F2", "Barco")], [("Barco", "P1")])
        self.check.write_text(self.check.read_text(encoding="utf-8").replace("nome F1", "Exportar (PDF)").replace("nome F2", "Exportar (CSV)"), encoding="utf-8")
        self.assertIn("⬜ Exportar (PDF) (F1)\n⬜ Exportar (CSV) (F2)", self.show("P1"))

    def test_a_bar_in_a_name_comes_without_the_escape_of_its_table(self):
        self.write({"F1": TODO}, [("P1", "Casco", "F1", "Barco")], [("Barco", "P1")])
        self.check.write_text(self.check.read_text(encoding="utf-8").replace("nome F1", r"Modo claro\|escuro"), encoding="utf-8")
        self.assertIn("⬜ Modo claro|escuro (F1)", self.show("P1"))
        self.assertIn(r"Modo claro\|escuro", self.flow("--pack"), "in the table it stays")

    def test_a_circle_of_dependencies_opens(self):
        self.write({"F1": ("todo", "F2"), "F2": ("todo", "F1")}, [("P1", "Um", "F1, F2", "")])
        self.assertIn("⬜ nome F1 (F1) ──► ⬜ nome F2 (F2)", self.show("P1"))

    def test_what_is_not_one_pack_of_the_plan_is_refused_as_it_is_to_build(self):
        self.write({"F1": TODO, "F2": TODO}, [("P1", "Um", "F1", ""), ("P2", "Dois", "F2", "")])
        self.assertIn("um pack por vez", self.show("P1,P2", ok=False))
        self.assertIn("P8", self.show("P8", ok=False))
        self.propose({"F1": ["a"], "F2": ["a"]})
        self.assertIn("ainda não está no plano", self.show("P3", ok=False))


class ModesTest(Written):
    """The release order says P2 first, and P2 waits: every mode builds the line the table marks."""

    def boat(self, mode, **state):
        states = {"F1": TODO, "F2": ("todo", "F1"), "F3": TODO, **state}
        self.write(states, [("P2", "Vela", "F2", "Barco"), ("P1", "Casco", "F1, F3", "Barco")], [("Barco", "P2, P1")], mode)

    def step(self, *go):
        return json.loads(self.flow("--auto", *go))

    def test_auto_builds_the_line_marked_and_goes_on_to_the_hand_test(self):
        self.boat("auto")
        step = self.step()
        self.assertEqual((step["run"], step["stop"], step["release"], step["brief"]), ("/feature [F1, F3] --dont-ask", False, "Barco", "Barco"))
        self.assertIn("▶️ próximo | **Casco** (P1)", self.flow("--pack", step["release"]))
        self.set_state("F1", "dev"), self.set_state("F3", "dev")
        step = self.step()
        self.assertEqual((step["run"], step["stop"], step["brief"]), ("/feature [F2] --dont-ask --release", False, "P2"))
        self.set_state("F2", "dev")
        self.assertEqual((self.step()["kind"], self.step()["stop"]), ("test", True))

    def test_semi_stops_for_the_yes_on_each_line_and_not_on_one_already_started(self):
        self.boat("semi", F1=("dev", ""), F3=("dev", ""))
        step = self.step()
        self.assertEqual((step["run"], step["stop"], step["brief"], step["release"]), (None, True, "P2", "Barco"))
        self.assertIn("▶️ próximo | **Vela** (P2)", self.flow("--pack", step["release"]))
        self.assertEqual(self.step("--go", "plan")["run"], step["then"])
        self.boat("semi", F3=("dev", ""))
        self.assertEqual((self.step()["run"], self.step()["stop"]), ("/feature [F1] --dont-ask", False))

    def test_a_pack_resumed_ends_with_the_table_too(self):
        for mode in ("auto", "semi"):
            self.boat(mode, F1=("doing", ""), F3=("doing", ""))
            step = self.step()
            self.assertEqual((step["ids"], step["stop"], step["release"]), (["F1", "F3"], False, "Barco"))
        self.write({"F1": ("doing", "")}, [("P1", "Solto", "F1", "")], mode="auto")
        self.assertNotIn("release", self.step(), "of no release, no table")

    def test_the_skill_ends_each_step_with_the_table(self):
        text = " ".join((SKILLS / "flow/SKILL.md").read_text(encoding="utf-8").split())
        self.assertIn('`release` set in the step → after its skill, `flow.py --pack "<release>"`, pasted as it prints', text)
        self.assertIn("`FLOW --pack P1 --show`, pasted as it prints", " ".join((SKILLS / "pack/SKILL.md").read_text(encoding="utf-8").split()))


if __name__ == "__main__":
    unittest.main()
