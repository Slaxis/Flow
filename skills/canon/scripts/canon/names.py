"""The names a plain script declares for the others and the ones it uses of them (F249), by the patterns of the language (`page` of its
file). A pattern is no parser: in doubt, a name is no link."""
import os
import re
from collections import defaultdict

NAME = r"[A-Za-z_$][\w$]*"
# A name used, and what is taken from it: never what comes after a dot, unless it is a spread, nor a private name (`#deck`).
USE = re.compile(rf"(?<![\w$#])(?:(?<=\.\.\.)|(?<!\.))(?:(?:window|globalThis|self)\.)?({NAME})(?:\s*\??\.\s*({NAME}))?(\s*:)?")

# A method where it is declared: its name, what it gets and its body. A call has no body.
METHOD = re.compile(rf"{NAME}\s*\((?:[^()]|\([^()]*\))*\)\s*\{{")
CLASS = re.compile(r"\bclass\b(?:[^{}();]|\([^()]*\))*\{")
# A field at the start of a member of a class, after the words that may come before it.
FIELD = re.compile(rf"(?:(?:static|readonly|public|private|protected|declare)\s+)*({NAME})\s*(?:=(?![=>])|[;:}}?!]|\n|$)")


def bare(text, lang):
    """The code with no string and no comment; of a template, only what it computes."""
    def left(m):
        if m[0][0] == "`":
            return " ".join(bare(x, lang) for x in re.findall(r"\$\{([^{}]*)\}", m[0]))
        return '""' if m[0][0] in "\"'" else " "  # a comment is no value: what comes after it comes after what was before
    for pattern in lang.get("strings", ()):
        text = re.sub(pattern, left, text)
    return text


def declared(text, rule):
    """What a plain script leaves for the others: names, and things put in a name (`App.Board = class`), as "App.Board"."""
    names = {n for pattern in rule["declare"] for n in re.findall(pattern, text)}
    return names, {f"{a}.{b}" for a, b in re.findall(rule["member"], text)}


def bound(text, rule):
    """The names a file gives to things of its own, at any depth: none of them is the one another file declares."""
    groups = (g for pattern in rule["binds"] for g in re.findall(pattern, text))
    return {n for g in groups for n in re.findall(NAME, re.sub(r"=[^,]*", "", g))}


def fields(text):
    """Where a class declares each of its fields: the start of a member, with no bracket open but the one of the class."""
    at = set()
    for head in CLASS.finditer(text):
        depth, starts = 0, True
        for i in range(head.end(), len(text)):
            c = text[i]
            if starts and depth == 0 and not c.isspace():
                at.update([m.start(1)] if (m := FIELD.match(text, i)) else [])
                starts = False
            depth += (c in "{([") - (c in "})]")
            if depth < 0:
                break
            if depth == 0 and (c in ";}" or c == "\n" and re.search(r"[\w$)\]\"'`]\s*$", text[max(head.end(), i - 80):i])):
                starts = True
    return at


def used(text, own=frozenset()):
    """The names a code uses that are not its own, and the things it takes from them; a key of an object is no use, and
    neither is the name of a method or of a field where a class declares it."""
    out, made = set(), fields(text)
    for m in USE.finditer(text):
        if m[1] in own or (m[3] and text[max(0, m.start() - 80):m.start()].rstrip()[-1:] in ("{", ",")) \
                or m.start(1) in made or METHOD.match(text, m.start(1)):
            continue
        out.update({m[1], f"{m[1]}.{m[2]}"} if m[2] else {m[1]})
    return out


class Names:
    """Who declares each name among some plain scripts, and the files a code leads to by the names it uses."""
    def __init__(self, files, code, rule):
        self.by, self.code, self.rule = defaultdict(list), code, rule
        said = {f: declared(code[f], rule) for f in files}
        known = {n for names, _ in said.values() for n in names}
        for f in files:
            for n in sorted(said[f][0] | {m for m in said[f][1] if m.split(".")[0] in known}):
                self.by[n].append(f)

    def led(self, rel):
        """A name this file declares too is its own; of two that declare one, the nearest, then the first the page loads."""
        names, things = declared(self.code[rel], self.rule)
        own = bound(self.code[rel], self.rule) | names
        shared = {n for n in own if rel in self.by.get(n, ()) and len(self.by[n]) > 1}  # `var App = App || {}`, in each file
        wanted = used(self.code[rel], own - shared) - shared - things
        return {max(self.by[n], key=lambda f: len(os.path.commonprefix([f, rel]))) for n in wanted if n in self.by} - {rel}
