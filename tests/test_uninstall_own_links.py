"""F74: uninstalling a folder of Flow takes out the links that folder made, and the hook with them. The links of
another folder (the new clone, after an old zip) stay, and so does the hook that updates it."""
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_install as ti  # noqa: E402


class UninstallOwnLinksTest(ti.FromGitHub):
    def run_installer(self, folder, *args):
        command = (["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(folder / "install.ps1")]
                   if ti.WINDOWS else ["sh", str(folder / "install.sh")])
        return subprocess.run([*command, *args], env=self.env, cwd=self.dir, capture_output=True, text=True,
                              check=True).stdout

    def setUp(self):
        super().setUp()
        self.old, self.new = self.dir / "Flow-old", self.dir / "Flow-new"
        for folder in (self.old, self.new):
            shutil.copytree(self.remote, folder, ignore=shutil.ignore_patterns(".git"))
            self.run_installer(folder)
        self.link = self.home / ".claude" / "skills" / "flow"
        self.uninstall = "-Uninstall" if ti.WINDOWS else "--uninstall"

    def hook(self):
        settings = self.home / ".claude" / "settings.json"
        return "update.py" in settings.read_text(encoding="utf-8") if settings.is_file() else False

    def test_the_old_folder_leaves_the_links_and_the_hook_of_the_new_one(self):
        self.assertEqual(self.link.resolve(), self.new / "skills" / "flow", "the setup: the links are of the new folder")
        self.assertTrue(self.hook(), "the setup: the hook is there")
        out = self.run_installer(self.old, self.uninstall)
        self.assertTrue(self.link.exists(), "the old folder removed the link the new one made")
        self.assertTrue(self.hook(), "the old folder removed the hook that updates the new one")
        self.assertNotIn("removed", out)
        self.assertIn(str(self.new / "skills" / "flow"), out, "it says whose the link is")

    def test_the_folder_that_made_the_links_takes_them_and_the_hook_out(self):
        out = self.run_installer(self.new, self.uninstall)
        self.assertFalse(self.link.exists())
        self.assertFalse(self.hook())
        self.assertIn("removed  flow", out)


if __name__ == "__main__":
    unittest.main()
