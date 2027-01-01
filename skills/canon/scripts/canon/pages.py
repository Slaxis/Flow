"""The pages of a repo whose scripts are plain `<script>` tags (F249): they import nothing, and what one declares at its top
level the others use by its name. The patterns are of the language (`page` of its file)."""
import html
import os
import re
from collections import defaultdict
from dataclasses import dataclass

from .files import read_text
from .names import Names, bare, used

TAG = re.compile(r"<script\b((?:\"[^\"]*\"|'[^']*'|[^>\"'])*)>(.*?)</script\s*>", re.I | re.S)
ATTRIBUTE = re.compile(r"([^\s=<>\"'/]+)\s*=\s*(\"[^\"]*\"|'[^']*'|[^\s>\"']+)", re.I)
PLAIN = {"", "text/javascript", "application/javascript"}


@dataclass(frozen=True)
class Page:
    """A page: the plain scripts of the repo it loads, in order, the ones nothing read joins to the others (`loose`), the tests
    of its language, and every page of the repo with its name (`alike`), this one too."""
    file: str
    language: str
    scripts: tuple
    loose: tuple
    tests: tuple
    alike: tuple


def unescaped(address):
    """An address with its `%20` and the like as the letters they stand for."""
    return re.sub(rb"%([0-9a-fA-F]{2})", lambda m: bytes.fromhex(m[1].decode()), address.encode()).decode("utf-8", "replace")


def script_of(src, page, fileset, extensions):
    """The file of the repo a `src` names: by the folder of the page, or by the longest end of its path that is of one file
    only (a server may give a folder another name). An address written by a template has it in one of its pieces."""
    src = html.unescape(src)
    if re.match(r"(?:[a-z]+:)?//", src, re.I):
        return None
    said = unescaped(src.split("?")[0].split("#")[0])
    found = re.findall(r"[^'\"`{}()<>=,%|]+", said) if re.search(r"[{<]", said) else [said]
    path = next((p.strip() for p in reversed(found) if os.path.splitext(p.strip())[1] in extensions), None)
    if not path:
        return None
    beside = os.path.normpath(os.path.join(os.path.dirname(page), path)).replace("\\", "/")
    if beside in fileset:
        return beside
    parts = [x for x in path.split("/") if x not in ("", ".", "..")]
    ends = ([f for f in fileset if f"/{f}".endswith("/" + "/".join(parts[n:]))] for n in range(len(parts)))
    return next((of[0] if len(of) == 1 else None for of in ends if of), None)


def tags(text):
    """What the page loads, in order, each with whether it is a plain script; and the code written in the page itself."""
    loads, inline, text = [], [], re.sub(r"<!--.*?-->", "", text, flags=re.S)
    for head, body in TAG.findall(text):
        said = {k.lower(): v.strip("\"'").strip() for k, v in ATTRIBUTE.findall(head)}
        kind = said.get("type", "").lower()
        if kind in PLAIN | {"module"}:
            loads += [(said["src"], kind in PLAIN)] if said.get("src") else []
            inline += [] if said.get("src") else [body]
    inline += [v.strip("\"'") for k, v in ATTRIBUTE.findall(TAG.sub("", text)) if re.match(r"on\w+$", k, re.I)]
    return loads, "\n".join(inline)


def read_pages(lang, root, rels, texts, fileset, is_test):
    """The links among the plain scripts of each page, and from the tests to them; the scripts any page starts; the pages."""
    edges, entries, pages, rule = defaultdict(set), set(), [], lang.get("page")
    found = {f: tags(read_text(os.path.join(root, f)) or "") for f in sorted(fileset) if rule and os.path.splitext(f)[1] in rule["extensions"]}
    loads = {f: [(s, plain) for src, plain in said if (s := script_of(src, f, fileset, lang["extensions"])) in texts]
             for f, (said, _) in found.items()}
    if not any(loads.values()):
        return edges, entries, pages
    code = {r: bare(texts[r], lang) for r in rels}
    plains = {f: list(dict.fromkeys(s for s, plain in said if plain and s in code)) for f, said in loads.items()}
    every = Names(list(dict.fromkeys(s for scripts in plains.values() for s in scripts)), code, rule)
    tests = tuple(filter(is_test, rels))
    for t in tests:
        edges[t] |= every.led(t)
    tested = {s for t in list(edges) for s in edges[t]}
    for f, scripts in plains.items():
        entries |= {s for s, _ in loads[f]}
        names = Names(scripts, code, rule)
        links = {s: names.led(s) for s in scripts}
        joined = tested | {d for s in scripts for d in links[s]} | {s for s in scripts if links[s]} \
            | {s for n in used(bare(found[f][1], lang)) for s in names.by.get(n, ())}
        for s in scripts:
            edges[s] |= links[s]
        if scripts:
            loose = tuple(s for s in scripts if s not in joined) if len(scripts) > 1 else ()
            pages.append(Page(f, lang["name"], tuple(scripts), loose, tests, tuple(p for p in found if os.path.basename(p) == os.path.basename(f))))
    return edges, entries, pages
