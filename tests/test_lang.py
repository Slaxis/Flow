"""skills/flow/scripts/sources/lang.py (T80, F47): the words Flow prints live in one file per language, with the same keys."""
import ast
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "flow" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from sources import lang  # noqa: E402
from project.project import Project  # noqa: E402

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
        for path in SCRIPTS.rglob("*.py"):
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
        for path in sorted(SCRIPTS.rglob("*.py")):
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

    def test_who_wants_only_the_result_gets_its_own_form_of_a_text_for_any_number(self):
        lang.use("en", result=True)
        self.assertEqual([lang.T("auto.compose_dev", n=n) for n in (1, 2)], ["puts together the version for you to try"] * 2)
        self.assertEqual((lang.state_word("dev"), lang.T("track.left", n=3)), ("for you to try", "3 left up to it"))
        lang.use("en")
        self.assertEqual((lang.state_word("dev"), lang.T("auto.compose_dev", n=2)), ("dev", "composes the release with the 2 in dev"))
        for code in lang.languages():
            texts = lang.read(code)["texts"]
            self.assertEqual([k for k in texts if k.endswith(".result") and not k.startswith("state.") and k.removesuffix(".result") not in texts], [])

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


PLAN_PT = "| Id | Feature | Depende de | Estado | Prova |\n|---|---|---|---|---|\n| F1 | one | | todo | |\n"
FLOW = SCRIPTS / "flow.py"


class LanguageOfAProjectTest(unittest.TestCase):
    """F47: "vale um `/flow config --language <language_id>`". The language is of the project, kept in its flow.json."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name) / "p"
        project(self.dir, {}, PLAN_PT)
        self.cfg = self.dir / ".claude" / "flow.json"

    def flow(self, *args, cwd=None):
        return subprocess.run([sys.executable, str(FLOW), *args], cwd=cwd or self.dir, capture_output=True, text=True,
                              encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))

    def test_config_language_keeps_it_and_the_same_call_already_prints_in_it(self):
        before = self.flow("--config").stdout
        self.assertIn("| idioma | Português (`pt`) | o idioma em que o plano está escrito |", before)
        out = self.flow("--config", "--language", "en").stdout
        self.assertEqual(json.loads(self.cfg.read_text(encoding="utf-8"))["language"], "en")
        self.assertIn("| language | English (`en`) | kept in the project |", out)
        self.assertIn("| Flag | Now | From |", out)
        self.assertIn("features planned", self.flow().stdout, "every command after it")
        self.assertIn("features planejadas", self.flow("--config", "--language", "pt").stdout and self.flow().stdout)

    def test_the_language_is_written_beside_a_flag_typed_in_the_same_call(self):
        out = self.flow("--config", "--language", "en", "--no-tips").stdout
        kept = json.loads(self.cfg.read_text(encoding="utf-8"))
        self.assertEqual((kept["language"], kept["flags"]), ("en", {"tips": False}))
        self.assertIn("| `--tips` | — off | kept in the project |", out)
        self.assertEqual(json.loads(self.flow("--config", "--json").stdout)["language"], "en")

    def test_a_language_flow_has_no_file_for_is_refused_by_name_and_nothing_is_written(self):
        was = self.cfg.read_bytes()
        refused = self.flow("--config", "--language", "klingon", "--no-tips")
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn('`language: "klingon"` não é um idioma que o Flow imprime (en, pt)', refused.stderr)
        self.assertIn("nada foi gravado", refused.stderr)
        self.assertEqual(self.cfg.read_bytes(), was, "not the flag typed beside it either")

    def test_a_wrong_language_left_in_flow_json_is_a_red_warning_and_the_plan_tells_the_language(self):
        project(self.dir, {"language": "klingon"}, PLAN_PT)
        out = self.flow().stdout
        self.assertIn('- 🔴 `language: "klingon"` não é um idioma que o Flow imprime (en, pt)', out)

    def test_changing_the_language_rewrites_nothing_of_the_plan(self):
        plan = self.dir / "docs" / "CHECKLIST.md"
        (self.dir / "docs" / "ROADMAP.md").write_text(
            "| Release | Packs | O que o autor vê |\n|---|---|---|\n| First | P1 | open |\n\n"
            "| Id | Pack | Features | Release |\n|---|---|---|---|\n| P1 | Base | F1 | First |\n\n"
            "| Id | Item | Release |\n|---|---|---|\n| F1 | one | |\n", encoding="utf-8")
        was = plan.read_bytes(), (self.dir / "docs" / "ROADMAP.md").read_bytes()
        read = lambda: {k: v for k, v in json.loads(self.flow("--json").stdout).items() if k in ("state", "piles", "releases")}
        before = read()
        self.assertEqual(before["piles"]["todo"], ["F1"])
        self.flow("--config", "--language", "en")
        self.assertEqual((plan.read_bytes(), (self.dir / "docs" / "ROADMAP.md").read_bytes()), was)
        self.assertEqual(read(), before, "a plan written in Portuguese is read the same in English")
        self.assertIn("📋 1 todo", self.flow().stdout)

    def test_words_gives_the_fixed_words_in_the_language_of_the_project_or_in_the_one_typed(self):
        here = json.loads(self.flow("--words").stdout)
        self.assertEqual((here["language"], here["report"]["decide"], here["chips"]["debt"], here["headers"]["sees"]),
                         ("pt", "Para decidir", "⚠️ dívida", "O que o autor vê"))
        typed = json.loads(self.flow("--words", "--language", "en").stdout)
        self.assertEqual((typed["language"], typed["report"]["decide"], typed["fates"]["planned"], typed["remedies"]["prune"]),
                         ("en", "To decide", "already planned", "prune"))
        self.assertEqual(typed["languages"], ["en", "pt"])
        self.assertEqual(sorted(here), sorted(typed))
        empty = self.dir.parent / "empty"
        empty.mkdir()
        start = self.flow("--words", cwd=empty)
        self.assertEqual((start.returncode, json.loads(start.stdout)["language"]), (0, "en"), "before there is a project")
        self.assertEqual(json.loads(self.flow("--words", "--language", "pt", cwd=empty).stdout)["report"]["got_it"], "Entendi")
        self.assertNotEqual(self.flow("--words", "--language", "klingon", cwd=empty).returncode, 0)

    def test_a_preset_carries_the_language_typed(self):
        self.assertEqual(json.loads(self.flow("--preset", "indie", "--language", "pt").stdout)["language"], "pt")
        self.assertNotIn("language", json.loads(self.flow("--preset", "indie").stdout), "none typed: the start decides")
        self.assertNotEqual(self.flow("--preset", "indie", "--language", "klingon").returncode, 0)


class WordsOfTheSkillsTest(unittest.TestCase):
    SKILLS = ROOT / "skills"

    def text(self, *names):
        return " ".join(" ".join((self.SKILLS / n).read_text(encoding="utf-8").split()) for n in names)

    def test_the_words_of_the_reports_are_the_ones_the_skills_write(self):
        """The skills are written in English: each fixed word of a report in the English file is in a skill, so the
        file cannot drift from the templates it names."""
        skills = self.text(*(p.relative_to(self.SKILLS).as_posix() for p in self.SKILLS.rglob("*.md")))
        en, pt = lang.read("en")["report"], lang.read("pt")["report"]
        self.assertEqual(sorted(en), sorted(pt))
        self.assertEqual([k for k, word in en.items() if word not in skills], [])
        self.assertEqual([k for k, word in pt.items() if word == en[k]], [], "a word left untranslated")

    def test_the_contract_says_where_the_language_comes_from_and_where_the_words_come_from(self):
        rule = self.text("flow/contract.md")
        rule = rule[rule.index("- **Language (T80, F47):**"):rule.index("- **The ledger:**")]
        for said in ("the skills are written in English", "`language` in `flow.json`", "`/flow config --language <code>`",
                     "with none, the language its plan is written in; with no plan, English",
                     "come from `flow.py --words`", "never translated by hand", "changing the language rewrites nothing"):
            self.assertIn(said, rule)

    def test_the_start_writes_the_language_the_person_writes_in(self):
        flow = self.text("flow/SKILL.md")
        self.assertIn("`language` is the one the person wrote the wish in, when Flow has a file for it", flow)
        self.assertIn("the tables of the plan are written with its headers", flow)
        self.assertIn("`/flow config --language en` → `flow.py --config --language en`", flow)

    def test_the_readme_and_both_halves_of_the_page_of_commands_say_how_to_change_the_language(self):
        self.assertIn("`/flow config --language pt`", " ".join((ROOT / "README.md").read_text(encoding="utf-8").split()))
        page = (ROOT / "flow-commands.html").read_text(encoding="utf-8")
        self.assertEqual(page.count("<code>/flow config --language en</code>"), 2)


if __name__ == "__main__":
    unittest.main()
