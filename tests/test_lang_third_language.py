"""lang.written_in tells the language of a plan "by the headers of its tables that only one language uses". With a
third language in `lang/` ("a third language is one more file", decision 0011) that writes some headers as Portuguese
does (Spanish: `Estado`, `Depende de`, `Para`, `Espera`), a plan written in Portuguese is still Portuguese: `Prova` is
the header only one language uses."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "flow" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from sources import lang  # noqa: E402
from project.project import Project  # noqa: E402

SPANISH = {"state": "Estado", "proof": "Prueba", "depends": "Depende de", "to": "Para", "request": "Solicitud",
           "waits": "Espera", "pointer": "Puntero", "track": "Pista", "sees": "Lo que ve el autor", "what": "Qué",
           "later": "Después de la 1.0"}
PLAN_PT = "| Id | Feature | Depende de | Estado | Prova |\n|---|---|---|---|---|\n| F1 | one | | todo | |\n"
PLAN_ES = "| Id | Feature | Depende de | Estado | Prueba |\n|---|---|---|---|---|\n| F1 | one | | todo | |\n"


def project(folder: Path, checklist: str) -> Project:
    (folder / ".claude").mkdir(parents=True)
    (folder / "docs").mkdir()
    path = folder / ".claude" / "flow.json"
    path.write_text(json.dumps({"title": "T", "ids": "F"}), encoding="utf-8")
    (folder / "docs" / "CHECKLIST.md").write_text(checklist, encoding="utf-8")
    return Project(folder, path)


class ThirdLanguageTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        folder = self.dir / "lang"
        folder.mkdir()
        for code in ("en", "pt"):
            shutil.copy(lang.FOLDER / f"{code}.json", folder / f"{code}.json")
        es = {**json.loads((lang.FOLDER / "pt.json").read_text(encoding="utf-8")), "name": "Español", "headers": SPANISH}
        (folder / "es.json").write_text(json.dumps(es, ensure_ascii=False), encoding="utf-8")
        # the cleanups run last to first: the folder of Flow comes back, then what was read of the other is forgotten
        self.addCleanup(lang.use, None)
        self.addCleanup(lang.read.cache_clear)
        patch = mock.patch.object(lang, "FOLDER", folder)
        patch.start()
        self.addCleanup(patch.stop)
        lang.read.cache_clear()

    def test_the_setup_is_three_languages_and_two_of_them_share_headers(self):
        self.assertEqual(lang.languages(), ["en", "es", "pt"])
        self.assertEqual(lang.names("headers", "state"), ("State", "Estado"))
        self.assertEqual(lang.names("headers", "proof"), ("Proof", "Prueba", "Prova"))

    def test_a_header_two_languages_use_does_not_tell_a_portuguese_plan_is_spanish(self):
        headers = {"Id", "Feature", "Depende de", "Estado", "Prova"}
        self.assertEqual(lang.written_in(headers), "pt", "`Prova` is the header only one language uses")

    def test_a_project_with_a_portuguese_plan_and_no_language_goes_on_in_portuguese(self):
        self.assertEqual(project(self.dir / "es", PLAN_ES).language, "es", "the setup: a Spanish plan is read as one")
        self.assertEqual(project(self.dir / "pt", PLAN_PT).language, "pt")


if __name__ == "__main__":
    unittest.main()
