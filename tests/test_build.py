"""scripts/build.py on a throwaway repo: it packs only a clean, green, scanned commit."""
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
import zlib
from pathlib import Path

BUILD = Path(__file__).resolve().parents[1] / "scripts" / "build.py"
GREEN = "import unittest\n\nclass T(unittest.TestCase):\n    def test_ok(self):\n        pass\n"
RED = "import unittest\n\nclass T(unittest.TestCase):\n    def test_no(self):\n        self.fail('red')\n"


def sh(cwd, *args):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True)



def chunk(kind, data):
    return len(data).to_bytes(4, "big") + kind + data + zlib.crc32(kind + data).to_bytes(4, "big")


def png(*extra, after=b"", pixels=None):
    """A picture of one gray line whose pixels, stored as they are, spell the term by chance."""
    row = b"\0 secretco "
    size = (len(row) - 1).to_bytes(4, "big") + (1).to_bytes(4, "big")
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", size + b"\x08\0\0\0\0") + b"".join(chunk(*e) for e in extra)
            + chunk(b"IDAT", zlib.compress(row, 0) if pixels is None else pixels) + chunk(b"IEND", b"") + after)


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

    def commit_picture(self, data):
        (self.repo / "wave.png").write_bytes(data)
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-qm", "a picture")

    def test_letters_that_meet_by_chance_in_the_pixels_of_a_picture_stop_nothing(self):
        self.assertIn(b" secretco ", png())
        self.commit_picture(png())
        out = self.build()
        self.assertEqual(out.returncode, 0, out.stderr)

    def test_the_build_stops_when_a_term_is_in_a_picture_outside_its_pixels(self):
        packed = zlib.compress(b"made at secretco")
        pictures = {
            "a text": png((b"tEXt", b"Author\0secretco")),
            "a compressed text": png((b"zTXt", b"Author\0\0" + packed)),
            "an international text": png((b"iTXt", b"Author\0\0\0en\0\0secretco")),
            "a compressed international text": png((b"iTXt", b"Author\0\x01\0en\0\0" + packed)),
            "a color profile": png((b"iCCP", b"p\0\0" + packed)),
            "what follows the end": png(after=b"secretco"),
            "pixels that are no pixels": png(pixels=b"secretco"),
            "bytes left after the pixels": png(pixels=zlib.compress(b"\0") + b"secretco"),
            "a picture cut short": png()[:-6],
            "a wrong checksum": png()[:-1] + b"x",
        }
        for where, data in pictures.items():
            with self.subTest(where):
                self.commit_picture(data)
                self.assert_stopped(self.build(), "wave.png")
                sh(self.repo, "git", "reset", "-q", "--hard", "HEAD~1")
                sh(self.repo, "git", "reflog", "expire", "--expire=now", "--all")

    def test_the_build_stops_when_an_accented_term_is_in_the_text_of_a_picture(self):
        (self.repo / ".claude" / "scan-terms.txt").write_text("caf\u00e9co\n", encoding="utf-8")
        said = "caf\u00e9co".encode("latin-1")
        for data in (png((b"tEXt", b"Author\0" + said)), png((b"zTXt", b"Author\0\0" + zlib.compress(said)))):
            self.commit_picture(data)
            self.assert_stopped(self.build(), "wave.png")
            sh(self.repo, "git", "reset", "-q", "--hard", "HEAD~1")
            sh(self.repo, "git", "reflog", "expire", "--expire=now", "--all")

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

    def test_a_green_suite_that_warns_with_an_accent_still_builds(self):
        """T104: a Python with no console writes in the code page of the machine, not in UTF-8."""
        warns = GREEN.replace("        pass", "        import sys\n        sys.stderr.buffer.write(b'aten\\xe7\\xe3o\\n')")
        self.commit("tests/test_ok.py", warns)
        out = self.build()
        self.assertEqual(out.returncode, 0, out.stderr)

    def test_a_red_suite_with_an_accent_in_its_message_says_why(self):
        """Found by the hostile review of T78 (F141), settled by T104."""
        self.commit("tests/test_ok.py", RED.replace("'red'", "'n\\u00e3o passou'"))
        self.assert_stopped(self.build(), "the suite is red")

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
