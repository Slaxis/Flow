"""F200: `/feature [ids] --subagents` splits the batch by the cut of `/pack`, and shows the split before the yes."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_blocks  # noqa: E402
import test_example  # noqa: E402
import test_flow  # noqa: E402
from test_blocks import touch  # noqa: E402

from pack import blocks  # noqa: E402
from pack import split  # noqa: E402

SKILLS = test_flow.SCRIPT.parents[2]


class SplitTest(unittest.TestCase):
    setUp, tearDown, run_flow = test_flow.FlowTest.setUp, test_flow.FlowTest.tearDown, test_flow.FlowTest.run_flow
    plan = test_blocks.PackTest.plan

    def split(self, ids, touches, *flags, ok=True):
        out = subprocess.run([sys.executable, str(test_flow.SCRIPT), "--split", ids, *flags], cwd=self.dir, capture_output=True,
                             input=json.dumps(touches).encode("utf-8"))
        self.assertEqual(out.returncode == 0, ok, out.stderr.decode("utf-8"))
        self.assertNotIn("Traceback", out.stderr.decode("utf-8"))
        return (out.stdout if ok else out.stderr).decode("utf-8").replace("\r", "")

    def rows(self, text):
        return [[c.strip() for c in l.strip("| ").split(" | ")] for l in text.splitlines() if l.startswith("| ") and "---" not in l][1:]

    TWO_TIED = touch(F3=["a.py"], F4=["b.py"], F5=["a.py"])
    MAX = ("--flags", "--subagents", "max")

    def test_three_features_two_on_the_same_file_go_to_two_agents_and_the_plan_says_why(self):
        out = self.split("F3,F4,F5", self.TWO_TIED)
        self.assertIn("2 agentes", out)
        self.assertEqual([(r[2], r[3]) for r in self.rows(out)], [("F3, F5", "os mesmos arquivos: a.py"), ("F4", "não divide nada com os outros")])
        self.assertIn("`--subagents max`: 3 agentes", out)

    def test_the_most_parallel_form_gives_one_agent_to_each_and_says_what_forbids_them_at_once(self):
        for flags in (self.MAX, ("--flags", "subagents,max")):
            out = self.split("F3,F4,F5", self.TWO_TIED, *flags)
            self.assertIn("3 agentes", out)
            self.assertEqual([(r[0], r[2]) for r in self.rows(out)], [("1", "F3"), ("1", "F4"), ("2", "F5")])
            self.assertIn("depois de F3: os mesmos arquivos: a.py", self.rows(out)[2][3])

    def test_what_waits_for_one_feature_runs_at_once_only_in_the_most_parallel_form(self):
        self.plan([("F6", "F3", "todo"), ("F7", "F3", "todo")])
        apart = touch(F7=["c.py"], F3=["a.py"], F6=["b.py"])
        smart = self.split("F7,F3,F6", apart)
        self.assertIn("nenhum agente", smart, "one block: an agent for it alone gains nothing")
        self.assertIn("F3, F7, F6", smart, "what they wait for comes first, whatever the order typed")
        out = self.split("F7,F3,F6", apart, *self.MAX)
        self.assertEqual([(r[0], r[2]) for r in self.rows(out)], [("1", "F3"), ("2", "F7"), ("2", "F6")])
        self.assertIn("F7 espera F3", out)

    def test_the_cheapest_opens_three_at_a_time_and_the_most_parallel_all_of_them(self):
        self.plan([("F6", "", "todo")])
        apart = touch(F3=["a"], F4=["b"], F5=["c"], F6=["d"])
        self.assertEqual([r[0] for r in self.rows(self.split("F3,F4,F5,F6", apart))], ["1", "1", "1", "2"])
        self.assertIn("4 agentes, no máximo 3 ao mesmo tempo", self.split("F3,F4,F5,F6", apart))
        self.assertEqual([r[0] for r in self.rows(self.split("F3,F4,F5,F6", apart, *self.MAX))], ["1", "1", "1", "1"])

    def test_one_writer_builds_in_series_in_both_forms(self):
        for flags in ((), self.MAX):
            out = self.split("F3,F4,F5", {**self.TWO_TIED, "one_writer": True}, *flags)
            self.assertIn("um escritor só", out)
            self.assertIn("F3, F4, F5", out)
            self.assertEqual(self.rows(out), [])

    def test_it_is_the_cut_of_pack_and_no_other(self):
        touches = {i: {"files": [f], "alone": False} for i, f in (("F1", "a"), ("F2", "b"), ("F3", "a"))}
        found = [{"id": i, "name": i, "words": "", "waits": [], "held": None} for i in touches]
        self.assertEqual(split.share_out(found, touches)[0], blocks.propose(found, touches)[0])

    def test_a_feature_that_opens_agents_is_built_by_the_session(self):
        out = self.split("F3,F4,F5", {**touch(F3=["a"], F4=["b"]), "F5": {"files": ["c"], "opens_agents": True}})
        self.assertIn("2 agentes", out)
        self.assertEqual([(r[1], r[2]) for r in self.rows(out)], [("1", "F3"), ("2", "F4"), ("esta sessão", "F5")])

    def test_the_mark_of_the_plan_is_enough_for_the_split(self):
        self.plan([("F6", "🤖 abre agentes", "todo")])
        out = self.split("F3,F4,F6", touch(F3=["a"], F4=["b"], F6=["c"]))
        self.assertEqual([(r[1], r[2]) for r in self.rows(out)], [("1", "F3"), ("2", "F4"), ("esta sessão", "F6")])

    def test_what_cannot_start_is_out_of_the_split_with_what_holds_it(self):
        self.plan([("F6", "F9", "todo"), ("F7", "F6", "todo"), ("F9", "", "todo")])
        out = self.split("F3,F6,F7,F4", {**touch(F3=["a"], F7=["b"]), "F4": {"hold": "which format?"}})
        self.assertIn("(F6): espera F9", out)
        self.assertIn("(F7): espera F6", out)
        self.assertIn("(F4): sua resposta: which format?", out)
        self.assertEqual(self.rows(out), [])

    SESSION = {"files": ["z"], "opens_agents": True}

    def test_the_session_goes_first_when_that_gives_company_to_the_one_that_is_free(self):
        self.plan([("F6", "F3", "todo"), ("F7", "F5", "todo")])
        files = {**touch(F4=["b"], F6=["c"]), "F3": self.SESSION}
        for typed in ("F3,F4,F6", "F4,F3,F6"):
            self.assertEqual([(r[0], r[1], r[2]) for r in self.rows(self.split(typed, files, *self.MAX))],
                             [("1", "esta sessão", "F3"), ("2", "1", "F4"), ("2", "2", "F6")], typed)
        self.assertEqual([[b["ids"] for b in step] for step in self.steps("F4 F3 F5>F3 F6>F5", alone="F3 F5")],
                         [[["F3"]], [["F5"]], [["F4"], ["F6"]]], "through two of the session, one after the other")
        self.assertEqual([[b["ids"] for b in step] for step in self.steps("F4 F3 F5 F6>F5", alone="F3 F5")],
                         [[["F5"]], [["F4"], ["F6"]], [["F3"]]], "only the one that frees somebody goes before")
        self.assertEqual([[b["ids"] for b in step] for step in self.steps("F4 F3", alone="F3")], [[["F4"]], [["F3"]]])

    def test_the_limit_is_the_reason_only_of_what_the_limit_made_wait(self):
        self.plan([("F6", "F3", "todo"), ("F7", "", "todo"), ("F8", "", "todo")])
        why = lambda out, i: next(r[3] for r in self.rows(out) if r[2] == i)
        files = {**touch(F4=["b"], F6=["c"]), "F3": self.SESSION}
        for flags in ((), self.MAX):
            self.assertEqual(why(self.split("F3,F4,F6", files, *flags), "F4"), "vai depois de F3, desta sessão")
        many = touch(F4=["b"], F5=["c"], F7=["d"], F8=["e"])
        self.assertEqual(why(self.split("F4,F5,F7,F8", many), "F8"), "no máximo 3 por vez")
        self.assertEqual(why(self.split("F4,F5,F7,F3,F8", {**many, "F3": self.SESSION}), "F8"),
                         "no máximo 3 por vez · vai depois de F3, desta sessão", "both made it wait")

    def steps(self, plan, alone):
        rows = [row.partition(">") for row in plan.split()]
        found = [{"id": i, "waits": [on] if on else [], "held": None} for i, _, on in rows]
        return split.share_out(found, {i: {"files": [i], "alone": i in alone.split()} for i, _, _ in rows}, True)[1]

    def test_when_nothing_runs_at_once_in_either_form_it_says_what_ties_them_and_offers_no_other(self):
        out = self.split("F3,F4", touch(F3=["a.py"], F4=["a.py"]), *self.MAX)
        self.assertIn("- F3: não espera nada\n- F4: depois de F3: os mesmos arquivos: a.py", out)
        self.assertNotIn("mais barata", out)

    def test_nothing_can_run_at_once_is_said_only_when_no_form_can(self):
        self.plan([("F6", "F3", "todo"), ("F7", "F3", "todo")])
        out = self.split("F3,F6,F7", touch(F3=["a.py"], F6=["b.py"], F7=["c.py"]))
        self.assertIn("Dividido assim, nada roda ao mesmo tempo. Esta sessão constrói em série: F3, F6, F7.", out)
        self.assertIn("`--subagents max`: 3 agentes", out)
        self.assertIn("Nada aqui pode rodar ao mesmo tempo.", self.split("F3,F4", touch(F3=["a.py"], F4=["a.py"])))

    def test_a_feature_underway_is_of_this_batch(self):
        test_flow.FlowTest.set_states(self, F3="doing")
        self.assertIn("2 agentes", self.split("F3,F4,F5", self.TWO_TIED))

    def test_an_id_that_is_not_open_is_refused_by_name(self):
        self.assertIn("F99", self.split("F3,F99", touch(F3=["a"]), ok=False))
        self.assertIn("F2 (built)", self.split("F2,F3", touch(F2=["a"], F3=["b"]), ok=False))
        self.assertIn("F4", self.split("F3,F4", touch(F3=["a"]), ok=False), "its files were not said")
        self.split("", {}, ok=False)
        self.split("F3,F4,F5", self.TWO_TIED, "--flags", "delegate,subagents", ok=False)

    def test_every_flag_feature_takes_goes_on_to_the_script_and_no_other(self):
        head = (SKILLS / "feature" / "SKILL.md").read_text(encoding="utf-8").split("argument-hint:")[1].splitlines()[0]
        takes = sorted(set(re.findall(r"--[a-z-]+", head)) - {"--high"})  # `--high <station>` is an option of the script
        self.assertIn("--release", takes)
        self.assertIn("2 agentes", self.split("F3,F4,F5", self.TWO_TIED, "--flags", "--subagents",
                                              *(f for f in takes if f != "--delegate")), "of the two forms, one")
        self.run_flow("--engine", "--flags", *takes)
        self.run_flow("--ledger", "HEAD", "--ids", "F1", "--flags", *takes)
        run = lambda *a: subprocess.run([sys.executable, str(test_flow.SCRIPT), *a], cwd=self.dir, capture_output=True).returncode
        self.assertNotEqual(run("--engine", "--flags", "--subagents", "--close"), 0)
        self.assertNotEqual(run("--config", "--release"), 0, "a release is asked for in each call: nothing keeps it")

    def test_a_file_written_two_ways_and_a_need_named_twice_are_said_once(self):
        self.plan([("F6", "F3, F3", "todo"), ("F7", "F9, F9", "todo"), ("F9", "", "todo")])
        files = {"F3": {"files": ["Src/a.py"]}, "F4": {"files": ["x.py"]}, "F6": {"files": ["./src/a.py", "src/a.py"]}}
        out = self.split("F3,F4,F6,F7", files, *self.MAX)
        why = next(r[3] for r in self.rows(out) if r[2] == "F6")
        self.assertRegex(why, r"^depois de F3: F6 espera F3 · os mesmos arquivos: \S*src/a\.py$")
        self.assertIn("(F7): espera F9\n", out)
        road = self.dir / "docs" / "ROADMAP.md"
        road.write_text(road.read_text().replace("| Second | P2 | open |\n", ""))  # with a release open, F3 is of its packs
        waits = {c["id"]: c["waits"] for c in json.loads(self.run_flow("--pack", "new"))["candidates"]}
        self.assertEqual(waits["F6"], ["F3"], "and the same in /pack")

    def test_max_is_of_one_call_and_goes_on_to_the_feature(self):
        out = subprocess.run([sys.executable, str(test_flow.SCRIPT), "--config", "--subagents", "max"], cwd=self.dir, capture_output=True)
        self.assertIn("`--subagents max` vale só na chamada", out.stderr.decode("utf-8"))
        test_flow.FlowTest.direct(self)
        test_flow.FlowTest.set_states(self, F2="dev", F3="todo", F4="todo")
        step = json.loads(self.run_flow("--auto", "--flags", "--subagents", "max"))
        self.assertTrue(step["run"].endswith(" --subagents max"), step["run"])
        self.assertEqual(step["ignored"], [])
        self.assertIn("--max", json.loads(self.run_flow("--auto", "--flags", "max"))["ignored"], "alone it asks for nothing")
        line = lambda *a: json.loads(self.run_flow("--ledger", "HEAD", "--ids", "F1", "--flags", *a).splitlines()[0])["flags"]
        self.assertEqual(line("--subagents", "max"), ["subagents", "hostile", "max"])
        self.assertEqual(line("delegate", "max"), ["hostile", "delegate"])


class SkillTest(unittest.TestCase):
    def test_the_skill_asks_the_script_for_the_split_and_shows_it_before_the_yes(self):
        text = " ".join((SKILLS / "feature" / "SKILL.md").read_text(encoding="utf-8").split())
        for said in ("FLOW --split", "`--subagents max`", "before the yes", "\"one_writer\""):
            self.assertTrue(said in text, said)
        self.assertTrue("--subagents max" in (SKILLS / "flow" / "contract.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
