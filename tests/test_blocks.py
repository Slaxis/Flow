"""F213: `/pack` cuts the next features into blocks: what waits for each other or touches the same files goes together."""
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_canon  # noqa: E402
import test_example  # noqa: E402
import test_flow  # noqa: E402

SKILLS = test_flow.SCRIPT.parents[2]
sys.path.insert(0, str(test_flow.SCRIPT.parent))
from pack import blocks  # noqa: E402
from pack import packview  # noqa: E402


def touch(**files):
    return {i: {"files": f} for i, f in files.items()}


class CutTest(unittest.TestCase):
    """The cut alone: ids in the order of the track, what each waits for, the files each touches."""

    def cut(self, ids, deps, touches, held=()):
        found, waits = blocks.cut(ids, {i: set(deps.get(i, ())) for i in ids}, touches, dict(held))
        return [b["ids"] for b in found], [b["after"] for b in found], waits

    def test_two_features_on_the_same_file_go_in_one_block(self):
        ids, after, _ = self.cut(["F1", "F2", "F3"], {}, touch(F1=["a.py"], F2=["b.py"], F3=["a.py"]))
        self.assertEqual((ids, after), ([["F1", "F3"], ["F2"]], [[], []]))

    def test_a_file_is_the_same_however_it_is_written_and_a_folder_holds_its_files(self):
        for a, b in (("src/a.py", "src\\a.py"), ("./src/a.py", "SRC/A.py"), ("src/", "src/a.py"), ("src", "src/x/a.py"),
                     ("src//a.py", "src/a.py"), ("lib/../src/a.py", "src/a.py"), (".", "src/a.py"), ("src/*", "src/a.py"), ("src/**/*.py", "src/x/a.py"),
                     ("docs/ação.md", "docs/ac\u0327a\u0303o.md")):
            with self.subTest(a=a, b=b):
                self.assertEqual(self.cut(["F1", "F2"], {}, touch(F1=[a], F2=[b]))[0], [["F1", "F2"]])
        self.assertEqual(self.cut(["F1", "F2"], {}, touch(F1=["src/a"], F2=["src/ab"]))[0], [["F1"], ["F2"]])

    def test_a_block_holds_four_and_the_next_one_waits_for_it(self):
        ids = [f"F{n}" for n in range(1, 7)]
        found, after, _ = self.cut(ids, {}, touch(**{i: ["a.py"] for i in ids}))
        self.assertEqual((found, after), ([ids[:4], ids[4:]], [[], [1]]))

    def test_what_waits_for_the_author_leaves_with_everything_that_depends_on_it(self):
        ids, _, waits = self.cut(["F1", "F2", "F3", "F4"], {"F2": ["F1"], "F3": ["F2"]}, touch(F4=["a.py"]), {"F1": "you"})
        self.assertEqual(ids, [["F4"]])
        self.assertEqual(waits, {"F1": "you", "F2": ["F1"], "F3": ["F2"]})

    def test_whatever_the_plan_the_blocks_keep_the_order_and_never_share_a_file_at_once(self):
        rnd = random.Random(213)
        for _ in range(400):
            ids = [f"F{n}" for n in range(1, rnd.randint(2, 13))]
            deps = {i: set(rnd.sample(ids[:k], min(k, rnd.choice((0, 0, 1, 2))))) for k, i in enumerate(ids)}
            touches = {i: {"files": rnd.sample(["a", "b/c", "b", "d", "e", "f", "g"], rnd.randint(1, 2))} for i in ids}
            found, waits = blocks.cut(ids, deps, touches, {i: "you" for i in ids if rnd.random() < .1})
            built = [i for b in found for i in b["ids"]]
            self.assertEqual(sorted([*built, *waits]), sorted(ids), "each one once")
            for i in built:
                self.assertLessEqual(deps[i], set(built[:built.index(i)]), "after what it waits for")
            for n, b in enumerate(found, 1):
                self.assertLessEqual(len(b["ids"]), blocks.MOST)
                for m, other in enumerate(found[:n - 1], 1):
                    tied = any(blocks.share(touches[x]["files"], touches[y]["files"]) or y in deps[x]
                               for x in b["ids"] for y in other["ids"])
                    self.assertEqual(m in b["after"], tied, "free of each other, or one waits")


    def test_the_drawing_says_who_waits_for_whom_no_more_and_no_less_and_the_steps_keep_the_order(self):
        rnd = random.Random(219)
        for _ in range(400):
            ids = [f"F{n}" for n in range(1, rnd.randint(2, 13))]
            deps = {i: set(rnd.sample(ids[:k], min(k, rnd.choice((0, 0, 1, 2))))) for k, i in enumerate(ids)}
            touches = {i: {"files": rnd.sample("abcdefghij", rnd.randint(1, 2)), "alone": rnd.random() < .1} for i in ids}
            found = [{**b, "id": f"P{b['n']}", "icon": "🎵", "name": f"bloco {b['n']} " + "x" * rnd.randint(0, 28)} for b in blocks.cut(ids, deps, touches, {})[0]]
            drawn, seen, full = set(), set(), set()
            for line in packview.graph(found):
                self.assertLessEqual(len(line), packview.WIDE)
                at = [int(n) for n in re.findall(r"bloco (\d+)", line)]
                seen |= set(at)
                self.assertFalse(drawn & set(zip(at, at[1:])), "each arrow once")
                drawn |= set(zip(at, at[1:]))
                full |= {pair for pair, arrow in zip(zip(at, at[1:]), re.findall("──►|┄┄►", line)) if arrow == "──►"}
            needs = {(m, b["n"]) for b in found for m in b["needs"]}
            self.assertLessEqual(full, needs, "a full arrow is a need")
            self.assertEqual(self.before(full, len(found)), self.before(needs, len(found)), "and no need is lost")
            self.assertEqual(seen, {b["n"] for b in found})
            self.assertLessEqual(drawn, {(m, b["n"]) for b in found for m in b["after"]}, "no arrow of its own")
            self.assertEqual(self.before(drawn, len(found)), self.before({(m, b["n"]) for b in found for m in b["after"]}, len(found)))
            for name, steps in blocks.strategies(found, False).items():
                done = set()
                for step in steps:
                    self.assertTrue(all(set(b["after"]) <= done for b in step), name)
                    self.assertFalse(len(step) > 1 and any(b["alone"] for b in step), "it opens agents: never with others")
                    done |= {b["n"] for b in step}
                self.assertTrue(name == "subagents" or len(done) == len(found))
            for b in found:
                if touches[b["ids"][0]]["alone"]:
                    self.assertEqual(len(b["ids"]), 1)

    def test_the_full_arrow_is_a_need_and_the_dashed_one_only_a_file(self):
        found, _ = blocks.cut(["F1", "F2", "F3"], {"F1": set(), "F2": {"F1"}, "F3": set()},
                              {"F1": {"files": ["a"], "alone": True}, "F2": {"files": ["b"], "alone": True}, "F3": {"files": ["b"]}}, {})
        self.assertEqual(packview.graph([{**b, "id": f"P{b['n']}", "icon": "🎵", "name": b["ids"][0]} for b in found]), ["P1 🎵 F1 ──► P2 🎵 F2 ┄┄► P3 🎵 F3"])

    def before(self, pairs, n):
        out = {}
        for k in range(1, n + 1):
            mine = {a for a, b in pairs if b == k}
            out[k] = mine.union(*(out[a] for a in mine))
        return out


class PackTest(unittest.TestCase):
    tearDown, run_flow = test_flow.FlowTest.tearDown, test_flow.FlowTest.run_flow

    def setUp(self):
        """The throwaway project with no pack and no release yet: the first cut takes P1."""
        test_flow.FlowTest.setUp(self)
        road = self.dir / "docs" / "ROADMAP.md"
        road.write_text("".join(line for line in road.read_text().splitlines(True) if not re.match(r"\| (P\d|Second|0\.1\.0)", line)))
        self.blank = {path: path.read_text() for path in (road, self.dir / "docs" / "CHECKLIST.md")}

    def again(self):
        """The plan as it was before any cut."""
        for path, text in self.blank.items():
            path.write_text(text)
        shutil.rmtree(self.dir / ".claude/flow-packs", ignore_errors=True)

    def pack(self, touches, *flags, ok=True):
        raw = touches if isinstance(touches, str) else json.dumps(touches)
        out = subprocess.run([sys.executable, str(test_flow.SCRIPT), "--pack", "-", *flags], cwd=self.dir, capture_output=True,
                             input=raw.encode("utf-8"))
        self.assertEqual(out.returncode == 0, ok, out.stderr.decode("utf-8"))
        self.assertNotIn("Traceback", out.stderr.decode("utf-8"))
        return (out.stdout if ok else out.stderr).decode("utf-8")

    ALL = touch(F3=["a.py"], F4=["a.py"], F5=["b.py"])

    def cut(self, touches):
        """What the first call gives back: the blocks, with their stories in blank."""
        return json.loads(self.pack(touches))["blocks"]

    def screen(self, touches, *flags):
        """The two calls of the skill: the cut, then the same answer with a story for each block."""
        first = self.pack(touches, *flags)
        if not first.startswith("{"):
            return first
        told = [{**b, "icon": "🎵", "name": "Nome de " + b["ids"][0], "what": "o que é " + b["ids"][0], "first": "a ordem dela",
                 "end": "o fim de " + b["ids"][0], "test": "o teste de " + b["ids"][0]} for b in json.loads(first)["blocks"]]
        return self.pack({**touches, "blocks": told, "release": "O próximo", "sees": "o que ele traz"}, *flags)

    def yes(self, touches, *flags):
        """The screen, and the author's yes to it."""
        out = self.screen(touches, *flags)
        self.accepted = self.ask("yes")
        return out

    def test_a_block_is_told_by_its_name_its_order_what_it_waits_for_and_where_it_ends(self):
        self.plan([("F6", "F3", "todo"), ("F7", "", "todo"), ("F8", "", "todo")])
        out = self.screen(touch(**{f"F{n}": ["a.py"] for n in range(3, 9)})).replace("\r", "")
        story = out.split("**P2 🎵 Nome de F7**")[1].split("\n\n")[0]
        for said in ("2 features", "**O que é:** o que é F7", "**Ordem:** a ordem dela · espera P1 🎵 Nome de F3", "**No fim:** o fim de F7", "Teste:** o teste de F7", "F7 → F8"):
            self.assertIn(said, story)
        self.assertIn("não espera nada", out)
        said = re.sub(r"(Nome de|é|fim de|teste de) F|\*\*Features:.*", "", out)
        self.assertNotRegex(said, r"\bF\d|a\.py", "the ids of the features have one line, the last of the story")

    def test_the_graph_and_the_pipelines_that_fit_with_one_recommended(self):
        self.plan([("F6", "F3", "todo"), ("F7", "", "todo"), ("F8", "", "todo"), ("F9", "", "todo")])
        apart = touch(F3=["a.py"], F4=["a.py"], F5=["b.py"], F6=["a.py"], F7=["a.py"], F8=["a.py"], F9=["c.py"])
        out = self.screen(apart).replace("\r", "")
        self.assertIn("P1 🎵 Nome de F3 ┄┄► P3 🎵 Nome de F8\nP2 🎵 Nome de F5   (livre)\n", out, "the same file is not a dependency")
        rows = [l for l in out.splitlines() if l.startswith("| ") and "---" not in l][1:]
        self.assertEqual([r.split(" | ")[0] for r in rows], ["| **A · Sob medida** ✅", "| B · Ao mesmo tempo", "| C · Em série"])
        self.assertEqual([r.split(" | ")[-1] for r in rows],
                         ["`/pack [P1, P2, P4]` → `/pack P3` |", "`/pack [P1, P2, P4]` |", "`/pack P1` → `/pack P2` → `/pack P3` → `/pack P4` |"])
        writer = self.screen({**apart, "one_writer": True})
        self.assertNotIn("/pack [", writer)
        self.assertIn("um escritor só", writer)

    def test_a_feature_that_opens_agents_is_a_block_by_itself_built_by_the_session(self):
        """Seen in the test of 0.20.12: a smoke test of agents went in a `--delegate`, and an agent opens none."""
        out = self.screen({**self.ALL, "F3": {"files": ["a.py"], "opens_agents": True}})
        self.assertIn("**Features:** F3\n", out.replace("\r", ""))
        self.assertNotRegex(out, r"/pack \[[^`]*P1")
        self.pack({**self.ALL, "F3": {"files": ["a.py"], "opens_agents": "yes"}}, ok=False)
        self.pack({**self.ALL, "one_writer": "yes"}, ok=False)

    def test_what_does_not_wait_is_never_said_to_wait(self):
        """Found by the hostile review: with one block for agents and one for the session, both free, it said each waits."""
        out = self.screen({**self.ALL, "F3": {"files": ["c.py"], "opens_agents": True}, "F4": {"files": ["b.py"]}})
        self.assertIn("Nada pode rodar", out)
        self.assertNotIn("espera o anterior", out)

    def test_with_everything_free_nothing_is_left_for_another_pack(self):
        out = self.screen(self.ALL)
        self.assertIn("| **A · Ao mesmo tempo** ✅", out)
        self.assertNotIn("O resto", out)

    def test_every_command_it_prints_runs(self):
        for flags in ((), ("--flags", "delegate"), ("--flags", "subagents")):
            self.again()
            for asked in set(re.findall(r"`/pack ([^`]+)`", self.yes(self.ALL, *flags))) - {"yes"}:
                with self.subTest(asked):
                    self.assertRegex(self.ask(asked)["run"], r"^/feature (F\d+|\[F\d+(, F\d+)+\]) --(delegate|subagents --dont-ask)$")

    def test_a_block_with_no_story_is_refused_and_so_is_a_name_that_names_two(self):
        cut = [{**b, "icon": "🎵", "name": f"n{k}", "what": "w", "first": "f", "end": "e", "test": "t"} for k, b in enumerate(self.cut(self.ALL))]
        self.ALL = {**self.ALL, "release": "R"}
        self.assertIn("n0", self.pack({**self.ALL, "blocks": cut}))
        for field in ("icon", "name", "what", "first", "end", "test"):
            for blank in ("  ", 3):
                with self.subTest(field, blank=blank):
                    self.assertIn("[F3, F4]", self.pack({**self.ALL, "blocks": [{**cut[0], field: blank}, cut[1]]}, ok=False))
        self.assertIn("F5", self.pack({**self.ALL, "blocks": cut[:1]}, ok=False))
        self.assertIn("[F3, F4]", self.pack({**self.ALL, "blocks": [{**cut[0], "ids": ["F3"]}, cut[1]]}, ok=False), "another cut")
        self.assertIn("n0", self.pack({**self.ALL, "blocks": [cut[0], {**cut[1], "name": "n0"}]}, ok=False))
        self.assertIn("40", self.pack({**self.ALL, "blocks": [{**cut[0], "name": "x" * 41}, cut[1]]}, ok=False))
        for wrong in ("x", {}, [3], [{}], [{"ids": 3}]):
            with self.subTest(wrong):
                self.pack({**self.ALL, "blocks": wrong}, ok=False)

    def ask(self, typed, *flags):
        """`/pack P1`: the command it runs, or the refusal."""
        out = subprocess.run([sys.executable, str(test_flow.SCRIPT), "--pack", typed, *flags], cwd=self.dir, capture_output=True)
        self.assertNotIn("Traceback", out.stderr.decode("utf-8"))
        said = out.stdout.decode("utf-8")
        return out.stderr.decode("utf-8") if out.returncode else json.loads(said) if said.startswith("{") else said

    def test_one_suggestion_only_the_end_repeats_the_first_step_of_the_one_marked(self):
        """F222: seen in a game, the table marked three at once and the last line gave one."""
        free = touch(F3=["a.py"], F4=["b.py"], F5=["c.py"])
        for way, end in ((None, "`/pack [P1, P2, P3]`"), ("delegate", "`/pack P1` · cabe num dia")):
            with self.subTest(way):
                self.again()
                out = self.screen({**free, **({"recommend": way, "because": "cabe num dia"} if way else {})}).replace("\r", "").rstrip()
                call, _, why = end.partition(" · ")
                self.assertEqual(out.splitlines()[-1], f"👉 `/pack yes` escreve estes packs no plano; depois, {call} constrói" + (f" · {why}" if why else ""))
                marked = next(l for l in out.splitlines() if "✅" in l)
                self.assertIn(end.split(" · ")[0], marked)
                self.assertEqual((out.count("👉"), out.count("✅"), out.count("/feature")), (1, 1, 0))
        typed = self.screen({**free, "recommend": "subagents", "because": "tudo livre"}, "--flags", "delegate")
        self.assertTrue(typed.rstrip().endswith("depois, `/pack P1` constrói"), "the reason of another pipeline stays out")
        self.assertIn("mixed", self.refused({**free, "recommend": "mixed"}))

    def refused(self, touches):
        told = [{**b, "icon": "i", "name": f"n{k}", "what": "w", "first": "f", "end": "e", "test": "t"} for k, b in enumerate(self.cut(touches))]
        return self.pack({**touches, "blocks": told, "release": "R"}, ok=False)

    def test_a_pack_runs_by_its_id_with_the_interface_of_feature(self):
        self.assertIn("nenhum pack aberto no plano: rode `/pack`", self.ask("P1"), "nothing proposed yet")
        self.yes(self.ALL)
        for typed, flags, run in (
                ("P1", (), "/feature [F3, F4] --delegate"), ("p2", (), "/feature F5 --delegate"),
                ("[P2, P1]", (), "/feature [F3, F4, F5] --subagents --dont-ask"),
                ("P1,P2", ("--flags", "delegate"), "/feature [F3, F4, F5] --delegate"),
                ("P1", ("--flags", "subagents,max"), "/feature [F3, F4] --subagents max --dont-ask"),
                ("P1", ("--flags", "no-hostile", "--effort", "low", "--high", "check"), "/feature [F3, F4] --delegate --no-hostile --effort low --high check"),
                ("P1", ("--flags", "no-subagents"), "/feature [F3, F4] --dont-ask --no-subagents")):
            with self.subTest(typed, flags=flags):
                self.assertEqual(self.ask(typed, *flags)["run"], run)
        said = self.ask("[P1, P2]")
        self.assertEqual(said["packs"], ["P1 🎵 Nome de F3", "P2 🎵 Nome de F5"])
        self.assertIn("2 agentes", self.run_split(said["split"], "F3,F4,F5"), "the split reads what the proposal kept")
        for wrong in ("P9", "F3", "P1,P9", "[]"):
            with self.subTest(wrong):
                self.assertIn("P1, P2", self.ask(wrong))

    def run_split(self, entries, ids):
        return subprocess.run([sys.executable, str(test_flow.SCRIPT), "--split", ids, "--flags", "subagents"], cwd=self.dir, capture_output=True,
                              input=json.dumps(entries).encode("utf-8")).stdout.decode("utf-8")

    def test_packs_that_cannot_run_together_are_refused_and_in_series_they_run(self):
        self.plan([("F6", "F3", "todo"), ("F7", "", "todo"), ("F8", "", "todo")])
        self.yes(touch(**{f"F{n}": ["a.py"] for n in range(3, 9)}))
        said = self.ask("P1,P2")
        self.assertIn("P2 🎵 Nome de F7 vem depois de P1", said)
        self.assertIn("`/pack P1`", said)
        self.assertIn("`/pack [P1, P2] --delegate`", said)
        self.assertEqual(self.ask("P1,P2", "--flags", "delegate")["run"], "/feature [F3, F4, F5, F6, F7, F8] --delegate")
        self.assertIn("--delegate", self.ask("P2")["run"], "only the same file: the order is a preference")
        self.again(), self.plan([("F6", "F3", "todo"), ("F7", "", "todo"), ("F8", "", "todo")])
        self.yes({**touch(F3=["a.py"], F4=["b.py"], F5=["c.py"], F6=["a.py"], F7=["d.py"], F8=["e.py"]), "one_writer": True})
        self.assertIn("um escritor só", self.ask("P1,P2"))

    def test_the_pack_to_run_first_is_one_still_to_build(self):
        """Found by the hostile review: with P1 built and P2 missing, it said to run P1 first."""
        self.plan([("F6", "", "todo"), ("F7", "", "todo"), ("F8", "F3, F4", "todo")])
        self.yes(touch(F3=["a.py"], F4=["b.py"], F5=["b.py"], F6=["b.py"], F7=["b.py"], F8=["c.py"]))
        path = self.dir / "docs" / "CHECKLIST.md"
        path.write_text(path.read_text().replace("| F3 | the third | | todo |", "| F3 | the third | | dev |"))
        said = self.ask("P3")
        self.assertIn("F8: espera F4", said)
        self.assertIn("`/pack P2`", said)

    def test_a_proposal_with_nothing_ready_replaces_the_one_before(self):
        """Found by the hostile review: `/pack P1` ran the older one, with a feature that now waits for the author."""
        self.screen(self.ALL)
        self.pack({i: {"hold": "qual formato?"} for i in ("F3", "F4", "F5")})
        self.assertIn("nenhuma proposta espera o seu sim", self.ask("yes"))

    def test_a_refusal_never_names_a_pack_that_would_be_refused_too(self):
        """Found by the hostile review: with P1 underway, the pack that waits for it said to run P1."""
        self.plan([("F6", "F3", "todo")])
        with (self.dir / "docs" / "CHECKLIST.md").open("a") as f:
            f.write("| F4 | the fourth | | todo | |\n")
        self.yes({**touch(F3=["a.py"], F4=["a.py"], F5=["c.py"]), "F6": {"files": ["b.py"], "opens_agents": True}})
        path = self.dir / "docs" / "CHECKLIST.md"
        kept, last = path.read_text(), next(w for w in ("P1", "P2", "P3") if "F6" in str(self.ask(w)))
        self.assertIn("`/pack P1`", self.ask(last))
        for i, state in (("F3", "doing"), ("F4", "dev")):
            with self.subTest(state):
                now, n = re.subn(rf"(\| {i} \|[^|]*\|[^|]*\|) todo ", rf"\1 {state} ", kept)
                self.assertEqual(n, 1)
                path.write_text(now)
                said = self.ask(last)
                self.assertIn("F6: espera F3", said)
                self.assertEqual("`/pack P1`" in said, state == "dev", "with F4 built, what is left of P1 still runs")

    def state(self, *ids, to="dev"):
        path = self.dir / "docs" / "CHECKLIST.md"
        for i in ids:
            now, n = re.subn(rf"(\| {i} \|[^|]*\|[^|]*\|) \w+ ", rf"\1 {to} ", path.read_text())
            self.assertEqual(n, 1, i)
            path.write_text(now)

    def test_the_screen_says_that_a_command_runs_its_step_and_no_more(self):
        """F228: "eu não entendi direito se executar pack P1 executa o grafo que ele sugeriu ou se só executa P1"."""
        said = "Cada comando roda só o seu passo"
        self.assertIn(said, self.screen(self.ALL))
        self.assertIn(said, self.screen(self.ALL, "--flags", "delegate"))
        self.assertNotIn(said, self.screen(self.ALL, "--flags", "subagents"), "one step: nothing comes after it")

    def coming(self):
        """What the table of the release ends with."""
        return self.run_flow("--pack").rstrip().splitlines()[-1].removeprefix("👉 ").strip("`")

    def test_each_step_names_the_next_of_its_pipeline_and_the_last_names_none(self):
        """F228: P1 and P2 free, P3 after P1. A is [P1, P2] then P3; the one in series is P1, P2, P3."""
        self.plan([("F6", "F3", "todo")])
        with (self.dir / "docs" / "CHECKLIST.md").open("a") as f:
            f.write("| F4 | the fourth | | todo | |\n| F5 | the fifth | | todo | |\n")
        self.yes({**touch(F3=["a.py"], F4=["a.py"], F5=["c.py"]), "F6": {"files": ["b.py"], "opens_agents": True}})
        for k, row in (("P1", "F3, F4"), ("P2", "F5"), ("P3", "F6")):
            self.assertRegex((self.dir / "docs/ROADMAP.md").read_text(encoding="utf-8"), rf"\| {k} \| [^|]+ \| {row} \| O próximo \|")
        self.assertEqual(self.coming(), "/pack [P1, P2]", "the marked one, before anything runs")
        self.ask("P1"), self.state("F3", "F4")
        self.assertEqual(self.coming(), "/pack P2", "a step of the one in series only")
        self.ask("P2"), self.state("F5")
        self.assertEqual(self.coming(), "/pack P3")
        self.state("F6"), self.state("F5", to="todo")
        self.assertEqual(self.coming(), "/pack P2", "what was left behind comes back")
        self.state("F5")
        self.assertNotIn("/pack", self.coming())

    def test_a_step_half_built_goes_on_with_what_is_left_of_it(self):
        self.plan([("F6", "F3", "todo")])
        self.yes({**touch(F3=["a.py"], F4=["b.py"], F5=["c.py"]), "F6": {"files": ["d.py"], "opens_agents": True}})
        self.state("F3")
        self.assertIn("`/pack [P2, P3]`", self.ask("A"))

    def test_what_is_left_of_a_step_goes_on_in_the_pipeline_the_author_follows(self):
        """Found by the hostile review: with P1 and P2 built, P3 is what is left of A and also a step of the one in series."""
        for first, then in (("P1,P2,P3", "/pack [P4, P5]"), ("P1", "/pack P4")):
            with self.subTest(first):
                self.again(), self.plan([("F6", "", "todo"), ("F7", "", "todo")])
                with (self.dir / "docs" / "CHECKLIST.md").open("a") as f:
                    f.write("| F4 | the fourth | | todo | |\n| F5 | the fifth | | todo | |\n")
                self.yes(touch(**{f"F{n}": [f"{n}.py"] for n in range(3, 8)}))
                self.ask(first)
                self.state("F3", "F4")
                self.ask("P3"), self.state("F5")
                self.assertEqual(self.coming(), then)

    def test_a_whole_pipeline_is_refused_by_its_letter_with_the_step_to_begin_by(self):
        self.yes(self.ALL)
        for typed in ("A", "a", "[A]", "A,P1"):
            with self.subTest(typed):
                self.assertIn("comece por `/pack [P1, P2]`", self.ask(typed))
        self.assertIn("comece por `/pack P1`", self.ask("B"))
        self.assertIn("P1, P2", self.ask("Z"))

    def test_a_whole_pipeline_never_begins_by_a_step_that_would_be_refused(self):
        """Found by the hostile review: with P1 underway, `/pack A` said to begin by it."""
        self.yes(self.ALL)
        self.state("F3", to="doing")
        for letter in "AB":
            said = self.ask(letter)
            self.assertIn("F3: já está sendo construída", said)
            self.assertNotIn("comece", said)

    def test_a_cut_with_its_forecast_lost_or_damaged_still_runs(self):
        self.yes(self.ALL)
        file = self.dir / ".claude/flow-packs/cuts.json"
        name, kept = next(iter(json.loads(file.read_text(encoding="utf-8")).items()))
        for wrong in (None, 3, [3], [{"id": "A", "steps": [["x"]]}], [{"id": "A", "steps": [[9]]}]):
            with self.subTest(wrong):
                file.write_text(json.dumps({name: {**{k: v for k, v in kept.items() if k != "pipelines"}, **({"pipelines": wrong} if wrong else {})}}), encoding="utf-8")
                said = self.ask("P1")
                self.assertEqual((said["run"], self.coming()), ("/feature [F3, F4] --delegate", "/pack P1"), "the first that is free")

        for text in ("", "{", "[3]", '{"o proximo": 3}', None):
            with self.subTest(text):
                file.write_text(text, encoding="utf-8") if text is not None else file.unlink()
                said = self.ask("P1")
                self.assertEqual((said["run"], said["split"]), ("/feature [F3, F4] --delegate", None), "the files are read again")
        self.assertEqual(self.ask("P1,P2")["run"], "/feature [F3, F4, F5] --delegate", "nobody read the files: one agent, in series")

    def test_a_pack_that_opens_agents_is_built_by_the_session(self):
        self.yes({**self.ALL, "F3": {"files": ["c.py"], "opens_agents": True}})
        self.assertEqual(self.ask("P1")["run"], "/feature F3 --dont-ask")
        for typed, flags in (("P1", ("--flags", "delegate")), ("P1,P2", ())):
            with self.subTest(typed):
                self.assertIn("abre agentes", self.ask(typed, *flags))

    def test_the_plan_says_that_a_feature_opens_agents_and_it_holds_with_no_forecast(self):
        """F254: `/pack` sent to one agent a pack whose work was to open several, since nobody had foreseen its files."""
        self.yes(self.ALL)
        (self.dir / ".claude/flow-packs/cuts.json").unlink()
        pack = lambda *flags: self.ask("P1", *flags)
        self.assertTrue(pack()["run"].endswith(" --delegate"), "a plan that says nothing stays as it is")
        path = self.dir / "docs/CHECKLIST.md"
        plan = path.read_text(encoding="utf-8")
        path.write_text(plan.replace("| F3 | the third | |", "| F3 | the third, which opens agents | |"), encoding="utf-8")
        self.assertTrue(pack()["run"].endswith(" --delegate"), "never guessed from the words of a feature")
        path.write_text(plan.replace("| F3 | the third | |", "| F3 | the third | 🤖 abre agentes |"), encoding="utf-8")
        self.assertRegex(pack()["run"], r"F3.* --dont-ask$")
        self.assertIn("abre agentes", pack("--flags", "delegate"))
        self.assertIn("abre agentes", self.ask("P1,P2"))
        path.write_text(plan.replace("| F3 | the third | | todo |", "| F3 | the third | 🤖 | dev |"), encoding="utf-8")
        self.assertNotIn("abre agentes", str(self.ask("P1")), "built, it holds nobody")

    def test_the_mark_of_the_plan_cuts_it_in_a_pack_by_itself(self):
        path = self.dir / "docs/CHECKLIST.md"
        path.write_text(path.read_text(encoding="utf-8").replace("| F3 | the third | |", "| F3 | the third | 🤖 |"), encoding="utf-8")
        self.assertEqual([c.get("opens_agents") for c in json.loads(self.run_flow("--pack", "new"))["candidates"]], [True, None, None])
        self.yes(touch(F3=["a.py"], F4=["a.py"], F5=["a.py"]))
        said = self.ask("P1")
        self.assertEqual((said["run"], said["split"]["F3"]), ("/feature F3 --dont-ask", {"files": ["a.py"], "opens_agents": True}))

    def test_a_pack_that_no_longer_holds_is_refused_with_the_reason(self):
        self.plan([("F6", "F3", "todo"), *((f"F{n}", "", "todo") for n in (7, 8, 9))])
        self.yes({**touch(F4=["a.py"], F5=["a.py"], F6=["b.py"], F7=["a.py"], F8=["c.py"], F9=["d.py"]),
                     "F3": {"files": ["e.py"], "opens_agents": True}})
        path = self.dir / "docs" / "CHECKLIST.md"
        rows = re.findall(r"^\| (P\d+) \| [^|]+ \| ([^|]+) \|", (self.dir / "docs/ROADMAP.md").read_text(encoding="utf-8"), re.M)
        where = {i: k for k, ids in rows for i in ids.split(", ")}
        self.assertNotEqual(where["F6"], where["F3"])
        said = self.ask(where["F6"])
        self.assertIn("F6: espera F3", said)
        self.assertIn(f"`/pack {where['F3']}`", said)
        plan = path.read_text()
        for name, new, reason in (("built", "dev", "já foi construído"), ("underway", "doing", "já está sendo construída")):
            with self.subTest(name):
                path.write_text(plan.replace("| F3 | the third | | todo |", f"| F3 | the third | | {new} |"))
                self.assertIn(reason, self.ask(where["F3"]))
                path.write_text(plan)

    def test_bare_it_lists_what_is_open_in_the_order_of_the_plan(self):
        said = json.loads(self.run_flow("--pack", "new"))
        self.assertEqual([c["id"] for c in said["candidates"]], ["F3", "F4", "F5"], "F2 is built")
        self.assertEqual(said["candidates"][0]["words"], "the third")

    def test_each_block_comes_with_its_command_and_git_sees_nothing(self):
        before = subprocess.run(["git", "status", "--porcelain", "-uall"], cwd=self.dir, capture_output=True).stdout
        self.assertIn("a.py", self.cut(self.ALL)[0]["why"])
        out = self.screen({**self.ALL, "one_writer": True})
        self.assertIn("`/pack P1` → `/pack P2`", out)
        self.assertEqual(subprocess.run(["git", "status", "--porcelain", "-uall"], cwd=self.dir, capture_output=True).stdout, before)

    def test_a_form_typed_chooses_the_pipeline_and_every_pack_is_shown_since_the_yes_writes_them_all(self):
        ends = lambda out, call: self.assertTrue(out.rstrip().endswith(f"depois, `{call}` constrói"), out)
        one = self.screen(self.ALL, "--flags", "delegate")
        self.assertIn("**Features:** F5", one)
        self.assertNotIn("Ao mesmo tempo", one)
        ends(one, "/pack P1")
        ends(self.screen(self.ALL, "--flags", "subagents"), "/pack [P1, P2]")
        alone = self.screen(touch(F3=["a.py"], F4=["a.py"], F5=["a.py"]), "--flags", "subagents")
        ends(alone, "/pack P1")
        self.assertIn("Nada pode rodar", alone)
        writer = self.screen({**self.ALL, "one_writer": True}, "--flags", "subagents")
        ends(writer, "/pack P1")
        self.assertIn("um escritor só", writer)
        self.assertIn("uma das duas", self.pack(self.ALL, "--flags", "delegate,subagents", ok=False))

    def test_an_answer_that_misses_a_feature_or_names_a_stranger_is_refused(self):
        self.assertIn("F5", self.pack(touch(F3=["a.py"], F4=["a.py"]), ok=False))
        self.assertIn("F99", self.pack({**self.ALL, **touch(F99=["a.py"])}, ok=False))
        for wrong in ("", "[]", "{", '{"F3": []}', '{"F3": {"files": []}}', '{"F3": {"files": "a.py"}}', '{"F3": {"files": [""]}}',
                      '{"F3": {"hold": ""}}', '{"F3": {"files": [3]}}'):
            with self.subTest(wrong):
                self.pack(wrong, ok=False)

    def test_an_absolute_path_is_the_file_of_the_project(self):
        """Found by the hostile review: a search tool gives the whole path, and the two features went apart."""
        for whole in (str(self.dir / "a.py"), (self.dir / "a.py").as_posix(), str(self.dir.resolve() / "a.py")):
            with self.subTest(whole):
                out = self.screen({**touch(F3=[whole], F4=["a.py"], F5=["b.py"]), "one_writer": True})
                self.assertIn("F3 → F4", out)
                self.assertNotIn(self.dir.name, out, "shown by its path in the project")

    def test_a_path_through_a_link_to_the_project_is_the_file_of_the_project(self):
        """F244: the same folder by another name (a link, the short name of Windows), typed in the path."""
        away = tempfile.TemporaryDirectory()
        self.addCleanup(away.cleanup)
        link = Path(away.name) / "linked"
        test_canon.link_folder(link, self.dir.resolve())
        self.addCleanup(os.rmdir if os.name == "nt" else os.unlink, link)  # the link only, before the folder goes
        self.assertIn("F3 → F4", self.screen(touch(F3=[str(link / "a.py")], F4=["a.py"], F5=["b.py"])))
        for typed, path in ((link / "a.py", "a.py"), (link / "src" / ".." / "a.py", "a.py"), (link / "src/*.py", "src/*.py"), (link, ".")):
            with self.subTest(typed):
                self.assertEqual(blocks._inside(str(typed), self.dir), path)

    def test_a_file_outside_the_project_keeps_its_whole_path(self):
        for typed in (self.dir.parent / "a.py", Path(f"{self.dir}-other") / "a.py"):
            with self.subTest(typed):
                self.assertEqual(blocks._inside(str(typed), self.dir), typed.as_posix())

    def test_a_hold_with_no_question_holds_nothing_and_the_same_id_twice_is_refused(self):
        self.assertIn("F3 → F4", self.screen({**self.ALL, "F3": {"files": ["a.py"], "hold": " "}}))
        self.pack({**self.ALL, "F3": {"files": ["a.py"], "hold": True}}, ok=False)
        self.assertIn("F3", self.pack('{"F3": {"files": ["a.py"]}, "F3": {"files": ["b.py"]}, "F4": {"files": ["a.py"]}, "F5": {"files": ["b.py"]}}', ok=False))

    def test_what_waits_for_the_author_is_shown_with_the_question_and_out_of_the_commands(self):
        out = self.screen({"F3": {"hold": "qual formato?"}, **touch(F4=["a.py"], F5=["b.py"])})
        self.assertIn("qual formato?", out)
        self.assertNotRegex(out, r"Features:.*F3")
        self.assertIn("Nada pronto", self.pack({i: {"hold": "?"} for i in ("F3", "F4", "F5")}))

    def test_what_another_session_is_building_is_out_and_so_is_what_depends_on_it(self):
        path = self.dir / "docs" / "CHECKLIST.md"
        path.write_text(path.read_text().replace("| F3 | the third | | todo | |", "| F3 | the third | | doing | |\n| F4 | the fourth | F3 | todo | |"))
        said = {c["id"]: c for c in json.loads(self.run_flow("--pack", "new"))["candidates"]}
        self.assertTrue(said["F3"]["held"])
        self.assertIn("F3", said["F4"]["held"])
        out = self.screen(touch(F5=["b.py"]))
        self.assertIn("**Features:** F5", out)
        self.assertNotRegex(out, r"Features:.*F[34]")


    def plan(self, rows):
        road, check = self.dir / "docs" / "ROADMAP.md", self.dir / "docs" / "CHECKLIST.md"
        road.write_text(road.read_text(encoding="utf-8") + "".join(f"| {i} | item {i} | |\n" for i, _, _ in rows), encoding="utf-8")
        check.write_text(check.read_text(encoding="utf-8") + "".join(f"| {i} | item {i} | {deps} | {state} | |\n" for i, deps, state in rows), encoding="utf-8")

    def test_a_block_of_one_that_comes_after_another_says_which_one_ties_it(self):
        self.plan([("F6", "", "todo"), ("F7", "", "todo")])
        row = self.cut(touch(**{f"F{n}": ["a.py"] for n in range(3, 8)}))[1]["why"]
        self.assertNotIn("não divide nada", row)
        self.assertIn("ligado ao P1", row)

    def test_what_is_held_takes_no_place_among_the_next_twelve(self):
        self.plan([("F10", "", "doing"), *((f"F{n}", "F10", "todo") for n in range(11, 30)), ("F30", "", "todo")])
        said = json.loads(self.run_flow("--pack", "new"))["candidates"]
        self.assertIn("F30", [c["id"] for c in said if not c["held"]])
        out = self.screen(touch(**{c["id"]: ["a.py"] for c in said if not c["held"]}))
        self.assertLessEqual(out.count("⏸️"), 7)
        self.assertIn("mais 14", out)


class VilaTest(unittest.TestCase):
    def test_in_the_vila_what_waits_for_another_project_is_held(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            test_example.build_vila(root)
            said = {c["id"]: c for c in json.loads(test_example.run(root, "app", ["--pack", "new"]))["candidates"]}
            refused = test_example.run(root, "app", ["--pack", "P4"])
        self.assertTrue(said["T2"]["held"], "underway")
        self.assertNotIn("F7", said, "an open release took it")
        self.assertIn("F7: espera R2 (lib)", refused)


class SkillTest(unittest.TestCase):
    def test_the_skill_reads_the_code_lets_the_script_cut_and_builds_nothing(self):
        text = " ".join((SKILLS / "pack" / "SKILL.md").read_text(encoding="utf-8").split())
        for said in ("--pack -", "builds nothing", "is the yes", "\"recommend\"", "`test`", "`FLOW --pack yes`", "`--delegate`", "`--subagents`", "one test by hand",
                     "one writer", "one_writer", "opens_agents", "`name`", "`end`"):
            self.assertIn(said, text)


if __name__ == "__main__":
    unittest.main()
