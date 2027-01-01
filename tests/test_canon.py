"""The canon reads a language from data: one file per language, the engine is the same for all."""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "canon" / "scripts"
CANON_FILES = sorted(SCRIPTS.rglob("*.py"))  # the command line and the package beside it
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(ROOT / "tests"))
import canon.board  # noqa: E402  (the measures are a package, T87)
import canon.git  # noqa: E402
import canon.graph  # noqa: E402
import canon.languages  # noqa: E402
import canon.layers  # noqa: E402
import canon.machines.reading  # noqa: E402
import canon.python  # noqa: E402
import canon.stats  # noqa: E402
import canon_stats  # noqa: E402  (the command line: which machines run, and `analyze`)
import golden  # noqa: E402

# The JS graph before the languages became data, kept here as the oracle the table must match.
OLD_JS_EXT = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"}
OLD_JS_IMPORT_RE = re.compile(
    r"""(?:import\s+(?:[^'"]*?\s+from\s+)?|export\s+[^'"]*?\s+from\s+|require\(\s*|import\(\s*)['"]([^'"]+)['"]""")


def old_js_resolve(spec, rel, fileset):
    if not spec.startswith("."):
        return None
    base = os.path.normpath(os.path.join(os.path.dirname(rel), spec)).replace("\\", "/")
    stem, ext = os.path.splitext(base)
    cands = [base]
    if ext in (".js", ".jsx", ".mjs", ".cjs"):
        cands += [stem + e for e in (".ts", ".tsx")]
    cands += [base + e for e in sorted(OLD_JS_EXT)] + [base + "/index" + e for e in sorted(OLD_JS_EXT)]
    for c in cands:
        if c in fileset:
            return c
    return None


def git(root, *args):
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


class CanonTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_untested_files_of_the_same_size_come_in_the_order_of_their_names(self):
        # T49: the order of a tie followed the hash of a set, another one in each run
        self.write({f"src/{n}.py": "def f():\n    return 1\n" for n in "gdbfaec"})
        for seed in ("1", "2"):
            out = subprocess.run([sys.executable, canon_stats.__file__, str(self.root)], capture_output=True, check=True,
                                 env=dict(os.environ, PYTHONHASHSEED=seed, PYTHONIOENCODING="utf-8"))
            files = [f["file"] for f in json.loads(out.stdout)["tests"]["untested_largest"]]
            self.assertEqual(files, [f"src/{n}.py" for n in "abcdefg"])

    def write(self, files):
        for rel, text in files.items():
            p = self.root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")

    def run_canon(self, use_git=False):
        return canon_stats.analyze(str(self.root), None, 50, use_git)

    def deps(self, files, use_git=False):
        """file -> the files it depends on, through the engine (source and test alike)."""
        self.write(files)
        langs = canon.languages.load_languages(str(self.root))
        texts = {r: (self.root / r).read_text(encoding="utf-8") for r in files}
        fileset = set(files)
        out = {}
        for lang in langs:
            rels = [r for r in texts if os.path.splitext(r)[1] in lang["extensions"]]
            if rels:
                a = canon.languages.lang_analyze(lang, str(self.root), rels, texts, fileset)
                for v, ws in a["edges"].items():
                    out.setdefault(v, set()).update(ws)
        return out

    def test_a_language_file_makes_its_extension_source_code(self):
        langs = canon.languages.load_languages()
        self.assertEqual(canon.languages.classify("game/player.gd", langs), "source")
        self.assertEqual(canon.languages.classify("tests/test_player.gd", langs), "test")
        self.assertEqual(canon.languages.classify("game/test_player.gd", langs), "test")
        self.assertEqual(canon.languages.classify("game/player.tscn", langs), "other")

    def test_using_a_declared_name_depends_on_the_file_that_declares_it(self):
        d = self.deps({
            "a/player.gd": "class_name Player extends Node\nvar hp := Health.new()\n",
            "b/health.gd": "class_name Health\nfunc hit():\n\tpass\n",
        })
        self.assertEqual(d.get("a/player.gd"), {"b/health.gd"})
        self.assertNotIn("b/health.gd", d)

    def test_a_name_inside_a_comment_or_string_is_no_dependency(self):
        d = self.deps({
            "a/player.gd": '# Health is not used here\nvar s := "Health"\nvar t := """\nHealth\n"""\n',
            "b/health.gd": "class_name Health\n",
        })
        self.assertNotIn("a/player.gd", d)

    def test_a_name_after_a_dot_is_a_member_of_something_else_and_no_dependency(self):
        d = self.deps({
            "a/operator.gd": "func on(type: Variant.Type) -> void:\n\tvar k = Kinds.Type.A\n",
            "a/media.gd": "var t: Type = null\n",
            "b/type.gd": "class_name Type\n",
        })
        self.assertNotIn("a/operator.gd", d, "Variant.Type is Godot's enum, not the class Type")
        self.assertEqual(d.get("a/media.gd"), {"b/type.gd"}, "the class used by its name still is")

    def test_a_path_reference_is_a_dependency(self):
        d = self.deps({
            "a/player.gd": 'const H = preload("res://b/health.gd")\nvar w = load("res://b/weapon.gd")\n',
            "a/boss.gd": 'class_name Boss extends "player.gd"\n',
            "b/health.gd": "extends Node\n",
            "b/weapon.gd": "extends Node\n",
            "project.godot": "[application]\n",
        })
        self.assertEqual(d.get("a/player.gd"), {"b/health.gd", "b/weapon.gd"})
        self.assertEqual(d.get("a/boss.gd"), {"a/player.gd"})

    def test_res_paths_resolve_in_an_addon_repo(self):
        # the repo is the addon: the projects that use it see it at res://addons/mylib/
        d = self.deps({
            "core/thing.gd": 'const L = preload("res://addons/mylib/core/log.gd")\n',
            "core/log.gd": "extends Node\n",
        })
        self.assertEqual(d.get("core/thing.gd"), {"core/log.gd"})

    def test_an_autoload_name_depends_on_its_script(self):
        d = self.deps({
            "project.godot": '[application]\nx=1\n\n[autoload]\n\nLog="*res://globals/log.gd"\n',
            "globals/log.gd": "extends Node\nfunc say(s):\n\tprint(s)\n",
            "game/main.gd": "extends Node\nfunc _ready():\n\tLog.say(\"hi\")\n",
        })
        self.assertEqual(d.get("game/main.gd"), {"globals/log.gd"})

    # F186: what the graph could not see is said.
    PLUGIN = "extends EditorPlugin\nfunc _enter_tree():\n\tadd_autoload_singleton(\"Log\", \"log.gd\")\n"

    def blind(self, files):
        self.write(files)
        return self.run_canon()["graph"]["blind_spots"]

    def test_a_repo_without_the_file_of_the_autoloads_says_what_may_be_wrong(self):
        """A Godot library registers its autoloads in its plugin and has no project.godot: the canon lost those links
        and said nothing."""
        spots = self.blind({"addon/plugin.gd": self.PLUGIN, "addon/log.gd": "class_name Log\n"})
        self.assertEqual([(b["language"], b["file"]) for b in spots], [("gdscript", "project.godot")])
        self.assertTrue({"reached_by_tests_ratio", "module_cycles", "propagation_cost", "dead_candidates",
                         "closure_tokens_median"} <= set(spots[0]["measures"]))
        self.assertLessEqual(set(spots[0]["measures"]), set(self.run_canon()["summary"]), "named as the summary names them")

    def test_with_the_file_of_the_autoloads_there_nothing_is_said(self):
        self.assertEqual(self.blind({"game/project.godot": "[application]\n", "game/a.gd": self.PLUGIN}), [])

    def test_a_library_that_registers_no_autoload_is_told_nothing(self):
        """Four of the author's libraries: no project.godot and no autoload, so no link is missing. A warning there would
        also silence the doctor about a reach that is really low."""
        self.assertEqual(self.blind({"a.gd": "extends Node\n# add_autoload_singleton(x, y) is the game's\n"}), [])
        flows = json.loads((ROOT / "skills" / "canon" / "languages" / "gdscript.json").read_text(encoding="utf-8"))
        bare = {**flows, "autoload": {k: v for k, v in flows["autoload"].items() if k != "registered_by"}}
        self.assertEqual(len(self.blind({".claude/canon/languages/gdscript.json": json.dumps(bare)})), 1,
                         "a language that does not say how else they are registered: the missing file is enough")

    def test_a_repo_that_does_not_use_the_language_is_told_nothing(self):
        self.assertEqual(self.blind({"a.py": "x = 1\n", "b.js": "let b = 1\n"}), [])

    def test_a_project_that_says_where_its_autoloads_are_is_told_nothing(self):
        flows = json.loads((ROOT / "skills" / "canon" / "languages" / "gdscript.json").read_text(encoding="utf-8"))
        own = ".claude/canon/languages/gdscript.json"
        files = {"addon/plugin.gd": self.PLUGIN, "addon/links.cfg": "[autoload]\n"}
        self.assertEqual(self.blind({**files, own: json.dumps({**flows, "autoload": {**flows["autoload"], "file": "links.cfg"}})}), [])
        self.assertEqual(self.blind({**files, own: json.dumps({"name": "gdscript", "autoload": None})}), [],
                         "or that says there is none")

    def test_a_cycle_of_gd_classes_is_a_module_cycle(self):
        self.write({
            "a/egg.gd": "class_name Egg\nvar c: Chicken\n",
            "b/chicken.gd": "class_name Chicken\nvar e: Egg\n",
            "c/farm.gd": "class_name Farm\nvar c: Chicken\n",
        })
        data = self.run_canon()
        self.assertEqual(data["summary"]["module_cycles"], 1)
        self.assertEqual(sorted(data["graph"]["module_cycles"][0]), ["a/egg.gd", "b/chicken.gd"])
        self.assertIn("gdscript", data["graph"]["languages_analyzed"])

    def test_a_script_named_by_a_scene_is_no_dead_code(self):
        self.write({
            "a/used.gd": "class_name Used\n",
            "a/main.gd": "extends Node\nvar u: Used\n",
            "a/orphan.gd": "extends Node\n",
            "a/main.tscn": '[ext_resource type="Script" path="res://a/main.gd" id="1"]\n',
            "project.godot": "[application]\n",
        })
        dead = {d["file"] for d in self.run_canon()["dead_code_candidates"]}
        self.assertEqual(dead, {"a/orphan.gd"})

    def test_a_project_language_file_wins_over_flows(self):
        mine = {"name": "gdscript", "extensions": [".gd"], "declare": [r"(?m)^#\s*provides\s+(\w+)"],
                "refer_path": []}
        self.write({".claude/canon/languages/gdscript.json": json.dumps(mine)})
        d = self.deps({
            "a/player.gd": "var x := Health.new()\n",
            "b/health.gd": "# provides Health\n",
        })
        self.assertEqual(d.get("a/player.gd"), {"b/health.gd"})
        langs = {l["name"]: l for l in canon.languages.load_languages(str(self.root))}
        self.assertIn(".claude/canon/languages", langs["gdscript"]["source_file"])
        self.assertIn("javascript", langs)

    OWN = ".claude/canon/languages/gdscript.json"

    def languages(self, own):
        self.write({self.OWN: own if isinstance(own, str) else json.dumps(own)})
        return {l["name"]: l for l in canon.languages.load_languages(str(self.root))}

    def test_a_project_language_file_changes_only_the_blocks_it_writes(self):
        flows = {l["name"]: l for l in canon.languages.load_languages()}["gdscript"]
        moved = {"file": "links.cfg", "section": "autoload", "pattern": "x"}
        mine = self.languages({"name": "gdscript", "autoload": moved})["gdscript"]
        self.assertEqual(mine["autoload"], moved, "a block is changed whole, never mixed with Flow's")
        self.assertEqual({k: v for k, v in mine.items() if k not in ("autoload", "source_file")},
                         {k: v for k, v in flows.items() if k not in ("autoload", "source_file")})
        self.assertNotIn("autoload", self.languages({"name": "gdscript", "autoload": None})["gdscript"], "null takes it out")

    def test_a_language_file_that_cannot_be_read_is_named(self):
        self.assertIn("lua", self.languages({"name": "lua", "extensions": [".lua"]}), "a new name is a new language")
        for own in ("{broken", "[]", {"extensions": [".gd"]}, {"name": "nim"},
                    {"name": "gdscript", "ids": {"pattern": "(open"}}):
            with self.assertRaisesRegex(ValueError, "gdscript.json: "):
                self.languages(own)

    IDS = {"pattern": r"[\"']([A-Za-z_]\w*(?:\.\w+)+)[\"'.]", "parts": 2, "data": [".json"], "declared_by": "id"}
    GAME = {"things/state/hanging.gd": "extends Node\n", "things/scenery/river.gd": "extends Node\n",
            "things/scenery/wall.gd": "extends Node\n", "things/scenery/orphan.gd": "extends Node\n",
            "body.gd": 'var s = "State.hanging"  # not "Thing.scenery.orphan"\nvar b = "Thing.backdrop.sewer"\n',
            "things/backdrops.json": json.dumps([
                {"id": "Thing.backdrop.sewer", "layers": ["Thing.scenery.river.mud_far"]},
                {"id": "Thing.backdrop.attic", "layers": ["Thing.scenery.wall"]}])}

    def test_an_id_leads_to_its_file_through_the_code_and_the_data(self):
        self.write({self.OWN: json.dumps({"name": "gdscript", "ids": self.IDS})})
        self.assertEqual(self.deps(self.GAME)["body.gd"], {"things/state/hanging.gd", "things/scenery/river.gd"},
                         "what the attic cites is not of who cites the sewer, and a comment cites nothing")
        dead = {d["file"] for d in self.run_canon()["dead_code_candidates"]}
        self.assertEqual(dead & {f for f in self.GAME if "scenery" in f}, {"things/scenery/orphan.gd"},
                         "a file the data names is in use, even when no code of the repo cites that data")

    def test_an_id_is_found_however_the_pattern_and_the_files_are_written(self):
        groups = {**self.IDS, "pattern": r"[\"']((?:[^\W\d]\w*)(\.\w+)+)[\"'.]"}  # a second group is not the id
        self.write({self.OWN: json.dumps({"name": "gdscript", "ids": groups})})
        found = self.deps({"things/scenery/a\u0301rvore.gd": "extends Node\n",  # as a Mac writes the name
                           "body.gd": 'var b = "Thing.backdrop.park"\n',
                           "parks.json": '\ufeff[{"id": "Thing.backdrop.park", "tree": "Thing.scenery.\u00e1rvore"}]'})
        self.assertEqual(found["body.gd"], {"things/scenery/a\u0301rvore.gd"})

    def test_an_id_in_camel_case_leads_to_the_file_with_underscores(self):
        self.write({self.OWN: json.dumps({"name": "gdscript", "ids": self.IDS})})
        home = {"things/game_state/grow_up.gd": "", "things/song/battle_fight_2_4.gd": "", "things/form/w4_form.gd": ""}
        found = self.deps({**home, "songs.json": '[{"id": "Thing.album.war", "song": "Song.BattleFight_2_4"}]',
                           "body.gd": 'var a = ["GameState.GrowUp", "Thing.album.war", "Form.W4Form"]\n'})
        self.assertEqual(found["body.gd"], set(home), "the folder and the name, in the code and in the data")

    def test_an_id_in_camel_case_leads_to_what_the_data_declares_with_underscores(self):
        self.write({self.OWN: json.dumps({"name": "gdscript", "ids": self.IDS})})
        found = self.deps({"things/scenery/river.gd": "", "things/scenery/wall.gd": "", "backdrops.json": json.dumps([
                               {"id": "Thing.backdrop.old_sewer", "layers": ["Thing.scenery.river"]},
                               {"id": "Thing.backdrop.oldsewer", "layers": ["Thing.scenery.wall"]}]),
                           "one.gd": 'var b = "Thing.backdrop.old_sewer"\n', "two.gd": 'var b = "Thing.Backdrop.OldSewer"\n'})
        self.assertEqual(found["one.gd"], {"things/scenery/river.gd"}, "the declaration written as the id, when there is one")
        self.assertEqual(found["two.gd"], {"things/scenery/river.gd", "things/scenery/wall.gd"}, "else every one alike")

    def test_of_two_files_apart_by_the_underscore_the_one_written_as_the_id_wins(self):
        self.write({self.OWN: json.dumps({"name": "gdscript", "ids": self.IDS})})
        found = self.deps({"a/state/grow_up.gd": "", "b/state/growup.gd": "",
                           "b/one.gd": 'var s = "State.grow_up"\n', "a/two.gd": 'var s = "State.growup"\n'})
        self.assertEqual((found["b/one.gd"], found["a/two.gd"]), ({"a/state/grow_up.gd"}, {"b/state/growup.gd"}))

    def test_with_no_rule_of_ids_a_quoted_id_is_only_a_text(self):
        self.assertFalse(self.deps(self.GAME).get("body.gd"))

    def test_data_that_is_no_json_still_names_its_files_and_stops_nothing(self):
        self.write({self.OWN: json.dumps({"name": "gdscript", "ids": self.IDS})})
        self.write({**self.GAME, "things/backdrops.json": '[{"id": "Thing.backdrop.sewer", "layers": ["Thing.scenery.wall"'})
        dead = {d["file"] for d in self.run_canon()["dead_code_candidates"]}
        self.assertNotIn("things/scenery/wall.gd", dead)

    def test_a_library_shares_its_rule_of_ids_and_not_its_autoloads(self):
        its = {"name": "gdscript", "ids": self.IDS, "autoload": {"file": "plugin.gd"}, "shared": ["ids"]}
        self.write({".gitmodules": '[submodule "a"]\n\tpath = addons/engine\n[submodule "b"]\n\tpath = ../outside\n',
                    "addons/engine/" + self.OWN: json.dumps(its)})
        lang = {l["name"]: l for l in canon.languages.load_languages(str(self.root))}["gdscript"]
        self.assertEqual((lang["ids"], lang["autoload"]["file"]), (self.IDS, "project.godot"))
        self.assertEqual(list(canon.languages.libraries(str(self.root))), [os.path.join(str(self.root), "addons", "engine")])
        self.assertNotIn("ids", self.languages({"name": "gdscript", "ids": None})["gdscript"], "the project has the last word")

    def test_js_through_the_table_gives_the_graph_of_before(self):
        files = {
            "src/index.ts": "import { a } from './a'\nexport * from './b.js'\nimport x from 'react'\n",
            "src/a.tsx": "const b = require('./b')\nimport('./lib')\n",
            "src/b.ts": "import c from '../shared/c.mjs'\n",
            "src/lib/index.js": "export const z = 1\n",
            "shared/c.mjs": "import './missing'\n",
            "src/a.test.ts": "import { a } from './a'\ntest('a', () => {})\nit('b', () => {})\n",
        }
        fileset = set(files)
        old = {}
        for rel, text in files.items():
            for spec in OLD_JS_IMPORT_RE.findall(text):
                dst = old_js_resolve(spec, rel, fileset)
                if dst and dst != rel:
                    old.setdefault(rel, set()).add(dst)
        self.assertEqual(self.deps(files), old)
        self.assertEqual(self.run_canon()["tests"]["test_cases_js"], 2)

    def test_files_changed_together_are_coupled(self):
        git(self.root, "init", "-q")
        git(self.root, "config", "user.email", "t@t")
        git(self.root, "config", "user.name", "t")
        for i in range(4):
            self.write({"a/x.gd": f"var v = {i}\n", "b/y.gd": f"var v = {i}\n"})
            if i % 2:
                self.write({"a/z.gd": f"var v = {i}\n"})
            git(self.root, "add", "-A")
            git(self.root, "commit", "-qm", f"c{i}")
        data = self.run_canon(use_git=True)
        pairs = [(c["a"], c["b"], c["co_changes"]) for c in data["history"]["cochange_code"]]
        self.assertEqual(pairs[0], ("a/x.gd", "b/y.gd", 4))
        self.assertEqual(data["summary"]["cochange_pairs"], len(pairs))
        self.assertIsNone(data["summary"]["cross_package_commit_ratio"], "4 commits are no sample (F40)")

    def test_the_cross_package_ratio_needs_ten_commits_to_say_anything(self):
        git(self.root, "init", "-q")
        git(self.root, "config", "user.email", "t@t")
        git(self.root, "config", "user.name", "t")
        for i in range(canon.git.MIN_MULTI_COMMITS):
            if i == canon.git.MIN_MULTI_COMMITS - 1:
                self.assertIsNone(self.run_canon(use_git=True)["summary"]["cross_package_commit_ratio"])
            self.write({"a/x.gd": f"var v = {i}\n", "b/y.gd": f"var v = {i}\n"})
            git(self.root, "add", "-A")
            git(self.root, "commit", "-qm", f"c{i}")
        self.assertEqual(self.run_canon(use_git=True)["summary"]["cross_package_commit_ratio"], 1.0)

    def commit(self, i, *rels):
        self.write({rel: f"{(self.root / rel).read_text(encoding='utf-8') if (self.root / rel).exists() else ''}# {i}\n" for rel in rels})
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", f"c{i}")

    def a_program(self, entry):
        git(self.root, "init", "-q")
        git(self.root, "config", "user.email", "t@t")
        git(self.root, "config", "user.name", "t")
        self.write({"tool/run.py": entry, "tool/order/order.py": "from store.disk import keep\n", "tool/order/__init__.py": "",
                    "tool/store/disk.py": "def keep():\n    pass\n", "tool/store/__init__.py": "", "other/one.py": "X = 1\n"})

    def test_the_folders_of_one_program_are_one_package(self):
        # T103: a file that runs and what it reaches below its folder are one program; the rest is still a package for each folder
        self.a_program("from order import order\n\nif __name__ == '__main__':\n    order.keep()\n")
        for i in range(8):
            self.commit(i, "tool/order/order.py", "tool/store/disk.py")
        for i in range(8, 11):
            self.commit(i, "tool/order/order.py", "other/one.py")
        h = self.run_canon(use_git=True)["history"]
        self.assertEqual((h["cross_package_commit_ratio"], h["programs"]), (round(4 / 11, 2), ["tool"]))  # the first commit brought them all
        self.assertEqual([c["same_package"] for c in h["cochange_code"] if c["b"] == "tool/store/disk.py"], [True])

    def test_a_script_that_reaches_nothing_gathers_no_folder(self):
        self.a_program("if __name__ == '__main__':\n    print(1)\n")
        for i in range(10):
            self.commit(i, "tool/order/order.py", "tool/store/disk.py")
        h = self.run_canon(use_git=True)["history"]
        self.assertEqual((h["cross_package_commit_ratio"], h["programs"]), (1.0, []))

    def test_the_history_follows_a_file_that_moved(self):
        git(self.root, "init", "-q")
        git(self.root, "config", "user.email", "t@t")
        git(self.root, "config", "user.name", "t")
        self.write({"a/x.py": "".join(f"x{i} = {i}\n" for i in range(20)), "a/y.py": "".join(f"y{i} = {i}\n" for i in range(20))})
        for i in range(3):
            self.commit(i, "a/x.py", "a/y.py")
        for old, new in (("a/x.py", "b/x.py"), ("b/x.py", "b/c/z.py")):  # twice, by the two ways git writes it
            (self.root / new).parent.mkdir(parents=True, exist_ok=True)
            git(self.root, "mv", old, new)
            git(self.root, "commit", "-qm", "moved")
        self.commit(9, "a/x.py")  # another file, under the name the first one had
        h = self.run_canon(use_git=True)["history"]
        self.assertEqual({s["file"]: s["changes"] for s in h["hotspots"]}, {"b/c/z.py": 5, "a/y.py": 3, "a/x.py": 1})
        self.assertEqual([(c["a"], c["b"], c["co_changes"]) for c in h["cochange_code"]], [("a/y.py", "b/c/z.py", 3)])

    def changes(self):
        return {s["file"]: s["changes"] for s in self.run_canon(use_git=True)["history"]["hotspots"]}

    def repo(self, **config):
        git(self.root, "init", "-q", "-b", "main")
        for key, value in {"user.email": "t@t", "user.name": "t", **config}.items():
            git(self.root, "config", key, value)

    def test_the_history_reads_the_same_whatever_the_git_of_the_machine_says_of_renames(self):
        long = "".join(f"x{i} = {i}\n" for i in range(30))
        for renames in ("copies", "false"):
            with self.subTest(renames), tempfile.TemporaryDirectory() as tmp:
                self.root = Path(tmp)
                self.repo(**{"diff.renames": renames})
                self.write({"a/x.py": long, "a/z.py": long.replace("x", "z")})
                git(self.root, "add", "-A")
                git(self.root, "commit", "-qm", "first")
                self.write({"a/x.py": long + "more = 1\n", "b/y.py": long})
                git(self.root, "mv", "a/z.py", "b/z.py")
                git(self.root, "add", "-A")
                git(self.root, "commit", "-qm", "a copy and a move")
                self.assertEqual(self.changes(), {"a/x.py": 2, "b/y.py": 1, "b/z.py": 2})

    def test_the_commits_of_a_branch_beside_a_move_count_in_the_file(self):
        def commit(day, *args):
            when = f"2026-01-{day:02d}T12:00:00+0000"
            subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True,
                           env={**os.environ, "GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when})

        def save(day, files):
            self.write(files)
            git(self.root, "add", "-A")
            commit(day, "commit", "-qm", f"day {day}")

        long = "".join(f"x{i} = {i}\n" for i in range(30))
        self.repo()
        save(1, {"a/x.py": long})
        git(self.root, "branch", "feature")
        (self.root / "b").mkdir()
        git(self.root, "mv", "a/x.py", "b/x.py")
        commit(2, "commit", "-qm", "moved")
        git(self.root, "checkout", "-q", "feature")
        save(3, {"a/x.py": long + "day3 = 3\n"})
        save(4, {"a/x.py": long + "day3 = 3\nday4 = 4\n"})
        git(self.root, "checkout", "-q", "main")
        commit(5, "merge", "-q", "--no-edit", "feature")
        self.assertEqual(self.changes(), {"b/x.py": 4}, "created, moved, and changed twice in the branch")
        git(self.root, "checkout", "-q", "-b", "other", "main")
        save(6, {"c/y.py": long.replace("x", "y")})
        git(self.root, "checkout", "-q", "main")
        save(7, {"c/y.py": "first = 1\n"})
        git(self.root, "mv", "c/y.py", "c/z.py")
        commit(8, "commit", "-qm", "moved")
        commit(9, "merge", "-q", "--no-edit", "other")
        self.assertEqual(self.changes(), {"b/x.py": 4, "c/z.py": 2, "c/y.py": 1}, "another file, born in the branch with the old name")

    def test_a_name_with_braces_or_an_accent_has_its_history(self):
        self.repo()
        for i in range(3):
            self.write({f: "".join(f"x{n} = {n}\n" for n in range(30)) + f"last = {i}\n" for f in ("{{app.repo}}/x.py", "ação.py")})
            git(self.root, "add", "-A")
            git(self.root, "commit", "-qm", "c")
        git(self.root, "mv", "{{app.repo}}", "{{app.slug}}")
        git(self.root, "commit", "-qm", "moved")
        self.assertEqual(self.changes(), {"{{app.slug}}/x.py": 4, "ação.py": 3})

    def test_a_script_a_test_runs_by_its_path_is_reached_and_research_is_no_product(self):
        self.write({"scripts/build.py": "import os\n", "core.py": "X = 1\n",
                    "research/baseline.py": "import os\n",
                    "tests/test_build.py": 'from pathlib import Path\nBUILD = Path(__file__).parents[1] / "scripts" / "build.py"\n',
                    "tests/test_core.py": "import core\n"})
        data = self.run_canon()
        self.assertEqual(data["tests"]["source_modules_in_graph"], 2, "research/ is not the product (F41)")
        self.assertEqual(data["summary"]["reached_by_tests_ratio"], 1.0)

    def test_functions_count_lines_and_branches_by_indentation(self):
        self.write({"a/m.gd": (
            "extends Node\n\n"
            "func calm():\n\treturn 1\n\n"
            "func busy(x):\n"
            "\tif x > 1 and x < 9:\n\t\treturn 1\n"
            "\telif x == 0:\n\t\treturn 2\n"
            "\t# if this were code it would count\n"
            "\tfor i in 3:\n\t\tprint(\"if\")\n"
            "\treturn 3\n\n"
            "static func last():\n\tpass\n"
        )})
        fns = {f["name"]: f for f in self.run_canon()["functions"]["worst"]}
        self.assertEqual(fns["calm"]["lines"], 2)
        self.assertEqual(fns["calm"]["complexity"], 1)
        self.assertEqual(fns["busy"]["lines"], 9)
        self.assertEqual(fns["busy"]["complexity"], 5)  # if, and, elif, for
        self.assertEqual(fns["last"]["lines"], 2)



class Python310Test(unittest.TestCase):
    """Flow promises Python 3.10, which has no tomllib (T24): the layers file is read without it too."""

    def test_the_layers_file_reads_the_same_with_or_without_tomllib(self):
        text = ('# the layers\norder = ["domain", "app",\n         "io"]  # inner first\n\n[layers]\n'
                'domain = ["src/domain/**"]\napp = ["src/app/**", "src/cli.py"]\nio = [\n  "src/io/**",\n]\n')
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "layers.toml"
            path.write_text(text, encoding="utf-8")
            with_it = canon.layers.load_layers(str(path))
            saved = sys.modules.get("tomllib")
            sys.modules["tomllib"] = None  # import tomllib now raises ImportError, as on 3.10
            try:
                without = canon.layers.load_layers(str(path))
            finally:
                if saved is None:
                    sys.modules.pop("tomllib", None)
                else:
                    sys.modules["tomllib"] = saved
        self.assertEqual(without, (["domain", "app", "io"],
                                   {"domain": ["src/domain/**"], "app": ["src/app/**", "src/cli.py"], "io": ["src/io/**"]}))
        if sys.version_info >= (3, 11):
            self.assertEqual(without, with_it)

    def test_the_canon_imports_nothing_newer_than_python_3_10_at_the_top(self):
        for file in CANON_FILES:
            with self.subTest(file=file.name):
                self.assertNotRegex(file.read_text(encoding="utf-8"), r"(?m)^import tomllib")


def link_folder(link, target):
    """A folder that is a link to another; on Windows a junction, which needs no permission."""
    if os.name == "nt":
        import _winapi
        _winapi.CreateJunction(str(target), str(link))
    else:
        link.symlink_to(target, target_is_directory=True)


class CanonOutOfGitTest(unittest.TestCase):
    """T38: what /canon writes under .flow/ stays out of git; what the author writes there does not."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        git(self.root, "init", "-q")
        (self.root / "app.py").write_text("x = 1\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def canon(self):
        flow = self.root / ".flow"
        canon_stats.main([str(self.root), "--no-git", "--out", str(flow / "canon" / "2026-12-17.json"),
                          "--history", str(flow / "canon-history.jsonl")])

    def status(self):
        return subprocess.run(["git", "-C", str(self.root), "status", "--porcelain", "-uall"],
                              capture_output=True, text=True, check=True).stdout

    def exclude(self):
        return (self.root / ".git" / "info" / "exclude").read_text(encoding="utf-8")

    def test_canon_reports_stay_out_of_git(self):
        self.canon()
        (self.root / ".flow" / "canon" / "2026-12-17.md").write_text("# report\n", encoding="utf-8")
        self.assertNotIn(".flow", self.status())
        self.assertFalse((self.root / ".gitignore").exists())

    def test_the_authors_layers_toml_stays_in_git(self):
        self.canon()
        (self.root / ".flow" / "layers.toml").write_text('order = ["a"]\n', encoding="utf-8")
        self.assertIn(".flow/layers.toml", self.status())

    def test_a_second_run_adds_no_line(self):
        self.canon()
        self.canon()
        self.assertEqual(self.exclude().count("/.flow/canon/\n"), 1)
        self.assertEqual(self.exclude().count("/.flow/canon-history.jsonl\n"), 1)

    def test_a_repo_reached_through_a_link_stays_out_of_git_too(self):
        # the temporary folder of a Mac is one: /var is a link to /private/var, and git answers with the second
        with tempfile.TemporaryDirectory() as d:
            real, link = self.root, Path(d) / "link"
            link_folder(link, real)
            self.root = link
            try:
                self.canon()
                self.canon()
                self.assertNotIn(".flow", self.status())
                self.assertEqual(self.exclude().count("/.flow/canon/\n"), 1)
            finally:
                self.root = real
                os.rmdir(link) if os.name == "nt" else link.unlink()

    def test_a_repo_with_an_accent_in_its_path_stays_out_of_git_too(self):
        # H17: on Windows the path git answered was read in the code page of the machine
        root, self.root = self.root, self.root / "Área José"
        self.root.mkdir()
        git(self.root, "init", "-q")
        try:
            self.canon()
            self.assertNotIn(".flow", self.status())
        finally:
            self.root = root

    def test_outside_a_repo_writes_nothing(self):
        with tempfile.TemporaryDirectory() as bare:
            out = Path(bare) / ".flow" / "canon" / "x.json"
            out.parent.mkdir(parents=True)
            out.write_text("{}", encoding="utf-8")
            self.assertIsNone(canon_stats.keep_out_of_git(str(out)))
            self.assertEqual(sorted(p.name for p in Path(bare).iterdir()), [".flow"])


class FileExcessTest(unittest.TestCase):
    """F54: C5 sums how far each source file goes past 4k tokens, so splitting one is never a loss."""

    def test_c5_sums_how_far_each_file_goes_past_4k(self):
        self.assertEqual(canon.stats.file_excess([500, 4000, 4100, 9000]), 5100)
        self.assertEqual(canon.stats.file_excess([]), 0)

    def test_splitting_a_file_lowers_the_c5(self):
        whole, split = [19000], [14000, 5000]
        self.assertEqual((canon.stats.file_excess(whole), canon.stats.file_excess(split)), (15000, 11000))
        count = lambda ts: sum(t > 4000 for t in ts)
        self.assertEqual(count(split) - count(whole), 1, "the count it replaced called the split worse")

    def test_the_excess_of_a_repo_is_of_its_source_files_and_not_of_its_tests(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "tests").mkdir()
            (Path(d) / "big.py").write_text("x = 1\n" * 4000, encoding="utf-8", newline="\n")
            (Path(d) / "tests" / "test_big.py").write_text("x = 1\n" * 4000, encoding="utf-8", newline="\n")
            s = canon_stats.analyze(d, use_git=False)["summary"]
        self.assertEqual((s["file_excess_over_4k_tokens"], s["files_over_4k_tokens"]), (2000, 1))


class ComplexityExcessTest(unittest.TestCase):
    """T36: C4 sums how far each function goes past McCabe's 10, so splitting one is seen."""

    def test_c4_sums_how_far_each_function_goes_past_10(self):
        funcs = [{"complexity": c} for c in (3, 10, 12, 15)]
        self.assertEqual(canon.stats.complexity_excess(funcs), 7)

    def test_splitting_a_function_lowers_the_c4(self):
        whole = [{"complexity": 30}]
        split = [{"complexity": 9}] * 3
        self.assertEqual((canon.stats.complexity_excess(whole), canon.stats.complexity_excess(split)), (20, 0))
        count = lambda fs: sum(f["complexity"] > 10 for f in fs)
        self.assertEqual(count(whole) - count(split), 1, "the count it replaced moves by one only")


GOLDEN = "canon_analyze.json"

# T30: an example Python repo that reaches every section of analyze (graph, packages, cycles, SDP, layers,
# tests, dead code, history), with a fixed author and date, so its output can be recorded.
EXAMPLE = {
    "app/__init__.py": "",
    "app/core/__init__.py": "",
    "app/core/model.py": "from . import rules\n\n\ndef price(x):\n    return rules.tax(x) + 1\n",
    "app/core/rules.py": ("from .model import price\nfrom app.util.fmt import money\n\n\ndef tax(x):\n"
                          "    if x > 10:\n        return x * 2\n    return x\n\n\ndef show(x):\n"
                          "    return money(price(x))\n"),
    "app/core/legacy.py": "def old_tax(x):\n    return x * 3\n",
    "app/core/zones.py": "def zone(x):\n" + "".join(f"    if x == {i}:\n        return {i}\n" for i in range(11)) + "    return -1\n",
    "app/db/__init__.py": "",
    "app/db/store.py": ("from app.core.model import price\n\n\ndef save(x):\n    for i in range(x):\n"
                        "        if i % 2 and i > 3:\n            price(i)\n        elif i:\n            pass\n"),
    "app/util/__init__.py": "",
    "app/util/fmt.py": "from app.db.store import save\nfrom app.cli import main\n\n\ndef money(x):\n    save(1)\n    return f'${x}'\n",
    "app/cli.py": "from app.db.store import save\nfrom app.core import rules\n\n\ndef main():\n    save(3)\n",
    "tests/test_model.py": "from app.core.model import price\n\n\ndef test_price():\n    assert price(1) == 2\n",
    ".flow/layers.toml": 'order = ["cli", "db", "core"]\n[layers]\ncli = ["app/cli.py"]\ndb = ["app/db/*"]\ncore = ["app/core/*"]\n',
    "README.md": "# example\n\nA shop: prices, taxes and a store.\n",
}
# After the first commit, the files each later commit touches: model and rules change together, store
# and model across packages, so co-change and the cross-package ratio (10 commits at least) have values.
EXAMPLE_COMMITS = [["app/core/model.py", "app/core/rules.py"]] * 4 + [["app/db/store.py", "app/core/model.py"]] * 4 \
    + [["app/cli.py", "app/db/store.py"], ["app/util/fmt.py", "app/core/rules.py"], ["README.md"]]


def build_example(root):
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com", GIT_COMMITTER_NAME="t",
               GIT_COMMITTER_EMAIL="t@example.com", GIT_AUTHOR_DATE="2026-01-01T12:00:00+00:00",
               GIT_COMMITTER_DATE="2026-01-01T12:00:00+00:00")

    def g(*args):
        subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, env=env)
    g("init", "-q")
    g("config", "core.autocrlf", "false")
    for rel, text in EXAMPLE.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8", newline="\n")
    g("add", "-A")
    g("commit", "-qm", "c0")
    for i, rels in enumerate(EXAMPLE_COMMITS, 1):
        for rel in rels:
            with open(root / rel, "a", encoding="utf-8", newline="\n") as f:
                f.write(f"# change {i}\n")
        g("add", "-A")
        g("commit", "-qm", f"c{i}")


def analyze_example(seed="0"):
    """analyze over the example, without what changes from run to run (the folder, the time). It runs in
    its own process, with the hash seed given: the order of a set follows it, and the version of Python."""
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        build_example(root)
        out = subprocess.run([sys.executable, str(ROOT / "skills" / "canon" / "scripts" / "canon_stats.py"),
                              str(root), "--layers", str(root / ".flow" / "layers.toml")],
                             capture_output=True, check=True, env=dict(os.environ, PYTHONHASHSEED=seed))
    data = json.loads(out.stdout.decode("utf-8"))
    for key in ("root", "name", "generated_at"):
        data.pop(key)
    return data


class AnalyzeCharacterizationTest(unittest.TestCase):
    """T30: the net under T35. The whole output of analyze over the example is recorded in tests/golden; a
    change on purpose is recorded again with FLOW_REGOLD=1."""

    @classmethod
    def setUpClass(cls):
        cls.data = analyze_example()
        if golden.REGOLD:
            golden.record(GOLDEN, json.dumps(cls.data, ensure_ascii=False, indent=1, sort_keys=True) + "\n")

    def test_analyze_gives_the_recorded_output(self):
        recorded = json.loads(golden.read(GOLDEN))
        for section in sorted(set(recorded) | set(self.data)):
            with self.subTest(section=section):
                self.assertEqual(self.data.get(section), recorded.get(section),
                                 f"analyze mudou em '{section}': {golden.HOW}")

    def test_the_output_does_not_change_with_the_hash_seed(self):
        # a tie broken by the order of a set gave one output on Python 3.10 and another on 3.13
        for seed in ("1", "2", "3"):
            with self.subTest(seed=seed):
                self.assertEqual(analyze_example(seed), self.data)

    def test_the_cycles_come_in_the_same_order_whatever_the_hash_seed(self):
        code = ("import sys; sys.path.insert(0, sys.argv[1]); from canon.graph import tarjan; "
                "e = {'a': set('bdfh'), **{x: {y} for x, y in zip('bcdefghi', 'cbedgfih')}}; print(tarjan(list('abcdefghi'), e))")
        said = {subprocess.run([sys.executable, "-c", code, str(ROOT / "skills" / "canon" / "scripts")], capture_output=True,
                               check=True, text=True, env=dict(os.environ, PYTHONHASHSEED=str(s))).stdout for s in range(6)}
        self.assertEqual(len(said), 1, said)

    def test_the_example_repo_reaches_every_section(self):
        s = self.data["summary"]
        reached = {k: s[k] for k in ("module_cycles", "package_cycles", "sdp_violations", "layer_violations",
                                     "dead_candidates", "complexity_excess_over_10", "cochange_pairs", "cross_package_commit_ratio",
                                     "propagation_cost", "closure_tokens_max", "reached_by_tests_ratio")}
        self.assertTrue(all(reached.values()), reached)


class MachinesTest(unittest.TestCase):
    """T35: analyze is machines over a board. Each one reads the entries its parameters name and writes the
    ones it declares; the pipeline orders them by those names alone."""

    @staticmethod
    def fake(name, reads, writes, out=None):
        return canon.board.Machine(name, lambda *a: dict(out if out is not None else {w: name for w in writes}),
                                   tuple(reads), tuple(writes), canon.machines.BLOCKS)

    def names(self, machines, given=()):
        return [[m.name for m in level] for level in canon.board.pipeline(machines, given)]

    def test_analyze_and_each_of_its_sections_stay_at_ten_paths_or_less(self):
        import ast
        paths = {}
        for file in CANON_FILES:
            for n in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
                if isinstance(n, ast.FunctionDef):
                    paths[n.name] = max(paths.get(n.name, 0), canon.python.complexity(n))
        for name in ["analyze", "pipeline", "run_machines"] + [m.name for m in canon_stats.MACHINES]:
            with self.subTest(function=name):
                self.assertLessEqual(paths[name], 10)

    def test_the_pipeline_of_the_canon_is_the_one_recorded(self):
        # a machine that changes what it reads or writes changes this order: on purpose, it is written again here
        self.assertEqual(self.names(canon_stats.MACHINES, canon_stats.GIVEN), [
            ["read_files"],
            ["sizes", "python_graph", "language_graphs", "duplicated_code"],
            ["whole_graph", "size_section"],
            ["source_graph", "function_measures"],
            ["module_measures", "package_measures", "programs", "test_reach", "owing_a_test", "objects"],
            ["layer_measures", "test_measures", "dead_code", "history", "other_reading"],
            ["unread"],
            ["summarize"],
            ["graph_section"],
            ["report"],
        ])

    def test_a_machine_comes_after_the_ones_that_write_what_it_reads_whatever_the_order_of_the_file(self):
        a, b, c = self.fake("a", ["x"], ["y"]), self.fake("b", ["y"], ["z"]), self.fake("c", ["x"], ["w"])
        for order in ([a, b, c], [b, a, c], [c, b, a]):
            levels = self.names(order, ["x"])
            self.assertEqual([sorted(l) for l in levels], [["a", "c"], ["b"]])
        # in one level, the order of the file
        self.assertEqual(self.names([c, b, a], ["x"])[0], ["c", "a"])

    def test_every_machine_says_which_blocks_of_the_canon_it_measures(self):
        for m in canon_stats.MACHINES:
            with self.subTest(machine=m.name):
                self.assertTrue(m.block)
                self.assertLessEqual(set(m.block), set(canon.machines.BLOCKS))

    def test_a_read_that_nobody_writes_stops_the_pipeline_before_anything_runs(self):
        with self.assertRaisesRegex(ValueError, "nobody writes q"):
            canon.board.pipeline([self.fake("a", ["x"], ["y"]), self.fake("b", ["q"], ["z"])], ["x"])

    def test_two_machines_writing_the_same_entry_stop_the_pipeline(self):
        with self.assertRaisesRegex(ValueError, "'y' is written by a and by b"):
            canon.board.pipeline([self.fake("a", ["x"], ["y"]), self.fake("b", ["x"], ["y"])], ["x"])

    def test_a_machine_that_writes_what_the_caller_gives_stops_the_pipeline(self):
        with self.assertRaisesRegex(ValueError, "'x' is written by the caller and by a"):
            canon.board.pipeline([self.fake("a", [], ["x"])], ["x"])

    def test_machines_that_wait_for_each_other_stop_the_pipeline(self):
        with self.assertRaisesRegex(ValueError, "a, b wait for each other"):
            canon.board.pipeline([self.fake("a", ["z"], ["y"]), self.fake("b", ["y"], ["z"])], [])

    def test_a_machine_that_writes_what_it_did_not_declare_stops_the_run(self):
        for out in ({"y": 1, "extra": 2}, {}):
            with self.subTest(out=out), self.assertRaisesRegex(ValueError, "a declared \\['y'\\] and wrote"):
                canon.board.run_machines([self.fake("a", ["x"], ["y"], out)], {"x": 0})

    def test_the_board_ends_with_what_was_given_and_what_each_machine_wrote(self):
        double = canon.board.Machine("double", lambda x: {"y": x * 2}, ("x",), ("y",), ("code",))
        plus = canon.board.Machine("plus", lambda y, x: {"z": y + x}, ("y", "x"), ("z",), ("code",))
        self.assertEqual(canon.board.run_machines([plus, double], {"x": 3}), {"x": 3, "y": 6, "z": 9})

    def test_pipeline_prints_one_line_per_machine_with_its_level_blocks_reads_and_writes(self):
        out = subprocess.run([sys.executable, str(ROOT / "skills" / "canon" / "scripts" / "canon_stats.py"), "--pipeline"],
                             capture_output=True, check=True, encoding="utf-8").stdout.splitlines()
        self.assertEqual(len(out), len(canon_stats.MACHINES))
        self.assertEqual(out[0], "0  read_files  [requirement, code, tests]  root, use_git -> files, languages, info, texts")
        self.assertIn("4  module_measures  [code]  src_graph, sedges, info -> ca, modules, closure_tokens, propagation, sccs", out)


class PackageTest(unittest.TestCase):
    """T87: the canon is a package. The board knows nothing of what is measured, a machine is one object, each
    file is small enough to be read whole, and the files depend on each other in one direction."""

    def test_a_machine_is_one_object_that_runs_as_the_function_it_holds(self):
        import dataclasses
        sizes = canon.machines.reading.sizes
        self.assertIsInstance(sizes, canon.board.Machine)
        self.assertEqual((sizes.name, sizes.reads, sizes.writes, sizes.block),
                         ("sizes", ("info",), ("by_kind", "langs", "src_tokens"), canon.machines.BLOCKS))
        info = {"a.py": {"kind": "source", "lines": 2, "tokens": 9}}
        self.assertEqual(sizes(info), sizes.run(info))
        self.assertEqual(sizes(info)["src_tokens"], [9])
        with self.assertRaises(dataclasses.FrozenInstanceError):
            sizes.writes = ("by_kind",)

    def test_a_machine_is_called_with_names_as_the_function_it_holds(self):
        # found by the hostile review of T87: sizes(info=...) raised, and sizes.run(info=...) did not
        sizes = canon.machines.reading.sizes
        info = {"a.py": {"kind": "source", "lines": 2, "tokens": 9}}
        self.assertEqual(sizes(info=info), sizes.run(info=info))

    def test_a_machine_made_by_hand_with_lists_is_as_frozen_as_one_of_the_decorator(self):
        # found by the hostile review of T87: only the decorator made tuples, so a list could change after the order was set
        m = canon.board.Machine("a", lambda x: {"y": x}, ["x"], ["y"], ["code"])
        self.assertEqual((m.reads, m.writes, m.block), (("x",), ("y",), ("code",)))
        self.assertEqual(canon.board.run_machines([m], {"x": 1}), {"x": 1, "y": 1})

    def test_every_machine_of_the_package_is_in_the_list_and_only_once(self):
        import importlib
        files = sorted(f.stem for f in (SCRIPTS / "canon" / "machines").glob("*.py") if f.stem != "__init__")
        self.assertGreaterEqual(len(files), 5)
        found = [v for f in files for v in vars(importlib.import_module("canon.machines." + f)).values()
                 if isinstance(v, canon.board.Machine)]
        self.assertEqual(sorted(m.name for m in found), sorted(m.name for m in canon_stats.MACHINES))
        self.assertEqual(len(canon_stats.MACHINES), len({m.name for m in canon_stats.MACHINES}))

    def test_the_board_knows_nothing_of_the_canon(self):
        import ast
        tree = ast.parse((SCRIPTS / "canon" / "board.py").read_text(encoding="utf-8"))
        imported = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        imported |= {("." * n.level) + (n.module or "") for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        self.assertEqual(imported, {"dataclasses", "typing"})

    def test_the_command_line_finds_its_package_from_any_folder_and_with_the_safe_path(self):
        # the package is found beside the script, not through the path Python happens to build
        safe = ["-P"] if sys.version_info >= (3, 11) else []
        with tempfile.TemporaryDirectory() as elsewhere:
            for flags in ([], safe):
                with self.subTest(flags=flags):
                    out = subprocess.run([sys.executable, *flags, str(SCRIPTS / "canon_stats.py"), "--pipeline"],
                                         capture_output=True, encoding="utf-8", cwd=elsewhere)
                    self.assertEqual((out.returncode, len(out.stdout.splitlines())), (0, len(canon_stats.MACHINES)), out.stderr)

    def test_the_command_line_lists_the_machines_and_holds_no_measure(self):
        import ast
        tree = ast.parse((SCRIPTS / "canon_stats.py").read_text(encoding="utf-8"))
        self.assertEqual({n.name for n in tree.body if isinstance(n, ast.FunctionDef)},
                         {"analyze", "main", "history_line", "keep_out_of_git"})

    def test_no_file_of_the_canon_passes_4k_tokens(self):
        self.assertGreater(len(CANON_FILES), 10)
        for file in CANON_FILES:
            with self.subTest(file=file.relative_to(SCRIPTS).as_posix()):
                self.assertLessEqual(canon.stats.tokens(file.read_text(encoding="utf-8")), 4000)

    def test_the_files_of_the_canon_depend_on_each_other_in_one_direction(self):
        layers = ROOT / ".flow" / "layers.toml"
        order, globs = canon.layers.load_layers(str(layers))
        for file in CANON_FILES:
            rel = file.relative_to(ROOT).as_posix()
            self.assertIsNotNone(canon.layers.layer_of(rel, order, globs), f"{rel} has no layer")
        found = canon_stats.analyze(str(ROOT), str(layers))
        self.assertEqual(found["layers"]["violation_list"], [])
        self.assertEqual((found["summary"]["module_cycles"], found["graph"]["package_cycles"]), (0, []))


if __name__ == "__main__":
    unittest.main()
