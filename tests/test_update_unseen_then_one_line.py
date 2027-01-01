"""F134: Flow updated itself and nobody typed a command of Flow yet; then the one line of the README brought a newer
version (the check is once a day, so a release of the same day only comes by hand). The first command of Flow after
that still opens with what changed: the update it kept is of this folder, and nobody saw it."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_install as ti  # noqa: E402
import test_flow as tf  # noqa: E402


class UnseenUpdateThenOneLineTest(ti.FromGitHub):
    def setUp(self):
        super().setUp()
        self.state = self.home / ".claude" / "flow-update.json"
        self.scripts = self.home / ".claude" / "skills" / "flow" / "scripts"  # the link, as the hook and the skills run it
        self.project = self.dir / "project"
        (self.project / ".claude").mkdir(parents=True)
        (self.project / "docs").mkdir()
        (self.project / ".claude" / "flow.json").write_text(json.dumps({
            "title": "Test", "ids": "F", "version": "version.txt", "git": False, "language": "en"}))
        (self.project / "version.txt").write_text('version = "0.2.0"\n')
        (self.project / "docs" / "ROADMAP.md").write_text(tf.ROADMAP)
        (self.project / "docs" / "CHECKLIST.md").write_text(tf.CHECKLIST)

    def run_script(self, name, *args, cwd=None):
        out = subprocess.run([sys.executable, str(self.scripts / name), *args], env=self.env, cwd=cwd or self.dir,
                             capture_output=True, text=True, encoding="utf-8")
        self.assertEqual((out.returncode, out.stderr), (0, ""))
        return out.stdout

    def another_day(self):
        state = json.loads(self.state.read_text(encoding="utf-8"))
        self.state.write_text(json.dumps({**state, "checked": "2000-01-01"}), encoding="utf-8")

    def release_with_its_row(self, version, *versions):
        rows = "".join(f"| {v} | F1 | what {v} brought |\n" for v in versions)
        (self.remote / "docs").mkdir(exist_ok=True)
        (self.remote / "docs" / "CHANGES.md").write_text("| Version | Ids | What you see |\n|---|---|---|\n" + rows,
                                                         encoding="utf-8", newline="\n")
        self.release(version)

    def test_an_update_nobody_saw_is_still_told_by_the_first_header_after_the_one_line_brought_a_newer_version(self):
        self.one_line()
        self.assertEqual(self.run_script("update.py"), "", "the first session: nothing new")
        self.release_with_its_row("1.1.0", "1.1.0", "1.0.0")
        self.another_day()
        self.assertIn("1.0.0 → 1.1.0", json.loads(self.run_script("update.py"))["systemMessage"])
        self.assertEqual(json.loads(self.state.read_text(encoding="utf-8"))["changed"], {"from": "1.0.0", "to": "1.1.0"},
                         "the update is kept for the first header")
        self.release_with_its_row("1.2.0", "1.2.0", "1.1.0", "1.0.0")
        self.one_line()  # "the same line brings the next version"
        self.assertEqual(self.installed(), "1.2.0")
        first = self.run_script("flow.py", cwd=self.project).splitlines()
        self.assertTrue(first[0].startswith("🆕"), f"the first command of Flow after the update opens with: {first[0]}")
        self.assertIn("- **1.1.0** · what 1.1.0 brought", first, "the row of the update nobody saw")


if __name__ == "__main__":
    unittest.main()
