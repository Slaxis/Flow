"""F234: a project says what varies in its hand test, and each test keeps the case that was played."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow  # noqa: E402

TWO = {"Personagem": ["Ana", "Rui"], "Profissão": ["ferreiro", "médica"]}


class CasesTest(unittest.TestCase):
    setUp, tearDown, run_flow = test_flow.FlowTest.setUp, test_flow.FlowTest.tearDown, test_flow.FlowTest.run_flow

    def varies(self, axes):
        raw = axes if isinstance(axes, bytes) else json.dumps(axes, ensure_ascii=False).encode("utf-8")
        (self.dir / ".claude" / "flow-cases.json").write_bytes(raw)

    def call(self, *args, sent=b""):
        out = subprocess.run([sys.executable, str(test_flow.SCRIPT), *args], cwd=self.dir, capture_output=True, input=sent)
        return out.returncode, (out.stdout + out.stderr).decode("utf-8")

    def play(self, *cases, version="0.1.0", ok=True):
        code, text = self.call("--case", version, sent=json.dumps(cases, ensure_ascii=False).encode("utf-8"))
        self.assertEqual(code == 0, ok, text)
        return text

    @property
    def ledger(self):
        path = self.dir / ".claude" / "flow-ledger.jsonl"
        return path.read_text(encoding="utf-8") if path.is_file() else ""

    def test_the_case_played_is_marked_and_the_others_are_new(self):
        self.varies(TWO)
        self.play({"Personagem": "Ana", "Profissão": "ferreiro"})
        self.play({"Personagem": "Ana", "Profissão": "ferreiro"}, version="0.2.0")
        out = self.run_flow("--cases")
        self.assertIn("| Personagem | ferreiro | médica |", out)
        self.assertIn("| **Ana** | 2× · v0.2.0 | 🆕 |", out)
        self.assertIn("| **Rui** | 🆕 | 🆕 |", out)
        self.assertIn("4 casos · 1 já testado", out)

    def test_accents_and_capitals_are_forgiven_only_when_one_value_fits(self):
        self.varies({"Personagem": ["avó", "avô", "Inês"]})
        self.assertIn("Inês", self.play({"personagem": "INES"}))
        self.assertIn("avô", self.play({"Personagem": "avô"}))
        self.assertIn("avó, avô, Inês", self.play({"Personagem": "avo"}, ok=False))

    def test_a_case_out_of_the_list_writes_nothing_not_even_the_good_one_beside_it(self):
        self.varies(TWO)
        for bad in ({"Personagem": "Bia"}, {"Arma": "arco"}, {}, "Ana", {"Personagem": ["Ana"]}, {"Personagem": "Ana", "personagem": "Rui"}):
            with self.subTest(bad):
                before = self.ledger
                self.assertIn("nada foi gravado", self.play({"Personagem": "Ana"}, bad, ok=False))
                self.assertEqual(self.ledger, before)
        for version in ("", "0.1.0 e 0.2.0"):
            self.play({"Personagem": "Ana"}, version=version, ok=False)

    def test_a_value_that_left_the_list_breaks_nothing(self):
        self.varies(TWO)
        self.play({"Personagem": "Rui", "Profissão": "médica"}, {"Personagem": "Ana", "Profissão": "médica"})
        self.varies({"Personagem": ["Ana", "Bia"], "Profissão": ["médica"]})
        out = self.run_flow("--cases")
        self.assertIn("| **Ana** | 1× · v0.1.0 |", out)
        self.assertIn("| **Bia** | 🆕 |", out)
        self.assertIn("1 teste sem o caso inteiro", out)

    def test_with_three_things_the_screen_says_the_pairs_and_what_was_never_tried(self):
        self.varies({**TWO, "Lua": ["cheia", "nova", 3]})
        self.play({"Personagem": "Ana", "Profissão": "médica", "Lua": 3})
        out = self.run_flow("--cases")
        self.assertIn("| **Lua** | 1/3 | cheia, nova |", out)
        self.assertIn("| Personagem × Profissão | 1/4 |", out)
        self.assertIn("| Profissão × Lua | 1/6 |", out)
        self.assertIn("- os últimos: Ana · médica · 3 (v0.1.0)", out, "the summary names the cases played too")

    def test_a_long_list_goes_down_the_table_and_not_across(self):
        towns = [f"t{n}" for n in range(12)]
        self.varies({"Personagem": ["Ana", "Rui"], "Cidade": towns})
        self.play({"Personagem": "Ana", "Cidade": "t3"})
        out = self.run_flow("--cases")
        self.assertIn("| Cidade | Ana | Rui |", out)
        self.assertIn("| **t3** | 1× · v0.1.0 | 🆕 |", out)

    def test_a_project_that_says_nothing_sees_nothing_new(self):
        before = self.run_flow()
        self.assertIn("ainda não diz o que varia", self.run_flow("--cases"))
        self.play({"Personagem": "Ana"}, ok=False)
        self.assertEqual(self.ledger, "")
        self.varies(TWO)
        self.play({"Personagem": "Ana"})
        self.assertEqual(self.run_flow(), before, "the header does not speak of the cases")

    def test_a_file_written_wrong_is_said_and_stops_no_other_command(self):
        before = self.run_flow()
        for raw in (b"{", b"[]", b"{}", '{"Lua": []}'.encode(), '{"Lua": "cheia"}'.encode(), '{"Lua": [true]}'.encode(), '{"Lua": ["é"]}'.encode("cp1252"),
                    '{"Lua": ["a"], " Lua": ["b"]}'.encode()):
            with self.subTest(raw):
                self.varies(raw)
                code, text = self.call("--cases")
                self.assertEqual(code, 1, text)
                self.assertIn("flow-cases.json", text)
                self.assertNotIn("Traceback", text)
                self.assertEqual(self.run_flow(), before)

    def test_flow_never_runs_what_the_file_says(self):
        # decision of 2026-12-29: the project writes the list, Flow only reads it
        source = (test_flow.SCRIPT.parent / "case" / "cases.py").read_text(encoding="utf-8")
        for word in ("subprocess", "os.system", "eval(", "exec("):
            self.assertNotIn(word, source)

    def test_a_case_leaves_the_satisfaction_and_the_hand_test_alone(self):
        self.run_flow("--notes", "0.1.0", "--fates", "aprovou=1")
        before = self.run_flow()
        self.varies(TWO)
        self.play({"Personagem": "Ana"})
        self.assertEqual(self.run_flow(), before)
        self.assertEqual(json.loads(self.ledger.splitlines()[-1])["case"], {"Personagem": "Ana"})

    def test_a_value_that_left_the_list_is_not_counted_as_its_neighbour(self):
        self.varies({"Personagem": ["avó", "avô", "Rui"]})
        self.play({"Personagem": "avó"})
        self.assertIn("| **avô** | 🆕 |", self.run_flow("--cases"))
        self.varies({"Personagem": ["avô", "Rui"]})  # avó left the game; nobody ever played avô
        self.assertIn("| **avô** | 🆕 |", self.run_flow("--cases"))

    def test_a_thing_written_twice_is_refused_as_it_is_with_a_space(self):
        for second in (" Lua", "Lua"):
            with self.subTest(second):
                self.varies(('{"Lua": ["cheia"], "%s": ["nova"]}' % second).encode())
                code, text = self.call("--cases")
                self.assertEqual(code, 1, text)
                self.assertIn("flow-cases.json", text)

    def test_a_case_that_says_a_thing_twice_is_refused_in_any_case(self):
        self.varies(TWO)
        for second in ("personagem", "Personagem"):
            with self.subTest(second):
                code, text = self.call("--case", "0.1.0", sent=('[{"Personagem": "Ana", "%s": "Rui"}]' % second).encode())
                self.assertNotEqual(code, 0, text)
                self.assertEqual(self.ledger, "")

    def test_a_null_is_not_the_value_called_none(self):
        self.varies({"character": ["Ana", "Rui"], "weapon": ["none", "bow"]})
        self.call("--case", "0.1.0", sent=b'[{"character": "Ana", "weapon": null}]')
        kept = [json.loads(l)["case"] for l in self.ledger.splitlines()]
        self.assertNotIn({"character": "Ana", "weapon": "none"}, kept)


if __name__ == "__main__":
    unittest.main()
