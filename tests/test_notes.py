"""F212: `/note` keeps a loose note, word for word, until a triage takes it."""
import json
import subprocess
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_flow  # noqa: E402

SKILLS = test_flow.SCRIPT.parents[2]


class NoteTest(unittest.TestCase):
    setUp, tearDown, run_flow = test_flow.FlowTest.setUp, test_flow.FlowTest.tearDown, test_flow.FlowTest.run_flow

    def note(self, text, ok=True):
        raw = text if isinstance(text, bytes) else text.encode("utf-8")
        out = subprocess.run([sys.executable, str(test_flow.SCRIPT), "--note", "-"], cwd=self.dir, capture_output=True, input=raw)
        self.assertEqual(out.returncode == 0, ok, out.stderr.decode("utf-8"))
        return (out.stdout if ok else out.stderr).decode("utf-8")

    def waiting(self):
        return json.loads(self.run_flow("--note", "--json"))["notes"]

    @property
    def file(self):
        return self.dir / ".claude" / "flow-notes" / "notes.jsonl"

    def test_a_note_is_kept_word_for_word_with_the_version_and_the_time(self):
        for text in ("o pulo tá pesado", 'aspas "duplas" e \'simples\', `crase`, $HOME, $1, %PATH%, \\n', "--no-hostile é uma palavra",
                     "\nduas linhas\n\n  e a terceira", "🌊 emoji e a\u2028quebra"):
            with self.subTest(text):
                self.assertIn("anotado", self.note(text + "\n"))
                last = self.waiting()[-1]
                self.assertEqual(last["text"], text)
                self.assertEqual(last["version"], "0.2.0")
                self.assertRegex(last["at"], r"^\d{4}-\d\d-\d\dT")
        self.assertEqual(len({n["id"] for n in self.waiting()}), 5)

    def test_the_answer_and_the_header_say_how_many_wait(self):
        self.assertNotIn("📝", self.run_flow())
        self.assertIn("1 nota esperando", self.note("uma"))
        self.assertIn("2 notas esperando", self.note("outra"))
        self.assertIn("📝 2 notas esperando", self.run_flow())
        listed = self.run_flow("--note")
        self.assertIn("uma", listed)
        self.assertIn("outra", listed)

    def test_a_note_changes_neither_the_plan_nor_the_satisfaction_nor_the_repo(self):
        before = self.run_flow("--json")
        self.note("tudo errado")
        self.assertEqual(self.run_flow("--json"), before)
        self.assertFalse((self.dir / ".claude" / "flow-ledger.jsonl").exists())
        seen = subprocess.run(["git", "status", "--porcelain"], cwd=self.dir, capture_output=True, text=True).stdout
        self.assertEqual(seen, "", "a build underway sees no change")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.dir, capture_output=True, text=True, encoding="utf-8", check=True).stdout

    def test_git_never_sees_a_note_whatever_the_repo_ignores(self):
        """Found by the hostile review: .git/info/exclude came after the first note, and lost to the repo's own .gitignore."""
        self.git("switch", "-qc", "feature/F1")
        for name, rule in (("ignored on this branch only", "*.jsonl\n"), ("an allow-list", "/*\n!/.gitignore\n!/docs/\n!/.claude/\n!/.claude/**\n")):
            with self.subTest(name):
                (self.dir / ".gitignore").write_text(rule)
                self.git("add", "-A")
                self.git("commit", "-qm", name)
                self.note("uma")
                self.assertEqual(self.git("status", "--porcelain", "-uall"), "")
        self.git("switch", "-q", "dev")
        self.assertEqual(self.git("status", "--porcelain", "-uall"), "")

    def test_the_folder_ignores_itself_before_the_first_note_is_in_it(self):
        sys.path.insert(0, str(test_flow.SCRIPT.parent))
        from project import notes
        seen = []
        real = notes.append_line
        with mock.patch.object(notes, "append_line", lambda path, line: (real(path, line), seen.append(self.git("status", "--porcelain", "-uall")))):
            notes.keep_note(SimpleNamespace(home=self.dir), "0.2.0", b"uma")
        self.assertEqual(seen, [""])

    def test_the_triage_takes_the_notes_it_read_and_one_that_came_meanwhile_waits(self):
        self.note("primeira")
        self.note("segunda")
        read = ",".join(n["id"] for n in self.waiting())
        self.note("chegou no meio")
        self.run_flow("--notes", "0.2.0", "--fates", "added=2", "--kinds", "expansion=2", "--loose", read)
        self.assertEqual([n["text"] for n in self.waiting()], ["chegou no meio"])
        self.assertIn("📝 1 nota esperando", self.run_flow())

    def test_a_triage_that_names_a_note_not_waiting_writes_nothing(self):
        self.note("uma")
        out = subprocess.run([sys.executable, str(test_flow.SCRIPT), "--notes", "0.2.0", "--fates", "added=1", "--kinds", "expansion=1",
                              "--loose", "nope"], cwd=self.dir, capture_output=True)
        self.assertNotEqual(out.returncode, 0)
        self.assertFalse((self.dir / ".claude" / "flow-ledger.jsonl").exists())
        self.assertEqual(len(self.waiting()), 1)

    def test_an_empty_note_and_one_in_another_encoding_are_refused(self):
        self.note("  \n", ok=False)
        self.note("ação".encode("cp1252"), ok=False)
        self.assertFalse(self.file.exists())

    def test_a_damaged_line_loses_no_other_note_and_is_named(self):
        self.note("uma")
        self.note("outra")
        raw = self.file.read_bytes().rstrip(b"\n")
        self.file.write_bytes(b"\xef\xbb\xbf" + raw.split(b"\n")[0] + b'\n{"id": 3, "text": null}\n\xff\n' + raw.split(b"\n")[1])
        self.assertEqual([n["text"] for n in self.waiting()], ["uma", "outra"])
        self.assertIn("(2, 3)", self.run_flow())
        self.note("depois")
        self.assertEqual([n["text"] for n in self.waiting()], ["uma", "outra", "depois"])

    def test_the_skill_keeps_the_note_and_the_triage_and_the_close_read_them(self):
        text = {n: (SKILLS / n / "SKILL.md").read_text(encoding="utf-8") for n in ("note", "test-notes", "release")}
        self.assertIn("--note -", text["note"])
        self.assertIn("never", text["note"])
        self.assertIn("--note --json", text["test-notes"])
        self.assertIn("--loose", text["test-notes"])
        self.assertIn("--note", text["release"])


if __name__ == "__main__":
    unittest.main()
