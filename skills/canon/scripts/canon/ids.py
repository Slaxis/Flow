"""The links a project makes by id (F196): a text that says "Thing.scenery.river" leads to `scenery/river.gd`, and to
what the data declares under that id. Capitals and underscores do not count: "Mechanic.GrowUp" leads to
`mechanic/grow_up.gd` (F198). How an id looks is of the project or of the library it uses, never of the
language: no file of Flow brings the block `ids`, and without it nothing here runs.

"ids": {"pattern": the id, in group 1, as it is quoted in the code and in the data,
        "parts": how many parts of the id, side by side, are the end of the path of its file (2: folder and name),
        "data": the extensions of the data files (JSON) that name ids too,
        "declared_by": the key that says the id of an object of the data}"""
import json
import os
import re
import unicodedata
from collections import defaultdict

from .files import read_text


def plain(name):  # an accent is one letter or two (a Mac writes two), and a case says nothing
    return unicodedata.normalize("NFC", name).lower()


def loose(parts):  # nor does an underscore: GrowUp is grow_up
    return tuple(p.replace("_", "") for p in parts)


def without_comments(text, lang):
    """The text with its strings and no comment: a comment character inside a string opens none."""
    if not lang.get("comment"):
        return text
    # one by one, never joined: each pattern of a language file is a regex of its own, with its groups and flags
    pats = [re.compile(p) for p in (*lang.get("strings", ()), re.escape(lang["comment"]) + ".*")]
    ahead, out, pos = [p.search(text) for p in pats], [], 0
    while any(ahead):
        m = min(filter(None, ahead), key=lambda a: a.start())
        end = max(m.end(), m.start() + 1)
        out.append(text[pos:m.start() if m is ahead[-1] else end])
        pos = end
        ahead = [p.search(text, pos) if a and a.start() < pos else a for p, a in zip(pats, ahead)]
    return "".join(out) + text[pos:]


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


def data_ids(text, key, find):
    """The ids a data file names, and those it declares → the ids cited in the object of each one. In a text that is no
    JSON, what it names is read as it is written, and it declares nothing."""
    out = defaultdict(set)
    try:
        doc = json.loads(text.removeprefix("\ufeff"))
        named = {i for s in strings_of(doc) for i in find(f'"{s}"')}
        for o in objects_of(doc) if named else ():
            if isinstance(o.get(key), str):
                out[o[key]].update(i for s in strings_of(o) for i in find(f'"{s}"'))
    except (ValueError, RecursionError):
        return set(find(text)), {}
    return named, out


def reached(cited, cites, alike):
    """The ids cited, and those cited by what the data declares under them, to the end: under the id as it is written or,
    with none, under one that only capitals and underscores tell apart."""
    seen, todo = set(), list(cited)
    while todo:
        i = todo.pop()
        if i not in seen:
            seen.add(i)
            todo += cites.get(i) or alike.get(loose([plain(i)]), ())
    return seen


def id_links(lang, root, rels, texts, fileset):
    """Who cites whom by id among the files of a language, and the files the data names (used, so no dead code)."""
    edges, entries, rule = defaultdict(set), set(), lang.get("ids")
    if not rule:
        return edges, entries
    pattern, n = re.compile(rule["pattern"]), rule.get("parts", 2)

    def find(text):
        return [m[1] for m in pattern.finditer(text)]

    written = {rel: plain(os.path.splitext(rel)[0]).split("/")[-n:] for rel in rels}
    homes = defaultdict(list)
    for rel in rels:
        homes[loose(written[rel])].append(rel)

    def files(ids, near):
        for i in ids:
            parts = plain(i).split(".")
            for k in range(len(parts) - n + 1):
                here = parts[k:k + n]
                if found := homes.get(loose(here)):  # of two files, the one written as the id, then the closest
                    yield max(found, key=lambda d: (written[d] == here, len(os.path.commonprefix([d, near]))))

    cites, alike = defaultdict(set), defaultdict(set)
    for f in sorted(fileset):
        if os.path.splitext(f)[1] in rule.get("data", ()):
            named, says = data_ids(read_text(os.path.join(root, f)) or "", rule.get("declared_by"), find)
            entries.update(files(named, f))
            for i, ids in says.items():
                cites[i] |= ids
                alike[loose([plain(i)])] |= ids
    for rel in rels:
        edges[rel] = {d for d in files(reached(find(without_comments(texts[rel], lang)), cites, alike), rel) if d != rel}
    return edges, entries
