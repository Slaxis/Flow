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

    def test_the_bare_call_offers_and_opens_no_agent(self):
        skill = (SKILLS / "hostile" / "SKILL.md").read_text(encoding="utf-8")
        bare = " ".join(skill[skill.index("## 0. Bare"):skill.index("## 1. Choose")].split())
        for rule in ("offer 5 attacks and stop", "No agent is opened before the author chooses",
                     "at most 3 at the same time", "the brief of section 2 stays without it"):
            self.assertIn(rule, bare)
        self.assertIn("--log", skill[skill.index("## 3."):skill.index("## 4.")], "a round not recorded is offered again")


if __name__ == "__main__":
    unittest.main()
