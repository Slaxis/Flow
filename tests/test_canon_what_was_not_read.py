"""F249: where the canon could not read, it says so; where it can, it reads. A guess is never shown as a number."""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_objects  # noqa: E402

sys.path.insert(0, str(test_objects.CANON.parent))
import canon_stats  # noqa: E402
from canon import pages  # noqa: E402
from canon.stats import ZONES  # noqa: E402

FLOW = test_objects.FLOW
TEST = "def test_it():\n    assert True\n"
OF_THE_LINKS = ("module_cycles", "modules_in_cycles", "reached_by_tests_ratio")


def page(*scripts, more=""):
    return "<html><body>" + "".join(f'<script src="{s}"></script>' for s in scripts) + more + "</body></html>"


class Repo(test_objects.ObjectsTest):
    def canon(self, files=None):
        self.write(files or {})
        layers = self.root / ".flow" / "layers.toml"
        return canon_stats.analyze(str(self.root), str(layers))

    def links(self, files):
        self.write(files)
        given = dict(zip(canon_stats.GIVEN, (str(self.root), None, 10, True, None)))
        edges = canon_stats.run_machines(canon_stats.MACHINES, given)["edges"]
        return {(a, b) for a, to in edges.items() for b in to}


class NearestTest(Repo):
    """Of two files that answer for one name, the nearest by folders, never by letters: `boot` is no nearer to `board/`."""
    def test_it_is_the_one_beside_then_the_one_with_more_folders_in_common(self):
        for files, rel, near in ((("game/board/util", "game/util"), "game/boot", "game/util"), (("game/util", "game/hand/util"), "game/hand/card", "game/hand/util"),
                                 (("gamma/util", "game/lib/util"), "game/hand/card", "game/lib/util")):
            for ext, made, use in ((".py", "X = 1\n", "import util\n"), (".js", "const util = 1;\n", "go(util);\n")):
                with self.subTest(f"{rel}{ext}"), tempfile.TemporaryDirectory() as tmp:
                    self.root = Path(tmp)
                    shown = {"index.html": page(*(f + ext for f in files), rel + ext)}
                    self.assertEqual(self.links({**shown, **{f + ext: made for f in files}, rel + ext: use}), {(rel + ext, near + ext)})


class GitTest(Repo):
    def test_a_repo_git_refuses_to_open_is_not_one_with_no_commits(self):
        self.write({"a/x.py": "X = 1\n"})
        self.commit()
        self.assertEqual(self.canon()["history"]["commits"], 1)
        # git's own switch for "dubious ownership", with no config of the machine: the runners of GitHub trust every folder (`safe.directory = *`)
        refused = {"GIT_TEST_ASSUME_DIFFERENT_OWNER": "1", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
        with mock.patch.dict(os.environ, refused):
            found = self.canon()
        self.assertFalse(found["history"]["available"])
        self.assertIn("dubious ownership", found["history"]["reason"])
        self.assertIsNone(found["summary"]["commits"])
        self.assertEqual([(b["file"], b["why"], b["measures"]) for b in found["graph"]["blind_spots"]],
                         [(".git", "git", ["cross_package_commit_ratio"])])

    def test_a_repo_with_no_commit_yet_is_read_as_one(self):
        self.write({"x.py": "X = 1\n"})
        self.git("init", "-q")
        found = self.canon()
        self.assertEqual((found["history"]["commits"], found["graph"]["blind_spots"]), (0, []))

    def test_with_no_git_installed_it_says_so_and_still_measures(self):
        self.write({"x.py": "X = 1\n"})
        self.commit()
        with mock.patch("subprocess.run", side_effect=FileNotFoundError("git")):
            found = self.canon()
        self.assertIn("git did not run", found["history"]["reason"])
        self.assertEqual(found["summary"]["source_files"], 1)


class PythonTest(Repo):
    def test_a_package_with_no_init_has_its_imports_read(self):
        found = self.canon({"app/domain/loan.py": "from app.storage.store import Store\n\n\nclass Loan:\n    pass\n",
                            "app/storage/store.py": "class Store:\n    pass\n",
                            "tests/test_loan.py": "from app.domain.loan import Loan\n",
                            ".flow/layers.toml": 'order = ["domain", "storage"]\n[layers]\ndomain = ["app/domain/**"]\nstorage = ["app/storage/**"]\n'})
        self.assertEqual((found["graph"]["internal_edges"], found["layers"]["violations"], found["summary"]["reached_by_tests_ratio"]), (1, 1, 1.0))

    def test_the_folder_it_is_imported_from_may_be_below_the_repo(self):
        self.assertEqual(self.links({"src/app/a.py": "from app.sub import b\nimport app.sub.c\n", "src/app/sub/b.py": "B = 1\n", "src/app/sub/c.py": "C = 1\n"}),
                         {("src/app/a.py", "src/app/sub/b.py"), ("src/app/a.py", "src/app/sub/c.py")})

    def test_a_folder_with_no_init_inside_a_package_is_read_too(self):
        self.assertEqual(self.links({"app/__init__.py": "", "app/a.py": "from app.sub.b import B\n", "app/sub/b.py": "B = 1\n"}),
                         {("app/a.py", "app/sub/b.py")}, "and not as an import of app/__init__.py")

    def test_a_relative_import_leads_to_the_file_beside_and_never_to_one_of_the_same_name(self):
        self.assertEqual(self.links({"one/a.py": "from .names import N\nfrom ..two.names import M\nfrom ...out import X\n", "one/names.py": "N = 1\n",
                                     "two/names.py": "M = 1\n", "out.py": "X = 1\n"}),
                         {("one/a.py", "one/names.py"), ("one/a.py", "two/names.py")})

    def test_a_file_named_as_the_standard_library_is_reached_only_from_beside_it_or_from_the_root(self):
        code = "def setup():\n    return 1\n"
        for file, said, rel, reached in (("app/logging.py", "import logging", "core/price.py", False), ("app/logging.py", "from logging.handlers import X", "core/price.py", False),
                                         ("app/logging/__init__.py", "import logging", "core/price.py", False), ("api/queue.py", "import queue", "api/main.py", True),
                                         ("queue.py", "import queue", "api/main.py", True), ("api/deck.py", "import deck", "core/price.py", True)):
            with self.subTest(f"{said} in {rel}, {file}"), tempfile.TemporaryDirectory() as tmp:
                self.root = Path(tmp)
                self.assertEqual(self.links({file: code, rel: said + "\n"}), {(rel, file)} if reached else set())

    def test_a_folder_never_takes_the_name_of_the_standard_library(self):
        self.assertEqual(self.links({"a.py": "from unittest.mock import patch\nimport os.path\n", "tools/unittest/mock.py": "X = 1\n",
                                     "os/path.py": "X = 1\n"}), set())


class PageTest(Repo):
    GAME = {"index.html": page("game/settings.js", "game/board.js", "main.js"),
            "game/settings.js": '"use strict";\nconst SETTINGS = { size: 4 };\n',
            "game/board.js": "class Board {\n  constructor(size = SETTINGS.size) { this.size = size; }\n}\n",
            "main.js": "new Board().start();\n"}

    def test_plain_scripts_are_read_by_the_names_they_share(self):
        self.assertEqual(self.links({**self.GAME, "tests/board.test.js": 'test("it", () => { const board = new Board(); equal(board.size, 4); });\n'}),
                         {("game/board.js", "game/settings.js"), ("main.js", "game/board.js"), ("tests/board.test.js", "game/board.js")})
        found = self.canon()
        self.assertEqual((found["summary"]["reached_by_tests_ratio"], found["summary"]["dead_candidates"], found["graph"]["blind_spots"]), (0.67, 0, []))

    def test_a_page_no_test_reaches_still_reads_red(self):
        for files in ({}, {"tests/test_x.py": TEST}, {"tests/sum.test.js": 'test("sum", () => { equal(1 + 1, 2); });\n'}):
            with self.subTest(files):
                found = self.canon({**self.GAME, **files})
                self.assertEqual((found["summary"]["reached_by_tests_ratio"], found["graph"]["blind_spots"]), (0.0, []))

    def test_a_name_of_its_own_a_key_or_a_member_is_no_link(self):
        self.assertEqual(self.links({"index.html": page("a.js", "b.js"), "a.js": "const card = 1;\nfunction draw() {}\nconst deck = [];\n",
                                     "b.js": "const all = [1].map((card) => card);\nall.draw();\nconst x = { deck: 2 }; // draw()\nconst s = 'draw()';\n"}), set())

    def test_a_method_or_a_field_a_class_declares_is_no_use_of_a_global(self):
        for made, body in (("function draw() {}", "draw() {\n    return 1;\n  }"), ("function draw() {}", "static async draw(a = top(1)) { return 1; }"),
                           ("const size = 4;", "size = 1;"), ("const size = 4;", "color = 2\n  size"), ("const size = 4;", "size: number = 1;")):
            with self.subTest(body):
                self.assertEqual(self.links({"index.html": page("a.js", "b.js"), "a.js": made + "\n", "b.js": f"class Card {{\n  {body}\n}}\n"}), set())

    def test_what_a_class_computes_or_calls_is_still_a_use(self):
        for body in ("wide = size;", "wide = 2 *\n    size;", "grow() {\n    size = 5;\n  }", "size = size + 1;", "size(a = size) { return a; }"):
            with self.subTest(body):
                self.assertEqual(self.links({"index.html": page("a.js", "b.js"), "a.js": "let size = 4;\n", "b.js": f"class Card {{\n  {body}\n}}\n"}), {("b.js", "a.js")})

    def test_a_private_member_is_no_use_of_a_global(self):
        self.assertEqual(self.links({"index.html": page("a.js", "b.js"), "a.js": "const deck = [];\n",
                                     "b.js": "class Hand {\n  constructor() { this.#deck.push(1); }\n}\n"}), set())

    def test_a_key_after_a_comment_is_no_link(self):
        for said in ("// the cards\n", "/* the cards */"):
            with self.subTest(said):
                self.assertEqual(self.links({"index.html": page("a.js", "b.js"), "a.js": "const deck = [];\n", "b.js": f"const x = {{\n  {said}  deck: 2,\n}};\n"}), set())

    def test_a_name_in_a_template_or_a_spread_is_one(self):
        self.assertEqual(self.links({"index.html": page("a.js", "b.js", "c.js"), "a.js": "const WORDS = { hi: 1 };\nconst MORE = [];\n",
                                     "b.js": "document.title = `say ${WORDS.hi}`;\n", "c.js": "document.x = [...MORE];\n"}), {("b.js", "a.js"), ("c.js", "a.js")})

    def test_what_each_file_puts_in_one_shared_name_is_told_apart(self):
        head = "var App = App || {};\n"
        self.assertEqual(self.links({"index.html": page("a.js", "b.js", "c.js"), "a.js": head + "App.Board = class {};\n",
                                     "b.js": head + "(function () {\n  App.Game = function () { return new App.Board(); };\n})();\n", "c.js": "window.start = () => new App.Game();\n"}),
                         {("b.js", "a.js"), ("c.js", "b.js"), ("c.js", "a.js")})

    def test_an_attribute_that_ends_like_another_is_not_it(self):
        self.write({"index.html": '<script src="new.js" data-src="old.js" data-type="core" title=" src=older.js"></script><script src="b.js"></script>',
                    "new.js": "const DECK = [];\n", "b.js": "go(DECK);\n", "old.js": "go();\n", "older.js": "go();\n"})
        self.assertEqual([d["file"] for d in self.canon()["dead_code_candidates"]], ["old.js", "older.js"])
        self.assertEqual(self.links({}), {("b.js", "new.js")})

    def test_the_address_of_a_script_is_read_as_a_browser_reads_it(self):
        for src, file in (("my%20game.js", "my game.js"), ("a%C3%A7%C3%A3o.js", "ação.js"), ("R&amp;D.js?v=1", "R&D.js"), ("R&D.js", "R&D.js"),
                          ("{{ url_for('static', filename='R&D.js') }}", "R&D.js"), ("{% static js/go.js %}", "js/go.js")):
            with self.subTest(src):
                self.assertEqual(pages.script_of(src, "index.html", {"index.html", "D.js", file}, [".js"]), file)
        self.assertIsNone(pages.script_of("R&D.js", "index.html", {"index.html", "D.js"}, [".js"]), "another file is not it")

    def test_a_script_of_a_page_is_no_dead_code_wherever_the_server_says_it_is(self):
        self.write({"web/index.html": page("/static/app.js?v=2", "https://cdn.example.com/lost.js") + '<!-- <script src="old.js"></script> -->'
                    + '<script type="module" src="./mod/start.js"></script>', "web/app.js": "go();\n", "web/mod/start.js": "import './part.js';\n",
                    "web/mod/part.js": "go();\n", "web/lost.js": "go();\n", "web/old.js": "go();\n"})
        self.assertEqual([d["file"] for d in self.canon()["dead_code_candidates"]], ["web/lost.js", "web/old.js"])


class NotReadTest(Repo):
    LOOSE = {"index.html": page("a.js", "b.js", "c.js"), "a.js": "(function (w) { w['Board'] = 1; })(window);\n",
             "b.js": "(function (w) { w['Game'] = w['Board']; })(window);\n", "c.js": "document.title = 'x';\n",
             "tests/a.test.js": 'test("it", () => { equal(window["Board"], 1); });\n'}

    def test_scripts_nothing_joins_are_said_and_their_measures_have_no_number(self):
        found = self.canon(self.LOOSE)
        for k in OF_THE_LINKS + ("propagation_cost", "package_cycles"):
            self.assertIsNone(found["summary"][k], k)
        self.assertEqual((found["tests"]["reached_ratio"], found["graph"]["propagation_cost"]), (None, None), "no section says what the summary does not")
        (spot,) = found["graph"]["blind_spots"]
        self.assertEqual((spot["language"], spot["file"], spot["why"]), ("javascript", "index.html", "scripts"))
        self.assertLessEqual(set(OF_THE_LINKS), set(spot["measures"]))

    def test_layers_with_no_violation_are_not_said_to_hold_there(self):
        found = self.canon({**self.LOOSE, ".flow/layers.toml": 'order = ["a", "b"]\n[layers]\na = ["a.js"]\nb = ["b.js"]\n'})
        self.assertEqual((found["layers"]["violations"], found["summary"]["layer_violations"]), (None, None))

    def test_with_no_test_to_reach_them_the_coverage_is_known_and_red(self):
        files = {k: v for k, v in self.LOOSE.items() if not k.startswith("tests")}
        self.assertEqual(self.canon(files)["summary"]["reached_by_tests_ratio"], 0.0)

    def test_a_red_that_nothing_unread_could_change_stays(self):
        code = {f"app/m{i}.py": f"X = {i}\n" for i in range(30)}
        found = self.canon({**self.LOOSE, **code, "app/c1.py": "from app import c2\n", "app/c2.py": "from app import c1\n"})
        self.assertEqual(found["summary"]["reached_by_tests_ratio"], 0.0)
        self.assertEqual(found["summary"]["module_cycles"], 1, "a cycle that was read is one")

    def test_a_page_the_tests_open_by_its_name_has_no_coverage_to_say(self):
        found = self.canon({**PageTest.GAME, "tests/test_page.py": 'URL = "http://localhost/index.html"\n\n\ndef test_it():\n    assert URL\n'})
        self.assertIsNone(found["summary"]["reached_by_tests_ratio"])
        self.assertEqual([(b["why"], b["measures"]) for b in found["graph"]["blind_spots"]], [("opened", ["reached_by_tests_ratio"])])
        self.assertEqual(found["summary"]["module_cycles"], 0, "how its scripts join was read")

    def test_a_page_opened_in_a_template_is_opened_too(self):
        for goto in ('BASE + "/index.html"', "`${BASE}/index.html`", "`index.html`", "`${BASE}/index.html?level=2`"):
            with self.subTest(goto):
                found = self.canon({**PageTest.GAME, "tests/page.test.js": f'test("it", async () => {{ await page.goto({goto}); }});\n'})
                self.assertEqual((found["summary"]["reached_by_tests_ratio"], [b["why"] for b in found["graph"]["blind_spots"]]), (None, ["opened"]))

    def test_of_two_pages_of_one_name_only_the_one_the_folders_say_is_opened(self):
        """With the bare name, or folders no page has (a server may mount it elsewhere), any of them may be."""
        self.write({f"{d}/{f}": text for d in ("web/shop", "admin") for f, text in PageTest.GAME.items()})
        self.write({"docs/index.html": "<html>the manual</html>"})
        both = ["admin/index.html", "web/shop/index.html"]
        for said, opened in (("http://localhost:80/shop/index.html", both[1:]), ("../admin/index.html#top", both[:1]), ("/srv/web/shop/index.html", both[1:]),
                             ("docs/index.html", []), ("index.html", both), ("http://localhost/index.html", both), ("{base}/index.html", both),
                             ("/mounted/index.html", both)):
            with self.subTest(said):
                found = self.canon({"tests/test_page.py": f'URL = "{said}"\n\n\ndef test_it():\n    assert URL\n'})
                self.assertEqual([b["file"] for b in found["graph"]["blind_spots"]], opened)
                if not opened:
                    self.assertEqual(found["summary"]["reached_by_tests_ratio"], 0.0)

    def test_the_zones_are_the_ones_of_the_scoreboard(self):
        sys.path.insert(0, str(FLOW.parent))
        from health.scoreboard import CANON_MEASURES
        self.assertEqual(ZONES, {m[0]: (m[5], m[6]) for m in CANON_MEASURES if m[0] in ZONES})


class SaidTest(Repo):
    """What reaches the author: the block of the release, the block of the turn and the doctor."""
    def setUp(self):
        super().setUp()
        self.write({**NotReadTest.LOOSE, ".claude/flow.json": json.dumps({"title": "T", "ids": "F", "language": "en", "version": "VERSION"}), "VERSION": "0.1.0\n",
                    "docs/ROADMAP.md": "", "docs/CHECKLIST.md": "| Id | Feature | Depends on | State | Proof |\n|---|---|---|---|---|\n| F1 | the board | | dev | |\n"})
        self.base = self.commit()

    def flow(self, *args, **env):
        out = subprocess.run([sys.executable, str(FLOW), *args], cwd=self.root, capture_output=True, encoding="utf-8", env={**os.environ, **env})
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout

    def keep(self, **line):
        with open(self.root / ".claude" / "flow-ledger.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({"kind": "canon", "release": "Before", "version": "0.0.1", **line}) + "\n")

    def test_the_canon_of_a_release_shows_no_number_no_green_and_says_why(self):
        said = self.flow("--canon", "One")
        self.assertIn("| ●●○○○ | test coverage | — → — ⚪ |", said)
        self.assertIn("measures left out", next(l for l in said.splitlines() if l.startswith("canon score")))
        self.assertIn("the files that the page `index.html` loads work together, and I could not see how. Not measured: cycles", said)

    def test_the_score_in_the_quadrant_never_passes_for_a_whole_one(self):
        self.keep(summary={"reached_by_tests_ratio": 0.0, "module_cycles": 0})
        said = re.search(r"⚪ \d+ measures left out", self.flow("--canon", "One"))[0]
        whole, short = self.flow("--quadrant").splitlines()[2:]
        self.assertIn(said, short)
        self.assertNotIn("⚪", whole)

    def test_the_doctor_asks_nothing_by_a_measure_not_read_whatever_it_read_before(self):
        self.keep(summary={"reached_by_tests_ratio": 0.0, "dead_candidates": 5})
        self.assertIn("/canon test", self.flow("--doctor"))
        self.flow("--canon", "One")
        said = self.flow("--doctor")
        self.assertNotIn("/canon test", said)
        self.assertIn("no remedy is asked by", said)
        self.assertIn("they were not read", said)
        self.assertIn("⚪ **quiet in what was read**", said, "never a green one")
        self.assertNotIn("/flow doctor", self.flow())

    def test_the_block_of_the_turn_is_no_green_either(self):
        said = self.flow("--ledger", self.base, "--ids", "F1", "--tests", "1/0/0")
        row = next(l for l in said.splitlines() if l.startswith("| 🔬"))
        self.assertIn("measures left out", row)
        self.assertNotIn("🟢", row)
        self.assertIn("- ⚪ the files that the page `index.html`", said)
        self.assertNotIn("unread", json.loads(said.splitlines()[0]), "it is for the screen, and is not kept")

    def test_a_history_git_refused_is_said_in_the_block(self):
        line = {"release": "One", "version": "0.1.0", "summary": {"cross_package_commit_ratio": None},
                "blind_spots": [{"language": "git", "file": ".git", "why": "git", "reason": "it is of another user", "measures": ["cross_package_commit_ratio"]}]}
        self.keep(**line)
        self.assertIn("git did not open this project (it is of another user)", self.flow("--doctor"))


if __name__ == "__main__":
    unittest.main()
