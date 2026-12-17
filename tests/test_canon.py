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
sys.path.insert(0, str(ROOT / "skills" / "canon" / "scripts"))
import canon_stats  # noqa: E402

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
        langs = canon_stats.load_languages(str(self.root))
        texts = {r: (self.root / r).read_text(encoding="utf-8") for r in files}
        fileset = set(files)
        out = {}
        for lang in langs:
            rels = [r for r in texts if os.path.splitext(r)[1] in lang["extensions"]]
            if rels:
                a = canon_stats.lang_analyze(lang, str(self.root), rels, texts, fileset)
                for v, ws in a["edges"].items():
                    out.setdefault(v, set()).update(ws)
        return out

    def test_a_language_file_makes_its_extension_source_code(self):
        langs = canon_stats.load_languages()
        self.assertEqual(canon_stats.classify("game/player.gd", langs), "source")
        self.assertEqual(canon_stats.classify("tests/test_player.gd", langs), "test")
        self.assertEqual(canon_stats.classify("game/test_player.gd", langs), "test")
        self.assertEqual(canon_stats.classify("game/player.tscn", langs), "other")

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
        langs = {l["name"]: l for l in canon_stats.load_languages(str(self.root))}
        self.assertIn(".claude/canon/languages", langs["gdscript"]["source_file"])
        self.assertIn("javascript", langs)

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
        for i in range(canon_stats.MIN_MULTI_COMMITS):
            if i == canon_stats.MIN_MULTI_COMMITS - 1:
                self.assertIsNone(self.run_canon(use_git=True)["summary"]["cross_package_commit_ratio"])
            self.write({"a/x.gd": f"var v = {i}\n", "b/y.gd": f"var v = {i}\n"})
            git(self.root, "add", "-A")
            git(self.root, "commit", "-qm", f"c{i}")
        self.assertEqual(self.run_canon(use_git=True)["summary"]["cross_package_commit_ratio"], 1.0)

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
            with_it = canon_stats.load_layers(str(path))
            saved = sys.modules.get("tomllib")
            sys.modules["tomllib"] = None  # import tomllib now raises ImportError, as on 3.10
            try:
                without = canon_stats.load_layers(str(path))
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
        text = (ROOT / "skills" / "canon" / "scripts" / "canon_stats.py").read_text(encoding="utf-8")
        self.assertNotRegex(text, r"(?m)^import tomllib")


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

    def test_outside_a_repo_writes_nothing(self):
        with tempfile.TemporaryDirectory() as bare:
            out = Path(bare) / ".flow" / "canon" / "x.json"
            out.parent.mkdir(parents=True)
            out.write_text("{}", encoding="utf-8")
            self.assertIsNone(canon_stats.keep_out_of_git(str(out)))
            self.assertEqual(sorted(p.name for p in Path(bare).iterdir()), [".flow"])


if __name__ == "__main__":
    unittest.main()
