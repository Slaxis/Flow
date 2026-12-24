"""skills/flow/scripts/lang.py (T80, F47): the words Flow prints live in one file per language, with the same keys."""
import ast
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "flow" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import lang  # noqa: E402
from plan import Project  # noqa: E402

BLANK = re.compile(r"\{(\w+)\}")
PORTUGUESE = re.compile(r"[áàâãéêíóôõúç]|\b(não|você|está|são|ainda|feitas|nenhum|nenhuma|projeto|pedido|trilha|ponteiro)\b", re.I)


def project(folder: Path, cfg: dict, checklist: str | None = None) -> Project:
    (folder / ".claude").mkdir(parents=True, exist_ok=True)
    (folder / "docs").mkdir(exist_ok=True)
    path = folder / ".claude" / "flow.json"
    path.write_text(json.dumps({"title": "T", "ids": "F", **cfg}), encoding="utf-8")
    if checklist is not None:
        (folder / "docs" / "CHECKLIST.md").write_text(checklist, encoding="utf-8")
    return Project(folder, path)


class LanguagesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.addCleanup(lang.use, None)

    def test_flow_prints_in_english_and_in_portuguese(self):
        self.assertEqual(lang.languages(), ["en", "pt"])
        self.assertEqual(lang.FALLBACK, "en", "English is what a project with no language and no plan gets")

    def test_every_language_has_the_same_keys_and_each_text_the_same_blanks(self):
        en = lang.read("en")
        for code in lang.languages():
            other = lang.read(code)
            self.assertTrue(other.get("name"), f"{code}: the name of the language, as its speakers write it")
            for group in ("texts", "headers", "fates", "kinds", "remedies"):
                self.assertEqual(sorted(other[group]), sorted(en[group]), f"{code}: the keys of {group}")
            for key, text in en["texts"].items():
                if key == "config.flags_object":  # its braces are an example of JSON, not blanks
                    continue
                self.assertEqual(sorted(set(BLANK.findall(other["texts"][key]))), sorted(set(BLANK.findall(text))),
                                 f"{code}: the blanks of {key}")
            for key in other["texts"]:
                if key.endswith(".one"):
                    self.assertIn(key[:-4], other["texts"], f"{code}: {key} is the form of one of a text that exists")

    def test_every_text_the_scripts_ask_for_is_in_the_files(self):
        asked = set()
        for path in SCRIPTS.glob("*.py"):
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "T" and node.args \
                        and isinstance(node.args[0], ast.Constant):
                    asked.add(node.args[0].value)
        texts = lang.read("en")["texts"]
        self.assertGreater(len(asked), 150)
        self.assertEqual(sorted(k for k in asked if k not in texts), [], "a text asked for that no file has")

    def test_no_text_for_the_author_lives_in_the_scripts(self):
        """T80: the scripts hold no text of a language: what the author reads comes from the files, by its key."""
        found = []
        for path in sorted(SCRIPTS.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            docs = {id(n.body[0].value) for n in ast.walk(tree)
                    if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body
                    and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
            found += [f"{path.name}:{n.lineno}: {n.value[:60]}" for n in ast.walk(tree)
                      if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs
                      and PORTUGUESE.search(n.value)]
        self.assertEqual(found, [])

    def test_the_english_file_is_in_english_and_the_portuguese_one_is_not_a_copy(self):
        en, pt = lang.read("en"), lang.read("pt")
        self.assertEqual([k for k, v in en["texts"].items() if PORTUGUESE.search(v)], [])
        same = [k for k, v in en["texts"].items() if pt["texts"][k] == v and re.search(r"[a-z]{4}", v)]
        self.assertLess(len(same), 12, f"texts that say the same in both: {same}")

    def test_a_text_comes_in_the_language_in_use_with_its_blanks_and_its_form_of_one(self):
        lang.use("en")
        self.assertEqual(lang.T("track.left", n=3), "3 left up to it")
        self.assertEqual(lang.T("quality.triages", n=1), "1 triage")
        self.assertEqual(lang.T("quality.triages", n=2), "2 triages")
        lang.use("pt")
        self.assertEqual(lang.T("quality.triages", n=1), "1 triagem")
        self.assertEqual(lang.T("chip.debt"), "⚠️ dívida")
        self.assertEqual(lang.use("xx"), "en", "a language with no file falls back to English")
        self.assertEqual(lang.T("chip.debt"), "⚠️ debt")

    def test_a_name_typed_in_any_language_is_read(self):
        for typed, key in (("aprovou", "approved"), ("approved", "approved"), ("já estava", "planned"),
                           ("Already planned", "planned"), ("entrou", "added"), ("added", "added")):
            self.assertEqual(lang.key_of("fates", typed), key, typed)
        self.assertEqual(lang.key_of("kinds", "correção"), "correction")
        self.assertEqual(lang.key_of("remedies", "apagar"), "prune")
        self.assertIsNone(lang.key_of("fates", "nothing of the kind"))
        self.assertEqual(lang.names("headers", "state"), ("State", "Estado"))

    def test_a_project_says_its_language_and_one_that_says_none_follows_its_plan(self):
        pt = "| Id | Feature | Depende de | Estado | Prova |\n|---|---|---|---|---|\n| F1 | one | | todo | |\n"
        en = "| Id | Feature | Depends on | State | Proof |\n|---|---|---|---|---|\n| F1 | one | | todo | |\n"
        self.assertEqual(project(self.dir / "a", {"language": "en"}, pt).language, "en", "what flow.json says wins")
        self.assertEqual(project(self.dir / "b", {}, pt).language, "pt", "a plan written in Portuguese")
        self.assertEqual(project(self.dir / "c", {}, en).language, "en")
        self.assertEqual(project(self.dir / "d", {}).language, "en", "no plan to tell it by: English")
        self.assertEqual(project(self.dir / "e", {"language": "klingon"}, pt).language, "pt",
                         "a language with no file is as none: the plan tells")


if __name__ == "__main__":
    unittest.main()
