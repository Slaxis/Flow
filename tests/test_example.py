"""T37: the example of Flow, as the rally. tests/example is an invented workspace (the Vila: an app and the
library it uses) that reaches what flow.py reads; its git is built here with a fixed author and date, each
command of flow.py runs on it, and the output is compared with the one recorded in tests/golden/flow.

The example goes first: a feature that changes what flow.py reads or prints changes the example in the same
branch and records the output again (FLOW_REGOLD=1)."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
import golden  # noqa: E402

EXAMPLE = ROOT / "tests" / "example"
SCRIPT = ROOT / "skills" / "flow" / "scripts" / "flow.py"
STATES = ["todo", "doing", "built", "review", "dev", "done"]

# The commands that only read, per folder of the example. The ones that write (--ledger, --canon, --notes,
# --sync --fix) stay out: they would change the example itself.
READS = [[], ["--json"], ["--next"], ["--auto"], ["--auto", "--go"], ["--top", "10"], ["--sync"],
         ["--quadrant"], ["--doctor"], ["--prepare-auto"], ["--config"], ["--engine"], ["--energy"], ["--turns"], ["--leap"], ["--pack"], ["--pack", "new"], ["--map"], ["--cases"], ["--roll"], ["--roll", "2"]]
COMMANDS = {
    "app": READS + [["--brief", "A feira no bolso"], ["--brief", "P4"], ["--pack", "A feira no bolso"], ["--pack", "P4"], ["--pack", "P4", "--show"], ["--requests"], ["--engine", "--effort", "low", "--high", "attack"]],
    "lib": READS + [["--brief", "Moedas"], ["--inbox"]],
    ".": [["--workspace"], ["--project", "lib", "--next"]],
}


# The same folder driven in another mode: the app has a release ready and a test that asked a correction (F61).
IN_MANUAL = {"flow/app/manual-next.txt": ("app", ["--next"])}
# And read by who never programmed (F255): the same plan, with no canon, no S̄ and no branch.
RESULT = {f"flow/result/app/{name}.txt": ("app", args) for name, args in
          {"header": [], "next": ["--next"], "auto-go": ["--auto", "--go"], "brief-pack": ["--brief", "P4"], "leap": ["--leap"]}.items()}

# And with a version closed that `main` does not have (F256): keeping it is the next step of every screen.
UNKEPT = {f"flow/unkept/app/{name}.txt": ("app", args, cfg) for name, args, cfg in
          (("next", ["--next"], {"mode": "manual"}), ("auto", ["--auto"], {}), ("pack", ["--pack"], {}), ("result-auto", ["--auto"], {"explain": "result"}))}


# The commands that read the standard input, with what the skill would send: the split of a batch (F200).
FILES = {"F7": {"files": ["src/total.py"]}, "F8": {"files": ["src/total.py"]}, "T2": {"files": ["build.sh"]}, "F9": {"files": ["src/ideia.py"]}, "F10": {"files": ["src/nota.py"]}}
SENT = [("app", ["--split", "T2,F9,F10"]), ("app", ["--split", "T2,F9,F10,F7,F8", "--flags", "subagents,max"])]


def set_to(root: Path, folder: str, args: list[str], **cfg) -> str:
    path = root / folder / ".claude" / "flow.json"
    was = path.read_bytes()
    path.write_text(json.dumps({**json.loads(was), **cfg}), encoding="utf-8")
    try:
        return run(root, folder, args)
    finally:
        path.write_bytes(was)


def unkept(root: Path) -> dict[str, str]:
    """The app again with `main` at an empty commit, as if its last closed version had never got there."""
    g = lambda *args: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args], cwd=root / "app", check=True, capture_output=True,
                                     input=b"").stdout.decode().strip()
    was = g("rev-parse", "main")
    g("update-ref", "refs/heads/main", g("commit-tree", g("hash-object", "-t", "tree", "-w", "--stdin"), "-m", "the start"))
    try:
        return {name: set_to(root, f, a, **cfg) for name, (f, a, cfg) in UNKEPT.items()}
    finally:
        g("update-ref", "refs/heads/main", was)


def in_english(root: Path) -> dict[str, str]:
    """T80: every command again with `"language": "en"` in each project. The plan of the Vila stays as it is written,
    in Portuguese: only what Flow prints changes."""
    paths = [root / f / ".claude" / "flow.json" for f in ("app", "lib")]
    was = [p.read_bytes() for p in paths]
    for p, b in zip(paths, was):
        p.write_text(json.dumps({**json.loads(b), "language": "en"}), encoding="utf-8")
    try:
        return {name_of(f, a).replace("flow/", "flow/en/", 1): run(root, f, a) for f, cmds in COMMANDS.items() for a in cmds} \
            | {sent_name(f, a).replace("flow/", "flow/en/", 1): run(root, f, a, sent=sent_of(a)) for f, a in SENT}
    finally:
        for p, b in zip(paths, was):
            p.write_bytes(b)


def name_of(folder: str, args: list[str]) -> str:
    """The file of a command's output: flow/<folder>/<its flags>.txt, a value kept when it says which."""
    words = [a.lstrip("-") for a in args]
    if "brief" in words:
        i = words.index("brief") + 1
        words[i] = "pack" if re.fullmatch(r"P\d+(,\s*P\d+)*", args[i]) else "release"
    if args[:1] == ["--pack"] and args[1:] and args[1] != "new":
        words[1:] = ["show"] if args[-1] == "--show" else ["run"] if re.fullmatch(r"P\d+", args[1]) else ["release"]
    if "top" in words:
        del words[words.index("top") + 1]
    where = "vila" if folder == "." else folder
    return f"flow/{where}/{'-'.join(words) or 'header'}.txt"


def sent_of(args: list[str]) -> str:
    return json.dumps({i: FILES[i] for i in args[1].split(",")})


def sent_name(folder: str, args: list[str]) -> str:
    return f"flow/{folder}/split{'-max' if 'max' in args[-1] else ''}.txt"


def build_vila(root: Path) -> None:
    """The example's files in root, and the git of each project: tags for the closed releases, dev, the
    feature branches (merged or not), the app's checkout of the library at an old tag, and an rc of the library
    that the app did not move to yet."""
    shutil.copytree(EXAMPLE, root, dirs_exist_ok=True)
    date = "2026-01-01T12:00:00+00:00"
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com", GIT_COMMITTER_NAME="t",
               GIT_COMMITTER_EMAIL="t@example.com", GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)

    def g(cwd, *args):
        subprocess.run(["git", "-c", "advice.detachedHead=false", "-c", "init.defaultBranch=main", *args],
                       cwd=cwd, check=True, capture_output=True, env=env)

    def commit(cwd, msg, rel=None):
        if rel:
            (cwd / rel).parent.mkdir(parents=True, exist_ok=True)
            (cwd / rel).write_text(f"# {msg}\n", encoding="utf-8", newline="\n")
        g(cwd, "add", "-A")
        g(cwd, "commit", "-qm", msg)

    def feature(cwd, branch, rel, merge):
        g(cwd, "switch", "-qc", branch, "dev")
        commit(cwd, branch.split("/")[1], rel)
        g(cwd, "switch", "-q", "dev")
        if merge:
            g(cwd, "merge", "-q", "--no-ff", "-m", f"Merge {branch}", branch)

    for name, first, second in (("lib", "0.1.0 Somar", "F3"), ("app", "0.1.0 A lista", "F3")):
        cwd = root / name
        g(cwd, "init", "-q")
        g(cwd, "config", "core.autocrlf", "false")
        commit(cwd, first)
        g(cwd, "tag", "v0.1.0")
        commit(cwd, second, f"src/{name}_f3.py")
        g(cwd, "tag", "v0.2.0")
        g(cwd, "branch", "dev")
    lib, app = root / "lib", root / "app"
    feature(lib, "feature/F4-moeda", "src/moeda.py", merge=False)
    feature(lib, "feature/F5-cambio", "src/cambio.py", merge=True)
    feature(app, "feature/F4-guardar", "src/guardar.py", merge=True)
    feature(app, "feature/F5-sem-internet", "src/offline.py", merge=True)
    feature(app, "feature/F6-quem", "src/quem.py", merge=True)
    feature(app, "feature/T2-build", "build.sh", merge=False)
    g(app, "clone", "-q", str(lib), "vendor/lib")
    g(app / "vendor" / "lib", "checkout", "-q", "v0.1.0")
    g(lib, "tag", "v0.2.1-rc1", "dev")  # P59: an rc in proof, cut after the app took its checkout


def run(root: Path, folder: str, args: list[str], seed: str = "0", sent: str = "") -> str:
    out = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=root / folder, capture_output=True, input=sent.encode("utf-8"),
                         env=dict(os.environ, PYTHONHASHSEED=seed, PYTHONIOENCODING="utf-8"))
    text = out.stdout.decode("utf-8") + (f"\n[exit {out.returncode}]\n" + out.stderr.decode("utf-8")
                                         if out.returncode else "")
    return clean(text, root)


def clean(text: str, root: Path) -> str:
    """The output without the folder it ran in: every spelling of the temporary root becomes <vila>.
    The longest goes first: on a Mac the root is /var/x and, resolved, /private/var/x."""
    for r in sorted({str(root), str(root.resolve())}, key=len, reverse=True):
        for spelling in (json.dumps(r)[1:-1], r, r.replace("\\", "/")):
            text = text.replace(spelling, "<vila>")
    return text.replace("\r\n", "\n")


def recorded_names() -> set[str]:
    base = golden.DIR / "flow"
    return {p.relative_to(golden.DIR).as_posix() for p in base.rglob("*.txt")} if base.is_dir() else set()


class ExampleTest(unittest.TestCase):
    """The output of each command of flow.py on the Vila is the recorded one."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        build_vila(cls.root)
        cls.out = {name_of(f, a): run(cls.root, f, a) for f, cmds in COMMANDS.items() for a in cmds}
        cls.out.update({name: set_to(cls.root, f, a, mode="manual") for name, (f, a) in IN_MANUAL.items()})
        cls.out.update({name: set_to(cls.root, f, a, explain="result") for name, (f, a) in RESULT.items()})
        cls.out.update({sent_name(f, a): run(cls.root, f, a, sent=sent_of(a)) for f, a in SENT})
        cls.out.update(unkept(cls.root))
        cls.english = in_english(cls.root)
        cls.out.update(cls.english)
        if golden.REGOLD:
            for stale in recorded_names() - set(cls.out):
                golden.path(stale).unlink()
            for name, text in cls.out.items():
                golden.record(name, text)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_flow_prints_the_recorded_output_on_the_example(self):
        for name, text in self.out.items():
            with self.subTest(name):
                golden.check(self, name, text)

    def test_every_command_of_the_example_is_recorded(self):
        self.assertEqual(len(self.out), 2 * (sum(map(len, COMMANDS.values())) + len(SENT)) + len(IN_MANUAL) + len(RESULT) + len(UNKEPT), "two commands share one file")
        self.assertEqual(recorded_names(), set(self.out), "an output recorded with no command, or the reverse")

    def test_the_output_does_not_change_with_the_hash_seed(self):
        for f, a in (("app", ["--json"]), ("lib", ["--json"]), (".", ["--workspace"])):
            with self.subTest(f"{f} {' '.join(a)}"):
                self.assertEqual(run(self.root, f, a, seed="1"), run(self.root, f, a, seed="2"))

    def test_the_example_reaches_every_table_flow_reads(self):
        """So the example cannot shrink unseen: every state, closed and open releases, a release partly in dev,
        the piles at their limit, each status of a request, each kind of ledger line, the quadrant and the doctor."""
        app = json.loads(self.out[name_of("app", ["--json"])])
        lib = json.loads(self.out[name_of("lib", ["--json"])])
        states = set(app["state"].values()) | set(lib["state"].values())
        self.assertEqual(states, set(STATES), "every state, in one project or the other")
        self.assertTrue(app["releases"] and lib["releases"], "open releases in both")
        self.assertTrue(app["loose"], "a feature out of every pack")
        statuses = {r["status"] for r in app["asked"]}
        self.assertEqual(len(statuses), 5, f"asked, adopted, delivered, in use and lost: {statuses}")
        self.assertTrue(lib["inbox"], "the library's inbox")
        notes = {r["to"]: r["note"] for r in app["asked"] if r["status"] == "unknown"}
        self.assertEqual(notes, {"blog": "`blog` ainda não tem Flow: `/flow init` lá",
                                 "site": "a pasta de `site` não existe"}, "why each project asked has no plan")
        ledger = [json.loads(l) for l in (EXAMPLE / "app" / ".claude" / "flow-ledger.jsonl").read_text(
            encoding="utf-8").splitlines()]
        self.assertEqual({l["kind"] for l in ledger}, {"canon", "notes", "feature", "remedy", "case"})
        self.assertIn("⚠️ dívida", self.out[name_of("app", ["--quadrant"])])
        self.assertIn("- 🛑 urgente · em alerta há 1 release · recusado em 2026-11-21: `/flow doctor`",
                      self.out[name_of("app", [])].splitlines(), "the alert of the process, after a refusal")
        self.assertIn("`/canon testar`", self.out[name_of("app", ["--doctor"])])
        sync = self.out[name_of("lib", ["--sync"])]
        self.assertIn("F5: review -> dev", sync, "the git ahead of the checklist")
        self.assertIn("conferem", self.out[name_of("app", ["--sync"])])
        auto = [json.loads(self.out[name_of(f, ["--auto"])]) for f in ("app", "lib")]
        for name in UNKEPT:
            self.assertRegex(self.out[name], r"/release --close.*guard", name)
        self.assertEqual([a["kind"] for a in auto], ["build", "publish"], "semi finishes what is underway with no new yes (F124); ship pr stops on the PR")
        self.assertIn("pasta não existe", self.out[name_of(".", ["--workspace"])])

    def test_who_never_programmed_reads_no_canon_no_satisfaction_number_and_no_branch(self):
        for name in RESULT:
            with self.subTest(name):
                self.assertNotRegex(self.out[name], r"S̄|\bdev\b|[Cc]anon|cânone|doctor|\bbranch")
        self.assertIn("Dividir\n", self.out["flow/result/app/brief-pack.txt"], "the title is the short name, and the approved lines stay in the plan")

    def test_the_workspace_says_next_what_next_says_in_each_project(self):
        rows = {l.split(" | ")[0].lstrip("| "): l.rstrip(" |").split(" | ")[-1]
                for l in self.out[name_of(".", ["--workspace"])].splitlines() if l.startswith("| ") and "Flow" not in l}
        for f in ("app", "lib"):
            with self.subTest(f):
                said = self.out[name_of(f, ["--next"])].strip().removeprefix("👉 ")
                self.assertTrue(rows[f] and said.startswith(rows[f]), (rows[f], said))

    def test_a_root_inside_the_resolved_one_leaves_nothing_behind(self):
        class MacRoot:
            def __str__(self):
                return "/var/x"

            def resolve(self):
                return "/private/var/x"
        self.assertEqual(clean('"home": "/private/var/x/app", "/var/x/lib"', MacRoot()), '"home": "<vila>/app", "<vila>/lib"')

    def test_the_example_holds_no_folder_of_the_machine(self):
        for name, text in self.out.items():
            with self.subTest(name):
                self.assertNotIn(str(Path.home()), text)
                self.assertNotIn(Path.home().as_posix(), text)

    def test_in_english_no_text_of_flow_comes_out_in_portuguese(self):
        """T80: "traduz o flow todo pra ingles". The plan keeps the author's words; what Flow says around them is in
        the language of the project. Each text of the Portuguese file, cut at its blanks, is looked for in what the
        same commands print in English."""
        sys.path.insert(0, str(SCRIPT.parent))
        from sources import lang
        pt, en = lang.read("pt"), lang.read("en")
        pieces = lambda text: [w.strip() for w in re.split(r"\{\w+\}", text)]
        english = {w for text in en["texts"].values() for w in pieces(text)}
        only_pt = {w for text in pt["texts"].values() for w in pieces(text)
                   if len(w) >= 6 and re.search(r"[a-zà-ú]{4}", w) and w not in english}
        self.assertGreater(len(only_pt), 150, "the Portuguese file has its texts")
        plan = "".join(p.read_text(encoding="utf-8") for p in EXAMPLE.rglob("*.md"))
        for name, text in self.english.items():
            for piece in sorted(only_pt):
                if piece in text and piece not in plan:
                    self.fail(f"{name} says {piece!r}, a text of the Portuguese file")
        for name in ("flow/en/app/header.txt", "flow/en/app/quadrant.txt", "flow/en/app/leap.txt", "flow/en/vila/workspace.txt"):
            self.assertNotEqual(self.english[name], self.out[name.replace("flow/en/", "flow/")], name)

    def test_the_numbers_are_the_same_in_both_languages(self):
        """What is counted does not change with the language: `--json` differs only in the texts it carries."""
        digits = lambda text: [d.replace(",", ".") for d in re.findall(r"\d+(?:[.,]\d+)?", text)]  # 0,1× is 0.1×
        for folder in ("app", "lib"):
            for name in ("header", "top", "quadrant", "energy"):
                self.assertEqual(digits(self.english[f"flow/en/{folder}/{name}.txt"]),
                                 digits(self.out[f"flow/{folder}/{name}.txt"]), f"{folder} {name}")


if __name__ == "__main__":
    unittest.main()
