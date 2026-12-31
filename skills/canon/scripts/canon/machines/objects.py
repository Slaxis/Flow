"""The machine of the principles of the tree (F239): folders are the namespace, files are the objects. It names the files
that hold more than one object and the folders that mix subjects, and only where the names prove it: silence is no praise."""
import os
import re
import unicodedata
from collections import defaultdict

from . import machine
from ..git import at_revision, files_at, text_at
from ..languages import classify, lang_of, strip_code
from ..python import py_analyze

AN_ERROR = re.compile(r"(Error|Exception|Warning)\b")
SAME_VERBS = 3  # create, update and delete, of an order and of a user: with 2, to_x and from_x would do
SAME_ROLES = 2  # order_model, order_service, invoice_model, invoice_service


def words(name):
    """The words of a name, in any alphabet: a mark (an accent apart, a vowel of Hindi) is of the letter before it."""
    name = unicodedata.normalize("NFC", name)
    apart = [" " if not (c.isalnum() or unicodedata.category(c).startswith("M")) else
             " " + c if c.isupper() and not before.isupper() else c for before, c in zip(" " + name, name)]
    return tuple("".join(apart).lower().split())


def sharing(by, least, apart=lambda a, b: True):
    """The subjects that repeat among them at least so many verbs or roles."""
    found = {s for a in by for b in by if a < b and len(by[a].keys() & by[b].keys()) >= least and apart(a, b) for s in (a, b)}
    return ["_".join(s) for s in sorted(found)]


def many_classes(classes):
    """The classes of a file with more than one. A private one is a detail of the other, and the errors of a part may share
    one file, which is then their object."""
    seen, errors = [name for name, _ in classes if not name.startswith("_")], set()
    for name, bases in classes:  # a base comes before what descends from it
        said = " ".join([name, *bases])
        if AN_ERROR.search(said) or errors & set(re.findall(r"[\w$]+", said)):
            errors.add(name)
    return seen if len(seen) > 1 and not errors.issuperset(seen) else []


def function_subjects(functions):
    """In a file of functions, which has no class to name it, the subjects its functions are of: the same verbs over two
    things that never call each other."""
    by = defaultdict(lambda: defaultdict(set))
    for name in functions:
        verb, *thing = words(name) or ("",)
        if thing and not name.startswith("_"):
            by[tuple(thing)][verb].add(name)  # create_order, and createOrder kept beside it

    def apart(a, b):
        one, other = set().union(*by[a].values()), set().union(*by[b].values())
        return not (set().union(*(functions[f] for f in one)) & other or set().union(*(functions[f] for f in other)) & one)
    return sharing(by, SAME_VERBS, apart)


def folder_subjects(files):
    """The subjects written in the names of the files of one folder that should be folders in it."""
    by = defaultdict(dict)
    for f in files:
        stem = os.path.splitext(os.path.basename(f))[0]
        *thing, role = words(stem) or ("",)
        if thing and not stem.startswith("_"):
            by[tuple(thing)][role] = f
    return sharing(by, SAME_ROLES)


def of_file(rel, text, languages, meta=None):
    """What says that a file holds more than one object, or nothing."""
    if rel.endswith(".py"):
        top = (meta or py_analyze(text) or {}).get("top", {"classes": [], "functions": {}})
        if top["classes"]:
            return "classes", many_classes(top["classes"])
        return "subjects", function_subjects(top["functions"])
    lang = lang_of(rel, languages) or {}
    return "classes", many_classes([(n, [rest]) for n, rest in re.findall(lang["class"], strip_code(text, lang))] if "class" in lang else [])


def before(folder, files, was, then, now):
    """How many subjects the folder of these files mixed before, under the name it had then. A folder that is still here, or that
    left this name for another, is read whole, with the files that are gone; from any other, only the ones that came."""
    homes = defaultdict(list)
    for f in files:
        if was[f]:
            homes[os.path.dirname(was[f])].append(was[f])
    for home in homes:
        if home == folder or home not in now:
            homes[home] = then[home]
    return max((len(folder_subjects(its)) for its in homes.values()), default=0)


def by_folder(files):
    inside = defaultdict(list)
    for f in files:
        inside[os.path.dirname(f)].append(f)
    return inside


def made_after(root, since, languages, files, folders, now):
    """What is left of the two lists without what was already so at that commit, there under another name too."""
    code = by_folder(f for f in files_at(root, since) if classify(f, languages) == "source" and (f.endswith(".py") or lang_of(f, languages)))
    was = at_revision(root, since, [f for its, _ in folders.values() for f in its] + [f for f, *_ in files])
    then = {f: of_file(f, text_at(root, since, was[f]), languages) if was[f] else (None, []) for f, *_ in files}
    return ([(f, kind, names) for f, kind, names in files if then[f][0] != kind or len(then[f][1]) < len(names)],
            {d: (its, names) for d, (its, names) in folders.items() if before(d, its, was, code, now) < len(names)})


@machine("objects", block=("code",))
def objects(root, since, languages, texts, py_meta, src_graph):
    """The files with more than one object and the folders that mix subjects; with `since`, only the ones made after it (C4)."""
    files = [found for f in src_graph if (found := (f, *of_file(f, texts[f], languages, py_meta.get(f))))[2]]
    inside = by_folder(src_graph)
    folders = {d: (its, names) for d, its in sorted(inside.items()) if (names := folder_subjects(its))}
    if since:
        files, folders = made_after(root, since, languages, files, folders, inside)
    return {"objects": {"since": since, "files": [{"file": f, kind: names} for f, kind, names in files],
                        "folders": [{"folder": d or ".", "subjects": names} for d, (_, names) in folders.items()]}}
