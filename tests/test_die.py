"""F235: the die gives the case of the hand test that teaches the most, and says why."""
import itertools
import json
import random
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_cases  # noqa: E402
import test_flow  # noqa: E402

sys.path.insert(0, str(test_flow.SCRIPT.parent))
from case.cases import Test  # noqa: E402
from case.die import Die  # noqa: E402

THREE = {"Personagem": ["Ana", "Rui", "Bia"], "Profissão": ["ferreiro", "médica", "padeiro"]}


def pairs(case):
    return set(itertools.combinations(case.items(), 2))


class DieTest(unittest.TestCase):
    """The order, over histories built here."""

    def roll(self, varies, tests, version="0.2.0", state=None, touched=None):
        return Die(varies, tests, version, state or {}, touched or {}).order()

    def test_no_case_comes_back_while_another_is_new(self):
        tests = []
        for _ in range(9):
            case = self.roll(THREE, tests)[0]
            self.assertNotIn(case, [t.case for t in tests])
            tests.append(Test("0.1.0", case))
        self.assertEqual(self.roll(THREE, tests)[0], tests[0].case, "with all of them seen, the one tested longest ago")

    def test_every_value_is_seen_in_as_few_tests_as_the_longest_list_has(self):
        varies = {"a": list("12345"), "b": list("12345"), "c": list("123")}
        tests = []
        for _ in range(5):
            tests.append(Test("0.1.0", self.roll(varies, tests)[0]))
        self.assertEqual(set().union(*(t.case.items() for t in tests)), {(a, v) for a, vs in varies.items() for v in vs})

    def test_every_pair_takes_fewer_tests_than_drawing_blind(self):
        varies = {"a": list("12345"), "b": list("12345"), "c": list("1234"), "d": list("123")}
        cases = [dict(zip(varies, v)) for v in itertools.product(*varies.values())]
        every = set().union(*map(pairs, cases))

        def until_all(choose):
            tests, met = [], set()
            while met != every:
                tests.append(Test("0.1.0", choose(tests)))
                met |= pairs(tests[-1].case)
            return len(tests)

        blind = min(until_all(lambda _, r=random.Random(k): r.choice(cases)) for k in range(20))
        self.assertLess(until_all(lambda tests: self.roll(varies, tests)[0]), min(blind, 35))

    def test_what_the_version_touched_comes_first_until_it_is_tested_in_it(self):
        tests = [Test("0.1.0", {"Personagem": "Ana", "Profissão": "ferreiro"})]
        touched = {"Profissão": ["ferreiro"]}
        first = self.roll(THREE, tests, touched=touched)[0]
        self.assertEqual(first["Profissão"], "ferreiro", "tested in an older version: it changed since")
        tests.append(Test("0.2.0", first))
        self.assertNotEqual(self.roll(THREE, tests, touched=touched)[0]["Profissão"], "ferreiro")

    def test_what_broke_comes_back_when_its_fix_is_out_and_leaves_when_it_is_tested_again(self):
        broke = {"Personagem": "Ana", "Profissão": "ferreiro"}
        tests = [Test("0.1.0", broke, broke=("F1", "F2"))]
        self.assertNotEqual(self.roll(THREE, tests, state={"F1": "dev", "F2": "todo"})[0], broke)
        self.assertEqual(self.roll(THREE, tests, state={"F1": "dev", "F2": "done"})[0], broke)
        tests.append(Test("0.2.0", broke, fixed=("F1",)))
        self.assertEqual(self.roll(THREE, tests, state={"F1": "dev", "F2": "done"})[0], broke, "played before the whole fix was out")
        tests.append(Test("0.2.0", broke, fixed=("F1", "F2")))
        self.assertNotEqual(self.roll(THREE, tests, state={"F1": "dev", "F2": "done"})[0], broke)

    def test_a_player_counts_for_the_pairs_and_never_for_the_goal_of_the_author(self):
        ana = {"Personagem": "Ana", "Profissão": "ferreiro"}
        die = Die(THREE, [Test("0.1.0", ana, player=True)], "0.2.0", {}, {})
        self.assertEqual(die.missing(), {"Personagem": 3, "Profissão": 3})
        self.assertNotEqual(die.order()[0], ana)

    def test_the_same_history_gives_the_same_order_and_no_case_twice_in_it(self):
        one, two = self.roll(THREE, []), self.roll(THREE, [])
        self.assertEqual(one, two)
        self.assertEqual(len({tuple(c.items()) for c in one}), 9)
        self.assertNotEqual(one, self.roll(THREE, [], version="0.3.0"), "another version draws its ties again")

    def test_with_too_many_cases_to_list_the_first_is_still_all_new(self):
        varies = {f"x{n}": [str(v) for v in range(12)] for n in range(9)}
        tests = []
        for _ in range(4):
            case = self.roll(varies, tests, touched={"x3": ["7"]} if not tests else None)[0]
            self.assertFalse({p for t in tests for p in t.case.items()} & case.items())
            tests.append(Test("0.1.0", case))
        self.assertEqual(tests[0].case["x3"], "7")

    def test_with_too_many_cases_the_next_rolls_are_still_other_cases(self):
        varies = {f"x{n}": ["a", "b", "c"] for n in range(8)}
        two = [Test("0.1.0", dict.fromkeys(varies, v)) for v in "ab"]  # one value left of each thing
        broke = [Test("0.1.0", dict.fromkeys(varies, "a"), broke=("F1",))]
        for tests in (two, broke):
            order = self.roll(varies, tests, state={"F1": "dev"})
            self.assertGreater(len(order), 100)
            self.assertEqual(order[0], dict.fromkeys(varies, "c" if tests is two else "a"))

    def test_a_value_two_things_share_is_said_with_its_thing(self):
        die = Die({"ataca": ["Ana", "Rui"], "defende": ["Ana", "Rui"]}, [Test("0.1.0", {"ataca": "Rui", "defende": "Ana"})], "0.2.0", {}, {})
        self.assertIn("Ana (ataca)", die.why({"ataca": "Ana", "defende": "Rui"}))


class RollTest(unittest.TestCase):
    """The command, as the skills call it."""
    tearDown, run_flow = test_flow.FlowTest.tearDown, test_flow.FlowTest.run_flow
    varies, call = test_cases.CasesTest.varies, test_cases.CasesTest.call
    play, ledger = test_cases.CasesTest.play, test_cases.CasesTest.ledger

    def setUp(self):
        test_flow.FlowTest.setUp(self)
        self.varies(THREE)

    def roll_lines(self, *args, sent=b""):
        code, text = self.call("--roll", *args, sent=sent)
        self.assertEqual(code, 0, text)
        return text.replace("\r\n", "\n")

    def ready(self, item, state):
        plan = self.dir / "docs" / "CHECKLIST.md"
        was = plan.read_text(encoding="utf-8")
        row = next(l for l in was.splitlines() if l.startswith(f"| {item} |"))
        plan.write_text(was.replace(row, re.sub(r"\| (todo|doing|built|review|dev|done) \|", f"| {state} |", row)), encoding="utf-8")

    def test_a_roll_says_one_case_why_and_what_is_left_and_writes_nothing(self):
        out = self.roll_lines()
        self.assertRegex(out, r"^🎲 \*\*\w+ · \w+\*\* · você nunca testou \w+, \w+\n- 🎯 sua meta, cada valor uma vez: 0/3 Personagem · 0/3 Profissão")
        self.assertEqual(out, self.roll_lines())
        self.assertNotEqual(out.splitlines()[0], self.roll_lines("2").splitlines()[0])
        self.assertEqual(self.ledger, "")

    def test_with_every_value_seen_it_says_that_stopping_is_fine(self):
        for who, job in zip(*THREE.values()):
            self.play({"Personagem": who, "Profissão": job}, version="0.0.1")
        self.assertIn("pode parar aqui", self.roll_lines())
        touched = self.roll_lines("--touched", "-", sent='{"profissao": ["Medica"]}'.encode())
        self.assertIn("esta versão mexeu em médica", touched)
        self.assertNotIn("pode parar", touched)

    def test_what_broke_is_kept_with_its_items_and_a_player_with_his_mark(self):
        sent = json.dumps([{"Personagem": "Ana"}]).encode()
        code, text = self.call("--case", "0.0.9", "--broke", "F1", sent=sent)
        self.assertEqual(code, 0, text)
        self.assertEqual(json.loads(self.ledger.splitlines()[-1])["broke"], ["F1"])
        self.call("--case", "0.0.9", "--player", sent=sent)
        self.assertEqual(json.loads(self.ledger.splitlines()[-1])["by"], "player")
        before = self.ledger
        code, text = self.call("--case", "0.0.9", "--broke", "F999", sent=sent)
        self.assertNotEqual(code, 0)
        self.assertIn("F999", text)
        self.assertEqual(self.ledger, before)

    def test_a_roll_asked_wrong_is_refused_with_no_traceback(self):
        for args, sent in ((("0",), b""), (("-1",), b""), (("x",), b""), (("--touched", "-"), b"[]"),
                           (("--touched", "-"), '{"Profissão": ["ferreiro"], "Profissão": ["médica"]}'.encode()), (("--touched", "-"), '{"Lua": ["cheia"]}'.encode()),
                           (("--touched", "ferreiro"), b"")):
            with self.subTest(args):
                code, text = self.call("--roll", *args, sent=sent)
                self.assertNotEqual(code, 0, text)
                self.assertNotIn("Traceback", text)

    def test_what_broke_and_left_the_list_holds_nothing(self):
        self.varies({"Personagem": ["Ana", "Rui", "Bia"]})
        self.call("--case", "0.0.1", "--broke", "F3", sent=b'[{"Personagem": "Ana"}]')
        self.varies({"Personagem": ["Rui", "Bia"]})
        self.play({"Personagem": "Rui"}, {"Personagem": "Bia"}, version="0.0.1")
        self.ready("F3", "dev")
        self.assertIn("pode parar aqui", self.roll_lines())

    def test_a_case_played_with_the_fix_keeps_which_items_were_ready(self):
        self.call("--case", "0.0.1", "--broke", "F3", sent=b'[{"Personagem": "Ana"}]')
        again = lambda: (self.play({"Personagem": "Ana", "Profissão": "ferreiro"}), json.loads(self.ledger.splitlines()[-1]))[1]
        self.ready("F3", "todo")
        self.assertNotIn("tried", again())
        self.ready("F3", "dev")
        self.assertIn("(F3)", self.roll_lines())
        self.assertEqual(again()["tried"], ["F3"])
        self.assertNotIn("(F3)", self.roll_lines())

    def test_only_the_first_roll_says_that_everything_was_seen(self):
        self.varies({"Personagem": ["Ana", "Rui"]})
        self.play({"Personagem": "Ana"}, {"Personagem": "Rui"}, version="0.0.1")
        self.assertIn("tudo já foi visto", self.roll_lines())
        self.assertIn("já testado, a última vez na v0.0.1", self.roll_lines("2"))

    def test_a_project_that_says_nothing_is_told_how(self):
        (self.dir / ".claude" / "flow-cases.json").unlink()
        self.assertIn("/flow cases", self.roll_lines())


if __name__ == "__main__":
    unittest.main()
