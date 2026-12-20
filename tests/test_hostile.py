"""What bare /hostile reads before it offers its five attacks (F60)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parent.parent / "skills"
TARGETS = SKILLS / "hostile" / "scripts" / "targets.py"


class TargetsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.git("init", "-q")
        for k, v in (("user.name", "t"), ("user.email", "t@t"), ("core.autocrlf", "false")):
            self.git("config", k, v)
        self.write(".claude/flow.json", json.dumps({"title": "Loja", "core": ["src/caixa.py"]}))
        for name, lines in (("caixa", 5), ("pedido", 40), ("frete", 40)):
            self.write(f"src/{name}.py", "".join(f"def {name}_{n}():\n    return {n}\n" for n in range(lines)))
        self.write("tests/test_pedido.py", "from pedido import pedido_1\n\ndef test_a():\n    assert pedido_1() == 1\n")
        self.commit()

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.dir), *args], check=True, capture_output=True, text=True).stdout

    def write(self, rel, text):
        path = self.dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "x")

    def call(self, *args):
        return subprocess.run([sys.executable, str(TARGETS), *args], cwd=self.dir, capture_output=True, encoding="utf-8")

    def offered(self):
        out = self.call()
        self.assertEqual(out.returncode, 0, out.stderr)
        return {r["file"]: r for r in json.loads(out.stdout)}

    def test_the_core_comes_first_then_the_risk_and_a_file_no_test_reaches_counts_double(self):
        rows = self.offered()
        self.assertEqual(list(rows), ["src/caixa.py", "src/frete.py", "src/pedido.py"], "tests are not a target")
        self.assertTrue(rows["src/pedido.py"]["tested"])
        self.assertFalse(rows["src/frete.py"]["tested"])

    def test_an_attack_is_remembered_with_what_changed_in_the_file_since(self):
        self.assertEqual(self.offered()["src/pedido.py"]["attacked"], [])
        self.assertEqual(self.call("--log", "src/pedido.py,src/frete.py", "--angle", "promise",
                                   "--found", "bugs=1,tokens=90000").returncode, 0)
        self.assertEqual(self.offered()["src/caixa.py"]["attacked"], [])
        seen = self.offered()["src/pedido.py"]["attacked"]
        self.assertEqual([(a["angle"], a["bugs"], a["lines_changed_since"]) for a in seen], [("promise", 1, 0)])
        self.write("src/pedido.py", (self.dir / "src/pedido.py").read_text(encoding="utf-8") + "\nX = 1\n")
        self.commit()
        rows = self.offered()
        self.assertEqual(rows["src/pedido.py"]["attacked"][0]["lines_changed_since"], 2)
        self.assertEqual(rows["src/frete.py"]["attacked"][0]["lines_changed_since"], 0)

    def test_a_name_with_brackets_is_a_name_and_not_a_pattern(self):
        # found by the hostile review of F60: git read app/[slug]/page.py as app/s/page.py too
        for folder in ("[slug]", "s"):
            self.write(f"app/{folder}/page.py", "X = 1\n")
        self.commit()
        self.call("--log", "app/[slug]/page.py", "--angle", "promise")
        self.write("app/s/page.py", "X = 2\n")
        self.commit()
        self.assertEqual(self.offered()["app/[slug]/page.py"]["attacked"][0]["lines_changed_since"], 0)

    def test_a_file_is_remembered_however_its_path_was_typed(self):
        # found by the hostile review of F60: ./src/x.py was recorded, and never matched src/x.py
        for typed in ("./src/pedido.py", "src\\pedido.py"):
            self.assertEqual(self.call("--log", typed, "--angle", "promise").returncode, 0)
        self.assertEqual(len(self.offered()["src/pedido.py"]["attacked"]), 2)

    def test_the_record_stays_out_of_the_projects_git(self):
        self.call("--log", "src/pedido.py", "--angle", "promise")
        self.assertTrue((self.dir / ".flow/hostile/log.jsonl").is_file())
        self.assertEqual(self.git("status", "--short"), "")

    def test_a_record_that_makes_no_sense_is_refused_and_writes_nothing(self):
        for args in (("--log", "src/nada.py", "--angle", "promise"), ("--log", "src/pedido.py"),
                     ("--log", "src", "--angle", "promise"), ("--log", ",", "--angle", "promise"),
                     ("--log", "src/pedido.py", "--angle", "promise", "--commit", "nada"),
                     ("--log", "src/pedido.py", "--angle", "promise", "--found", "achados=1")):
            out = self.call(*args)
            self.assertNotEqual(out.returncode, 0, args)
            self.assertIn("nothing written", out.stderr)
        self.assertFalse((self.dir / ".flow").exists())

    def plan(self, **states):
        rows = {"F1": ("found by the hostile review of F9: in `src/pedido.py`, an empty order is paid", "red test"),
                "F2": ("O troco sai negativo (revisão hostil, 2026-12-20)", ""),
                "F3": ("the freight is drawn twice", "`.flow/hostile/2026-12-20/test_frete.py`"),
                "F4": ("no hostile customer in the queue", "")}
        self.write("docs/ROADMAP.md", "| Id | Item | Release |\n|---|---|---|\n"
                   + "".join(f"| {i} | {what} | |\n" for i, (what, _) in rows.items()))
        self.write("docs/CHECKLIST.md", "| Id | Feature | Estado | Prova |\n|---|---|---|---|\n"
                   + "".join(f"| {i} | x | {states.get(i, 'todo')} | {proof} |\n" for i, (_, proof) in rows.items()))

    def known(self, files):
        out = self.call("--known", files)
        self.assertEqual(out.returncode, 0, out.stderr)
        return json.loads(out.stdout)

    def test_what_the_review_found_is_known_until_its_item_is_fixed(self):
        # F88: "os itens já foram colocados no roadmap mas se ainda não estão prontos, continuam la"
        self.plan()
        items = self.known("src/pedido.py")["items"]
        self.assertEqual([i["id"] for i in items], ["F1", "F2", "F3"], "by its words or by its red test, and no other item")
        self.assertEqual([i["names_file"] for i in items], [True, False, False])
        self.assertIn("an empty order is paid", items[0]["what"])
        self.plan(F1="built", F2="dev", F3="done")
        self.assertEqual([i["id"] for i in self.known("src/pedido.py")["items"]], ["F1"], "built is not in dev yet")

    def test_the_item_that_names_the_file_comes_first(self):
        self.plan()
        self.assertEqual([i["id"] for i in self.known("src/frete.py")["items"]], ["F1", "F2", "F3"])
        self.write("docs/ROADMAP.md", (self.dir / "docs/ROADMAP.md").read_text(encoding="utf-8")
                   + "| F5 | hostile review: `src/frete.py` charges Sunday | |\n")
        self.assertEqual(self.known("./src/frete.py")["items"][0]["id"], "F5")

    def test_a_file_of_the_same_name_in_another_folder_is_not_the_one_named(self):
        # found by the hostile review of F88
        for folder in ("admin", "loja", "[slug]"):
            self.write(f"src/{folder}/views.py", "X = 1\n")
        rows = {"F1": "`src/admin/views.py` shows every order", "F2": "in loja/views.py:12, a price of zero",
                "F3": "the price of views.py.", "F4": "`src\\loja\\views.py` again", "F5": "loja/views.py.map is empty",
                "F6": "`src/[slug]/views.py`"}
        self.write("docs/ROADMAP.md", "| Id | Item | Release |\n|---|---|---|\n"
                   + "".join(f"| {i} | hostile review: {what} | |\n" for i, what in rows.items()))
        named = lambda f: [i["id"] for i in self.known(f)["items"] if i["names_file"]]
        self.assertEqual(named("src/loja/views.py"), ["F2", "F3", "F4"])
        self.assertEqual(named("src/[slug]/views.py"), ["F3", "F6"])

    def test_a_question_already_asked_and_an_angle_already_spent_are_known(self):
        self.call("--log", "src/pedido.py", "--angle", "promise", "--question", "paid twice, or refused?",
                  "--question", "há um teto?", "--found", "known=2,questions=2")
        self.call("--log", "src/pedido.py,src/frete.py", "--angle", "stale", "--question", "há um teto?")
        seen = self.known("src/pedido.py")
        self.assertEqual(seen["asked"], ["paid twice, or refused?", "há um teto?"])
        self.assertEqual([a["angle"] for a in seen["angles"]["src/pedido.py"]], ["promise", "stale"])
        self.assertEqual(self.known("src/frete.py")["asked"], ["há um teto?"])
        nothing = self.known("src/caixa.py")
        self.assertEqual((nothing["items"], nothing["asked"], nothing["angles"]), ([], [], {"src/caixa.py": []}))

    def test_the_whole_path_of_a_file_is_the_same_file(self):
        # found by the hostile review of F88: it said nothing was known
        self.call("--log", "src/pedido.py", "--angle", "promise", "--question", "paid twice?")
        self.assertEqual(self.known(str(self.dir / "src" / "pedido.py"))["asked"], ["paid twice?"])
        with tempfile.NamedTemporaryFile(suffix=".py") as outside:
            self.assertIn("no such file", self.call("--known", outside.name).stderr)

    def test_a_file_that_does_not_exist_is_refused_and_not_said_to_have_nothing_known(self):
        self.assertIn("no such file", self.call("--known", "src/nada.py").stderr)

    def test_the_bare_call_offers_and_opens_no_agent(self):
        skill = (SKILLS / "hostile" / "SKILL.md").read_text(encoding="utf-8")
        bare = " ".join(skill[skill.index("## 0. Bare"):skill.index("## 1. Choose")].split())
        for rule in ("offer 5 attacks and stop", "No agent is opened before the author chooses",
                     "at most 3 at the same time", "the brief of section 2 stays without it"):
            self.assertIn(rule, bare)
        self.assertIn("--log", skill[skill.index("## 3."):skill.index("## 4.")], "a round not recorded is offered again")


if __name__ == "__main__":
    unittest.main()
