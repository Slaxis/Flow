"""F213: `/pack` cuts the next features into blocks: what waits for each other or touches the same files goes together."""
import json
import random
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_example  # noqa: E402
import test_flow  # noqa: E402

SKILLS = test_flow.SCRIPT.parents[2]
sys.path.insert(0, str(test_flow.SCRIPT.parent))
import blocks  # noqa: E402
import packview  # noqa: E402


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
            found = [{**b, "icon": "🎵", "name": f"bloco {b['n']} " + "x" * rnd.randint(0, 28)} for b in blocks.cut(ids, deps, touches, {})[0]]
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
                    self.assertEqual((len(b["ids"]), "--" in packview.order([b])), (1, False))

    def test_the_full_arrow_is_a_need_and_the_dashed_one_only_a_file(self):
        found, _ = blocks.cut(["F1", "F2", "F3"], {"F1": set(), "F2": {"F1"}, "F3": set()},
                              {"F1": {"files": ["a"], "alone": True}, "F2": {"files": ["b"], "alone": True}, "F3": {"files": ["b"]}}, {})
        self.assertEqual(packview.graph([{**b, "icon": "🎵", "name": b["ids"][0]} for b in found]), ["🎵 F1 ──► 🎵 F2 ┄┄► 🎵 F3"])

    def before(self, pairs, n):
        out = {}
        for k in range(1, n + 1):
            mine = {a for a, b in pairs if b == k}
            out[k] = mine.union(*(out[a] for a in mine))
        return out


class PackTest(unittest.TestCase):
    setUp, tearDown, run_flow = test_flow.FlowTest.setUp, test_flow.FlowTest.tearDown, test_flow.FlowTest.run_flow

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
                 "end": "o fim de " + b["ids"][0]} for b in json.loads(first)["blocks"]]
        return self.pack({**touches, "blocks": told}, *flags)

    def test_a_block_is_told_by_its_name_its_order_what_it_waits_for_and_where_it_ends(self):
        self.plan([("F6", "F3", "todo"), ("F7", "", "todo"), ("F8", "", "todo")])
        out = self.screen(touch(**{f"F{n}": ["a.py"] for n in range(3, 9)})).replace("\r", "")
        story = out.split("**🎵 Nome de F7**")[1].split("\n\n")[0]
        for said in ("2 features", "**O que é:** o que é F7", "**Ordem:** a ordem dela · espera 🎵 Nome de F3", "**No fim:** o fim de F7"):
            self.assertIn(said, story)
        self.assertIn("não espera nada", out)
        before = out.split("**Para copiar")[0].replace("Nome de F", "").replace("é F", "").replace("fim de F", "")
        self.assertNotRegex(before, r"\bF\d|a\.py", "the ids and the files stay out of the story")

    def test_the_graph_and_the_strategies_that_fit_with_one_recommended(self):
        self.plan([("F6", "F3", "todo"), ("F7", "", "todo"), ("F8", "", "todo"), ("F9", "", "todo")])
        apart = touch(F3=["a.py"], F4=["a.py"], F5=["b.py"], F6=["a.py"], F7=["a.py"], F8=["a.py"], F9=["c.py"])
        out = self.screen(apart).replace("\r", "")
        self.assertIn("🎵 Nome de F3 ┄┄► 🎵 Nome de F8\n🎵 Nome de F5   (livre)\n", out, "the same file is not a dependency")
        rows = [l for l in out.splitlines() if l.startswith("| ") and "---" not in l][1:]
        self.assertEqual([r.split(" | ")[0] for r in rows], ["| **Sob medida** ✅", "| Subagents", "| Delegate"])
        self.assertEqual([r.split(" | ")[-1] for r in rows], ["2 |", "1 |", "4 |"])
        self.assertIn("`/feature [F3, F4, F6, F7, F5, F9] --subagents`", out)
        self.assertIn("2. 🎵 Nome de F8: `/feature F8 --delegate`", out)
        self.assertIn("- Subagents: `/feature [F3, F4, F6, F7, F5, F9] --subagents`", out, "every strategy has its commands")
        self.assertIn("- Delegate: `/feature [F3, F4, F6, F7] --delegate` → `/feature F5 --delegate` → `/feature F8 --delegate`", out)
        writer = self.screen({**apart, "one_writer": True})
        self.assertNotIn("/feature [F3, F4, F6, F7, F5", writer)
        self.assertIn("um escritor só", writer)

    def test_a_feature_that_opens_agents_is_a_block_by_itself_built_by_the_session(self):
        """Seen in the test of 0.20.12: a smoke test of agents went in a `--delegate`, and an agent opens none."""
        out = self.screen({**self.ALL, "F3": {"files": ["a.py"], "opens_agents": True}})
        self.assertIn("`/feature F3`", out)
        self.assertNotRegex(out, r"/feature \[[^`]*F3")
        self.pack({**self.ALL, "F3": {"files": ["a.py"], "opens_agents": "yes"}}, ok=False)
        self.pack({**self.ALL, "one_writer": "yes"}, ok=False)

    def test_what_does_not_wait_is_never_said_to_wait(self):
        """Found by the hostile review: with one block for agents and one for the session, both free, it said each waits."""
        out = self.screen({**self.ALL, "F3": {"files": ["c.py"], "opens_agents": True}, "F4": {"files": ["b.py"]}})
        self.assertIn("Nada pode rodar", out)
        self.assertNotIn("espera o anterior", out)

    def test_with_everything_free_nothing_is_left_for_another_pack(self):
        out = self.screen(self.ALL)
        self.assertIn("| **Subagents** ✅", out)
        self.assertNotIn("O resto", out)

    def test_every_command_it_prints_is_one_feature_takes(self):
        for flags in ((), ("--flags", "delegate"), ("--flags", "subagents")):
            for asked in re.findall(r"`(/feature [^`]+)`", self.screen(self.ALL, *flags)):
                with self.subTest(asked):
                    self.assertRegex(asked, r"^/feature (F\d+|\[F\d+(, F\d+)+\])( --(delegate|subagents))?$")
                    self.run_flow("--config", *(["--flags", asked.split("--")[1]] if "--" in asked else []))

    def test_a_block_with_no_story_is_refused_and_so_is_a_name_that_names_two(self):
        cut = [{**b, "icon": "🎵", "name": f"n{k}", "what": "w", "first": "f", "end": "e"} for k, b in enumerate(self.cut(self.ALL))]
        self.assertIn("n0", self.pack({**self.ALL, "blocks": cut}))
        for field in ("icon", "name", "what", "first", "end"):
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

    def test_bare_it_lists_what_is_open_in_the_order_of_the_plan(self):
        said = json.loads(self.run_flow("--pack"))
        self.assertEqual([c["id"] for c in said["candidates"]], ["F3", "F4", "F5"], "F2 is built")
        self.assertEqual(said["candidates"][0]["words"], "the third")

    def test_each_block_comes_with_its_command_and_nothing_is_written(self):
        before = subprocess.run(["git", "status", "--porcelain", "-uall"], cwd=self.dir, capture_output=True).stdout
        self.assertIn("a.py", self.cut(self.ALL)[0]["why"])
        out = self.screen({**self.ALL, "one_writer": True})
        self.assertIn("`/feature [F3, F4] --delegate`", out)
        self.assertIn("`/feature F5 --delegate`", out)
        self.assertEqual(subprocess.run(["git", "status", "--porcelain", "-uall"], cwd=self.dir, capture_output=True).stdout, before)

    def test_delegate_gives_one_block_and_subagents_the_ones_that_run_at_once(self):
        one = self.screen(self.ALL, "--flags", "delegate")
        self.assertNotIn("F5", one)
        self.assertNotIn("--subagents", one)
        many = self.screen(self.ALL, "--flags", "subagents")
        self.assertIn("`/feature [F3, F4, F5] --subagents`", many)
        self.assertNotIn("--delegate", many)
        alone = self.screen(touch(F3=["a.py"], F4=["a.py"], F5=["a.py"]), "--flags", "subagents")
        self.assertIn("`/feature [F3, F4, F5] --delegate`", alone, "nothing runs at once: in series")
        self.assertIn("Nada pode rodar", alone)
        writer = self.screen({**self.ALL, "one_writer": True}, "--flags", "subagents")
        self.assertIn("`/feature [F3, F4] --delegate`", writer)
        self.assertIn("um escritor só", writer)
        self.assertNotIn("--subagents", alone)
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
                self.assertIn("`/feature [F3, F4] --delegate`", out)
                self.assertNotIn(self.dir.name, out, "shown by its path in the project")

    def test_a_hold_with_no_question_holds_nothing_and_the_same_id_twice_is_refused(self):
        self.assertIn("[F3, F4, F5]", self.screen({**self.ALL, "F3": {"files": ["a.py"], "hold": " "}}))
        self.pack({**self.ALL, "F3": {"files": ["a.py"], "hold": True}}, ok=False)
        self.assertIn("F3", self.pack('{"F3": {"files": ["a.py"]}, "F3": {"files": ["b.py"]}, "F4": {"files": ["a.py"]}, "F5": {"files": ["b.py"]}}', ok=False))

    def test_what_waits_for_the_author_is_shown_with_the_question_and_out_of_the_commands(self):
        out = self.screen({"F3": {"hold": "qual formato?"}, **touch(F4=["a.py"], F5=["b.py"])})
        self.assertIn("qual formato?", out)
        self.assertNotRegex(out, r"/feature[^`]*F3")
        self.assertIn("Nada pronto", self.pack({i: {"hold": "?"} for i in ("F3", "F4", "F5")}))

    def test_what_another_session_is_building_is_out_and_so_is_what_depends_on_it(self):
        path = self.dir / "docs" / "CHECKLIST.md"
        path.write_text(path.read_text().replace("| F3 | the third | | todo | |", "| F3 | the third | | doing | |\n| F4 | the fourth | F3 | todo | |"))
        said = {c["id"]: c for c in json.loads(self.run_flow("--pack"))["candidates"]}
        self.assertTrue(said["F3"]["held"])
        self.assertIn("F3", said["F4"]["held"])
        out = self.screen(touch(F5=["b.py"]))
        self.assertIn("`/feature F5 --delegate`", out)
        self.assertNotRegex(out, r"/feature[^`]*F[34]")


    def plan(self, rows):
        road, check = self.dir / "docs" / "ROADMAP.md", self.dir / "docs" / "CHECKLIST.md"
        road.write_text(road.read_text() + "".join(f"| {i} | item {i} | |\n" for i, _, _ in rows))
        check.write_text(check.read_text() + "".join(f"| {i} | item {i} | {deps} | {state} | |\n" for i, deps, state in rows))

    def test_a_block_of_one_that_comes_after_another_says_which_one_ties_it(self):
        self.plan([("F6", "", "todo"), ("F7", "", "todo")])
        row = self.cut(touch(**{f"F{n}": ["a.py"] for n in range(3, 8)}))[1]["why"]
        self.assertNotIn("não divide nada", row)
        self.assertIn("ligada ao bloco 1", row)

    def test_what_is_held_takes_no_place_among_the_next_twelve(self):
        self.plan([("F10", "", "doing"), *((f"F{n}", "F10", "todo") for n in range(11, 30)), ("F30", "", "todo")])
        said = json.loads(self.run_flow("--pack"))["candidates"]
        self.assertIn("F30", [c["id"] for c in said if not c["held"]])
        out = self.screen(touch(**{c["id"]: ["a.py"] for c in said if not c["held"]}))
        self.assertLessEqual(out.count("⏸️"), 7)
        self.assertIn("mais 14", out)


class VilaTest(unittest.TestCase):
    def test_in_the_vila_what_waits_for_another_project_is_held(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            test_example.build_vila(root)
            said = {c["id"]: c for c in json.loads(test_example.run(root, "app", ["--pack"]))["candidates"]}
        self.assertIn("R2", said["F7"]["held"])
        self.assertTrue(said["T2"]["held"], "underway")


class SkillTest(unittest.TestCase):
    def test_the_skill_reads_the_code_lets_the_script_cut_and_builds_nothing(self):
        text = " ".join((SKILLS / "pack" / "SKILL.md").read_text(encoding="utf-8").split())
        for said in ("--pack -", "never runs the command", "written nowhere", "`--delegate`", "`--subagents`", "one test by hand",
                     "one writer", "one_writer", "opens_agents", "`name`", "`end`"):
            self.assertIn(said, text)


if __name__ == "__main__":
    unittest.main()
