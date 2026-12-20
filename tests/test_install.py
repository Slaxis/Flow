"""Flow from GitHub: one line installs it (F73), and it keeps itself up to date (F50)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WINDOWS = sys.platform == "win32"


class FromGitHub(unittest.TestCase):
    """A remote with Flow in it, and a home of its own: nothing here reads the network or the real home."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name).resolve()
        self.remote, self.home = self.dir / "remote", self.dir / "a home"
        self.clone = self.home / ".claude" / "flow"
        self.home.mkdir()
        self.remote.mkdir()
        shutil.copytree(REPO / "skills", self.remote / "skills", ignore=shutil.ignore_patterns("__pycache__"))
        for name in ("install.ps1", "install.sh", ".gitattributes", ".gitignore"):
            shutil.copy(REPO / name, self.remote / name)
        self.git(self.remote, "init", "-q", "-b", "main")
        self.release("1.0.0")
        self.env = {**os.environ, "USERPROFILE": str(self.home), "HOME": str(self.home),
                    "FLOW_REPO": self.remote.as_uri(), "FLOW_HOME": ""}

    def git(self, repo, *args):
        run = subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *args],
                             capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(run.returncode, 0, run.stderr)
        return run.stdout.strip()

    def release(self, version, tag=True):
        (self.remote / "skills" / "flow" / "VERSION").write_text(version + "\n", encoding="utf-8", newline="\n")
        self.git(self.remote, "add", "-A")
        self.git(self.remote, "commit", "-qm", version)
        if tag:
            self.git(self.remote, "tag", "-a", f"v{version}", "-m", version)

    def one_line(self):
        """What the README tells to paste, with the script read from this repo instead of the network."""
        if WINDOWS:
            line = f"Get-Content -Raw '{REPO / 'install.ps1'}' | iex; \"after: $ErrorActionPreference\""
            return subprocess.run(["powershell", "-NoProfile", "-Command", line], env=self.env, cwd=self.dir,
                                  capture_output=True, text=True)
        return subprocess.run(["sh"], input=(REPO / "install.sh").read_text(encoding="utf-8"), env=self.env,
                              cwd=self.dir, capture_output=True, text=True)

    def installed(self):
        return (self.home / ".claude" / "skills" / "flow" / "VERSION").read_text(encoding="utf-8").strip()


class OneLineTest(FromGitHub):
    def test_one_line_installs_flow_from_github_and_the_same_line_brings_the_next_version(self):
        out = self.one_line()
        self.assertEqual(self.installed(), "1.0.0", out.stderr)
        self.assertEqual((self.home / ".claude" / "skills" / "flow").resolve(), self.clone / "skills" / "flow")
        self.assertIn("Flow 1.0.0 in", out.stdout)
        if WINDOWS:
            self.assertIn("after: Continue", out.stdout, "the user's terminal keeps its own settings")
        self.release("1.1.0")
        self.one_line()
        self.assertEqual(self.installed(), "1.1.0")

    def test_one_line_never_touches_a_folder_that_is_not_flow(self):
        self.clone.mkdir(parents=True)
        (self.clone / "mine.txt").write_text("mine")
        out = self.one_line()
        self.assertIn("is not a clone of Flow", " ".join(out.stderr.split()))
        self.assertEqual([p.name for p in self.clone.iterdir()], ["mine.txt"])
        self.assertFalse((self.home / ".claude" / "skills").exists())

    @unittest.skipIf(WINDOWS, "a pipe cut halfway is how curl | sh fails")
    def test_a_download_cut_halfway_installs_nothing(self):
        text = (REPO / "install.sh").read_text(encoding="utf-8")
        out = subprocess.run(["sh"], input=text[:text.index("# The last lines")], env=self.env, cwd=self.dir,
                             capture_output=True, text=True)
        self.assertEqual(out.stdout, "")
        self.assertFalse((self.home / ".claude").exists())


if __name__ == "__main__":
    unittest.main()
