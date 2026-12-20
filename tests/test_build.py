"""scripts/build.py on a throwaway repo: it packs only a clean, green, scanned commit."""
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

BUILD = Path(__file__).resolve().parents[1] / "scripts" / "build.py"
GREEN = "import unittest\n\nclass T(unittest.TestCase):\n    def test_ok(self):\n        pass\n"
RED = "import unittest\n\nclass T(unittest.TestCase):\n    def test_no(self):\n        self.fail('red')\n"


def sh(cwd, *args):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True)


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        (self.repo / "skills" / "flow").mkdir(parents=True)
        (self.repo / "skills" / "flow" / "VERSION").write_text("1.2.3\n")
        (self.repo / "tests").mkdir()
        (self.repo / "tests" / "test_ok.py").write_text(GREEN)
        (self.repo / "README.md").write_text("a clean readme\n")
        (self.repo / ".gitignore").write_text("/.claude/scan-terms.txt\n/dist/\n__pycache__/\n")
        (self.repo / ".claude").mkdir()
        self.set_terms("# a comment\nsecretco\n")
        for args in (["git", "init", "-q", "-b", "main"], ["git", "config", "user.email", "t@t"],
                     ["git", "config", "user.name", "t"], ["git", "add", "-A"], ["git", "commit", "-qm", "base"]):
            sh(self.repo, *args)

    def tearDown(self):
        self.tmp.cleanup()

    def set_terms(self, text):
        (self.repo / ".claude" / "scan-terms.txt").write_text(text)

    def commit(self, name, text, message="change"):
        (self.repo / name).write_text(text)
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-qm", message)

    def build(self, **env):
        return subprocess.run([sys.executable, str(BUILD), "--repo", str(self.repo)], capture_output=True,
                              text=True, encoding="utf-8", env={**os.environ, "FLOW_BROWSER": "none", **env})

    def assert_stopped(self, out, why):
        self.assertNotEqual(out.returncode, 0, out.stdout)
        self.assertIn(why, out.stderr)
        self.assertEqual(list((self.repo / "dist").glob("*.zip")) if (self.repo / "dist").exists() else [], [])

    def test_the_build_writes_one_zip_named_by_the_version(self):
        (self.repo / "dist").mkdir()
        (self.repo / "dist" / "flow-1.2.2.zip").write_text("old")
        out = self.build()
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual([p.name for p in (self.repo / "dist").glob("*.zip")], ["flow-1.2.3.zip"])
        with zipfile.ZipFile(self.repo / "dist" / "flow-1.2.3.zip") as z:
            self.assertIn("flow-1.2.3/README.md", z.namelist())
            self.assertNotIn("flow-1.2.3/.claude/scan-terms.txt", z.namelist())

    def test_the_build_leaves_the_pages_to_send_beside_the_zip(self):
        (self.repo / "research").mkdir()
        (self.repo / "research" / "canon-theory-folha.html").write_text("<p>a folha</p>\n")
        self.commit("flow-cheat-sheet.html", "<p>a cola</p>\n")
        out = self.build()
        self.assertEqual(out.returncode, 0, out.stderr)
        dist = self.repo / "dist"
        self.assertEqual((dist / "flow-cheat-sheet.html").read_text(), "<p>a cola</p>\n")
        self.assertEqual((dist / "flow-canon-theory.html").read_text(), "<p>a folha</p>\n")
        self.assertIn("no browser: no flow-cheat-sheet.png", out.stdout)

    def test_the_build_stops_without_the_list_of_terms(self):
        (self.repo / ".claude" / "scan-terms.txt").unlink()
        self.assert_stopped(self.build(), "nothing is built")

    def test_the_build_stops_when_a_term_is_in_the_tree(self):
        self.commit("notes.md", "made at SecretCo, line two\n")
        self.assert_stopped(self.build(), "notes.md:1")

    def test_the_build_stops_when_a_term_is_in_an_old_commit(self):
        self.commit("notes.md", "made at secretco\n")
        self.commit("notes.md", "made here\n")
        self.assert_stopped(self.build(), "notes.md:1")

    def test_the_build_stops_when_a_term_is_in_a_commit_message(self):
        self.commit("notes.md", "fine\n", message="port the secretco skills")
        self.assert_stopped(self.build(), "message or author")

    def test_the_build_stops_when_a_term_is_in_a_path_an_old_file_had(self):
        (self.repo / "docs").mkdir()
        self.commit("docs/secretco.md", "fine\n")
        sh(self.repo, "git", "mv", "docs/secretco.md", "docs/plain.md")
        sh(self.repo, "git", "commit", "-qm", "renamed")
        self.assert_stopped(self.build(), "path docs/secretco.md")

    def test_the_build_stops_when_a_term_is_in_the_committer(self):
        sh(self.repo, "git", "config", "user.email", "me@secretco.com")
        sh(self.repo, "git", "commit", "-q", "--allow-empty", "-m", "fine", "--author", "t <t@t>")
        self.assert_stopped(self.build(), "message or author")

    def test_the_build_stops_when_a_term_is_in_a_tag_or_in_the_name_of_a_branch(self):
        sh(self.repo, "git", "tag", "-a", "v1", "-m", "for secretco")
        self.assert_stopped(self.build(), "ref v1 ")
        sh(self.repo, "git", "tag", "-d", "v1")
        sh(self.repo, "git", "branch", "for-secretco")
        self.assert_stopped(self.build(), "ref for-secretco ")

    def test_the_build_stops_on_a_dirty_tree(self):
        (self.repo / "README.md").write_text("changed, not committed\n")
        self.assert_stopped(self.build(), "not committed")

    def test_the_build_stops_on_a_red_suite(self):
        self.commit("tests/test_ok.py", RED)
        self.assert_stopped(self.build(), "the suite is red")


class PackageTest(unittest.TestCase):
    """The package of Flow itself, as .gitattributes leaves it."""

    def test_the_package_carries_no_empty_folder_of_what_it_leaves_out(self):
        repo = BUILD.parents[1]
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "p.zip"
            subprocess.run(["git", "archive", "--worktree-attributes", "--format=zip", "--prefix=f/", "-o", str(out),
                            "HEAD"], cwd=repo, check=True, capture_output=True)
            with zipfile.ZipFile(out) as z:
                names = z.namelist()
        empty = [n for n in names if n.endswith("/") and not any(m != n and m.startswith(n) for m in names)]
        self.assertEqual(empty, [], "a folder left out still shows, empty, in the zip")
        self.assertFalse([n for n in names if n.startswith(("f/tests/", "f/.claude/"))])


if __name__ == "__main__":
    unittest.main()
