"""What depends on the language, read from data: the kind of each file, and for the languages of
`../../languages/*.json` (and the project's own) their imports, functions and test cases."""
import json
import os
import re
from collections import defaultdict

from .files import read_text
from .ids import id_links

# Research and experiment folders: code that is not the product, out of the coverage and of the code measures (F41).
RESEARCH_DIRS = {"research", "experiments", "notebooks", "scratch"}

GENERATED_NAMES = {
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "uv.lock", "Pipfile.lock",
    "Cargo.lock", "composer.lock", "Gemfile.lock", "go.sum",
}

PY_EXT = {".py"}

LANG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.pardir, "languages")

OWN_DIR = (".claude", "canon", "languages")  # of a project, or of a library it uses

OTHER_CODE_EXT = {
    ".go", ".rs", ".java", ".kt", ".kts", ".scala", ".cs", ".fs", ".rb", ".php", ".swift", ".c",
    ".h", ".cpp", ".hpp", ".cc", ".m", ".r", ".R", ".jl", ".lua", ".sh", ".ps1", ".sql", ".dart",
    ".ex", ".exs", ".erl", ".clj", ".vue", ".svelte",
}

DOC_EXT = {".md", ".rst", ".txt", ".adoc", ".feature", ".html", ".htm", ".tex", ".ipynb"}

CONFIG_EXT = {".toml", ".yaml", ".yml", ".json", ".ini", ".cfg", ".env.example", ".xml", ".lock"}

SPEC_HINTS = ("spec/", "specs/", "requirements/", "features/", "docs/requirements", "docs/spec", "adr/",
              "docs/decisions/")


REGEXES = {"class", "test_file", "test_case", "strings", "declare", "refer_path", "function", "branches", "pattern", "registered_by", "member", "binds"}


def regexes(block):
    """Every regex a language file writes, in its blocks too."""
    for k, v in block.items():
        if isinstance(v, dict):
            yield from regexes(v)
        elif k in REGEXES and v:
            yield from [v] if isinstance(v, str) else v


def language_files(folder):
    """The language files of a folder, each with where it came from. A broken one is named, never skipped in silence."""
    for n in sorted(os.listdir(folder)) if os.path.isdir(folder) else ():
        if n.endswith(".json"):
            path = os.path.join(folder, n).replace("\\", "/")
            try:
                with open(path, encoding="utf-8-sig") as f:
                    lang = json.load(f)
            except ValueError as e:
                raise ValueError(f"{n}: no JSON ({path}: {e})") from None
            if not isinstance(lang, dict) or not lang.get("name"):
                raise ValueError(f"{n}: no `name` ({path})")
            try:
                for regex in regexes(lang):
                    re.compile(regex)
            except re.error as e:
                raise ValueError(f"{n}: a pattern is no regex: {e} ({path})") from None
            yield {**lang, "source_file": path}


def libraries(root):
    """The folders of the libraries checked out in the repo (its git submodules), inside it only."""
    text = read_text(os.path.join(root, ".gitmodules")) or ""
    for path in re.findall(r"(?m)^\s*path\s*=\s*(.+?)\s*$", text):
        path = os.path.normpath(path)
        if not os.path.isabs(path) and path.split(os.sep)[0] != "..":
            yield os.path.join(root, path)


def load_languages(root=None):
    """Flow's languages; on top, the blocks a library of the repo says are also of who uses it (`shared`, F196); on top,
    the project's: under the same `name` it changes only the blocks it writes, and `null` takes a block out (F188). A
    new `name` is a new language."""
    found = {lang["name"]: lang for lang in language_files(LANG_DIR)}
    shared = defaultdict(dict)  # kept apart: the language may be one that only the project brings
    for library in libraries(root) if root else ():
        for its in language_files(os.path.join(library, *OWN_DIR)):
            shared[its["name"]].update({k: its[k] for k in its.get("shared", ()) if its.get(k) is not None})
    for name in found:
        found[name].update(shared[name])
    for mine in language_files(os.path.join(root, *OWN_DIR)) if root else ():
        lang = {k: v for k, v in {**found.get(mine["name"], shared[mine["name"]]), **mine}.items() if v is not None}
        if not lang.get("extensions"):
            raise ValueError(f"{os.path.basename(mine['source_file'])}: no `extensions`, and Flow has no language "
                             f"named {mine['name']} ({mine['source_file']})")
        found[lang["name"]] = lang
    return list(found.values())


def lang_of(rel, langs):
    ext = os.path.splitext(rel)[1]
    for lang in langs:
        if ext in lang["extensions"]:
            return lang
    return None


def is_test_path(rel, langs=()):
    parts = rel.lower().split("/")
    name = parts[-1]
    if any(p in ("test", "tests", "__tests__", "spec", "specs", "testing") for p in parts[:-1]):
        return True
    if re.match(r"(test_.*\.py|.*_test\.py|conftest\.py|.*_test\.go|.*Test\.java)$", parts[-1] if name else ""):
        return True
    return any(l.get("test_file") and re.search(l["test_file"], rel) for l in langs)


def classify(rel, langs=None):
    langs = load_languages() if langs is None else langs
    name = rel.rsplit("/", 1)[-1]
    ext = os.path.splitext(name)[1]
    if name in GENERATED_NAMES or name.endswith((".min.js", ".min.css", ".map")):
        return "generated"
    if ext in PY_EXT | OTHER_CODE_EXT or lang_of(rel, langs):
        if any(p in RESEARCH_DIRS for p in rel.lower().split("/")[:-1]):
            return "research"
        # specs in JS/TS under spec/ are tests; documents under spec/ are requirement
        return "test" if is_test_path(rel, langs) else "source"
    if ext in DOC_EXT or name.upper().startswith(("README", "CHANGELOG", "CONTRIBUTING", "LICENSE")):
        low = rel.lower()
        if ext == ".feature" or any(h in low for h in SPEC_HINTS):
            return "spec"
        return "doc"
    if ext in CONFIG_EXT or name.startswith(".") or name in ("Dockerfile", "Makefile", "Procfile"):
        return "config"
    return "other"


def strip_code(text, lang):
    """Takes out strings and comments, so that a name inside them does not count as a use."""
    for pat in lang.get("strings", ()):
        text = re.sub(pat, '""', text)
    c = lang.get("comment")
    if c:
        text = re.sub(re.escape(c) + r".*", "", text)
    return text


def resolve_path(spec, rel, lang, fileset, res_root):
    """A path written in the code → a file of the repo, by the `path` rules of the language."""
    rule = lang.get("path", {})
    prefix = rule.get("prefix")
    if prefix and spec.startswith(prefix):
        p = spec[len(prefix):]
        cands = [p] + ([res_root + "/" + p] if res_root else [])
        for c in cands:
            if c in fileset:
                return c
        # an addon lives in a subpath of the project that uses it: it matches by the end of the path
        tails = [f for f in fileset if p.endswith("/" + f)]
        return max(tails, key=len) if tails else None
    if rule.get("relative_only") and not spec.startswith("."):
        return None
    if not rule.get("relative"):
        return None
    base = os.path.normpath(os.path.join(os.path.dirname(rel), spec)).replace("\\", "/")
    stem, ext = os.path.splitext(base)
    cands = [base] + [stem + e for e in rule.get("swap_ext", {}).get(ext, ())]
    if rule.get("try_ext"):
        exts = sorted(lang["extensions"])
        cands += [base + e for e in exts]
        if rule.get("index"):
            cands += [base + "/" + rule["index"] + e for e in exts]
    for c in cands:
        if c in fileset:
            return c
    return None


def autoloads(lang, root, fileset, res_root):
    """Global names the project declares outside the code (Godot's autoload) → the file of each one."""
    rule = lang.get("autoload")
    if not rule:
        return {}
    cfg = [f for f in fileset if f.rsplit("/", 1)[-1] == rule["file"]]
    out = {}
    for f in cfg:
        text = read_text(os.path.join(root, f)) or ""
        section = None
        for line in text.splitlines():
            m = re.match(r"^\[(.+)\]\s*$", line)
            if m:
                section = m.group(1)
                continue
            if section == rule["section"]:
                m = re.match(rule["pattern"], line)
                if m:
                    dst = resolve_path(lang["path"]["prefix"] + m.group(2), f, lang, fileset, res_root)
                    if dst:
                        out[m.group(1)] = dst
    return out


# What a link the graph does not see may get wrong. More links only bring the tests closer and the dead code down, and
# only take the others up: who reads the summary knows which way each one errs.
OF_THE_GRAPH = ("reached_by_tests_ratio", "module_cycles", "modules_in_cycles", "propagation_cost",
                "closure_tokens_median", "closure_tokens_p90", "dead_candidates")


def blind_spot(lang, texts, fileset):
    """The file a language reads links from (Godot's autoloads) that this repo does not have, and the measures that may
    be wrong without them (F186). None when it is there, when the language reads no such file, or when it says how else
    they are registered (`registered_by`: a Godot plugin, by code) and no text of the repo does it: there is no link to
    miss."""
    rule = lang.get("autoload")
    if not rule or any(f.rsplit("/", 1)[-1] == rule["file"] for f in fileset):
        return None
    by = rule.get("registered_by")
    if by and not any(re.search(by, strip_code(t, lang)) for t in texts):
        return None
    return {"language": lang["name"], "file": rule["file"], "measures": list(OF_THE_GRAPH)}


def functions(text, lang):
    """Functions by indentation: each one goes up to the next line of code at the same level or above."""
    pat = lang.get("function")
    if not pat:
        return []
    lines = text.splitlines()
    c = lang.get("comment") or "\0"
    out = []
    for i, line in enumerate(lines):
        m = re.match(pat, line)
        if not m:
            continue
        indent = len(m.group(1).expandtabs(4))
        end = i
        for j in range(i + 1, len(lines)):
            s = lines[j].strip()
            if not s or s.startswith(c):
                continue
            row = lines[j].expandtabs(4)
            if len(row) - len(row.lstrip()) <= indent:
                break
            end = j
        body = strip_code("\n".join(lines[i:end + 1]), lang)
        branches = len(re.findall(lang["branches"], body)) if lang.get("branches") else 0
        out.append({"name": m.group(2), "line": i + 1, "lines": end - i + 1, "complexity": 1 + branches})
    return out


def lang_analyze(lang, root, rels, texts, fileset):
    """The graph, the functions, the test cases and the entries of a language, by its data."""
    marker = lang.get("path", {}).get("root_marker")
    roots = sorted((f.rsplit("/", 1)[0] if "/" in f else "") for f in fileset
                   if marker and f.rsplit("/", 1)[-1] == marker)
    res_root = roots[0] if roots else ""
    names = {}
    for rel in rels:
        for pat in lang.get("declare", ()):
            for n in re.findall(pat, texts[rel]):
                names.setdefault(n, []).append(rel)
    for n, f in autoloads(lang, root, fileset, res_root).items():
        names.setdefault(n, []).append(f)
    # a name right after a dot is a member of something else (Variant.Type), never the class (F46)
    name_re = re.compile(r"(?<![.\w])(" + "|".join(sorted(map(re.escape, names), key=len, reverse=True)) + r")\b") if names else None
    edges, funcs, cases = defaultdict(set), [], 0
    for rel in rels:
        text = texts[rel]
        c = lang.get("comment")
        raw = "\n".join(l for l in text.splitlines() if not (c and l.lstrip().startswith(c)))
        for pat in lang.get("refer_path", ()):
            for spec in re.findall(pat, raw):
                dst = resolve_path(spec, rel, lang, fileset, res_root)
                if dst and dst != rel and dst in texts:
                    edges[rel].add(dst)
        if name_re:
            for n in set(name_re.findall(strip_code(text, lang))):
                # homonyms: it prefers the one of the same root as the file that uses it
                dst = max(names[n], key=lambda d: len(os.path.commonprefix([d, rel])))
                if dst != rel and dst in texts:
                    edges[rel].add(dst)
        for f in functions(text, lang):
            funcs.append({**f, "file": rel})
        if lang.get("test_case"):
            cases += len(re.findall(lang["test_case"], text))
    by_id, entries = id_links(lang, root, rels, texts, fileset)
    for rel, found in by_id.items():
        edges[rel] |= found
    rule = lang.get("entry_refs")
    if rule:
        for f in fileset:
            if os.path.splitext(f)[1] in rule["extensions"]:
                for spec in re.findall(rule["pattern"], read_text(os.path.join(root, f)) or ""):
                    dst = resolve_path(spec, f, lang, fileset, res_root)
                    if dst:
                        entries.add(dst)
    return {"edges": edges, "funcs": funcs, "test_cases": cases, "entries": entries}
