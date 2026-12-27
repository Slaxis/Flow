"""The links a project makes by id (F196): a text that says "Thing.scenery.river" leads to `scenery/river.gd`, and to
what the data declares under that id. How an id looks is of the project or of the library it uses, never of the
language: no file of Flow brings the block `ids`, and without it nothing here runs.

"ids": {"pattern": the id, in group 1, as it is quoted in the code and in the data,
        "parts": how many parts of the id, side by side, are the end of the path of its file (2: folder and name),
        "data": the extensions of the data files (JSON) that name ids too,
        "declared_by": the key that says the id of an object of the data}"""
import json
import os
import re
from collections import defaultdict

from .files import read_text


def without_comments(text, lang):
    """The text with its strings and no comment: a comment character inside a string opens none."""
    c = lang.get("comment")
    if not c:
        return text
    either = "|".join([*(f"(?:{s})" for s in lang.get("strings", ())), f"(?P<comment>{re.escape(c)}.*)"])
    return re.sub(either, lambda m: "" if m["comment"] else m[0], text)


def strings_of(value):
    """Every text of a piece of data, keys too."""
    if isinstance(value, dict):
        for k, v in value.items():
            yield k
            yield from strings_of(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings_of(v)
    elif isinstance(value, str):
        yield value


def objects_of(value):
    if isinstance(value, dict):
        yield value
    for v in value.values() if isinstance(value, dict) else value if isinstance(value, list) else ():
        yield from objects_of(v)


def declared(text, key, find):
    """The ids a data file declares → the ids cited in the object of each one. A file that is no JSON declares none."""
    out = defaultdict(set)
    try:
        for o in objects_of(json.loads(text)):
            if isinstance(o.get(key), str):
                out[o[key]].update(i for s in strings_of(o) if "." in s for i in find(f'"{s}"'))
    except (ValueError, RecursionError):
        pass
    return out


def reached(cited, cites):
    """The ids cited, and those cited by what the data declares under them, to the end."""
    seen, todo = set(), list(cited)
    while todo:
        i = todo.pop()
        if i not in seen:
            seen.add(i)
            todo += cites.get(i, ())
    return seen


def id_links(lang, root, rels, texts, fileset):
    """Who cites whom by id among the files of a language, and the files the data names (used, so no dead code)."""
    edges, entries, rule = defaultdict(set), set(), lang.get("ids")
    if not rule:
        return edges, entries
    find, n = re.compile(rule["pattern"]).findall, rule.get("parts", 2)
    homes = defaultdict(list)
    for rel in rels:
        homes[tuple(os.path.splitext(rel)[0].lower().split("/")[-n:])].append(rel)

    def files(ids, near):
        for i in ids:
            parts = i.lower().split(".")
            for k in range(len(parts) - n + 1):
                if found := homes.get(tuple(parts[k:k + n])):
                    yield max(found, key=lambda d: len(os.path.commonprefix([d, near])))

    cites = defaultdict(set)
    for f in sorted(fileset):
        if os.path.splitext(f)[1] in rule.get("data", ()):
            text = read_text(os.path.join(root, f)) or ""
            named = set(find(text))
            entries.update(files(named, f))
            for i, ids in declared(text if named else "", rule.get("declared_by"), find).items():
                cites[i] |= ids
    for rel in rels:
        edges[rel] = {d for d in files(reached(find(without_comments(texts[rel], lang)), cites), rel) if d != rel}
    return edges, entries
