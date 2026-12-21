"""A folder of Flow that was moved after it was installed: its links point nowhere. Uninstalling from the new place
takes them out, and the hook with them: no other folder of Flow owns them, and nothing else will ever remove them."""
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_install as ti  # noqa: E402


class UninstallMovedFolderTest(ti.FromGitHub):
    def run_installer(self, folder, *args):
        command = (["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(folder / "install.ps1")]
                   if ti.WINDOWS else ["sh", str(folder / "install.sh")])
        return subprocess.run([*command, *args], env=self.env, cwd=self.dir, capture_output=True, text=True,
                              check=True).stdout

    def setUp(self):
        super().setUp()
        self.skills = self.home / ".claude" / "skills"
        self.settings = self.home / ".claude" / "settings.json"
        before = self.dir / "Downloads" / "Flow"
        shutil.copytree(self.remote, before, ignore=shutil.ignore_patterns(".git"))
        self.run_installer(before)
        self.folder = self.dir / "Projects" / "Flow"
        self.folder.parent.mkdir()
        before.rename(self.folder)

    def nowhere(self):
        return sorted(p.name for p in self.skills.iterdir() if os.path.lexists(p) and not p.exists())

    def test_the_setup_a_moved_folder_leaves_links_that_point_nowhere_and_installing_again_moves_them(self):
        self.assertIn("flow", self.nowhere())
        self.run_installer(self.folder)
        self.assertEqual(self.nowhere(), [])
        self.assertEqual((self.skills / "flow").resolve(), self.folder / "skills" / "flow")

    def test_uninstalling_from_the_new_place_leaves_no_link_that_points_nowhere_and_no_hook_of_a_script_that_is_gone(self):
        out = self.run_installer(self.folder, "-Uninstall" if ti.WINDOWS else "--uninstall")
        self.assertEqual(self.nowhere(), [], "links to a folder that is gone stayed, as the links of another folder:\n" + out)
        self.assertNotIn("update.py", self.settings.read_text(encoding="utf-8") if self.settings.is_file() else "",
                         "the hook stayed, and the script it runs is behind a link that points nowhere")


if __name__ == "__main__":
    unittest.main()
