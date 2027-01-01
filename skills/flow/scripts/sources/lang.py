"""The words Flow prints (T80, F47): one file per language in `../lang/`, the same keys in each. The scripts hold no
text for the author: they ask for a text by its key, and it comes in the language of the project. A file holds
`texts` (what is printed, with `{blanks}`; `key.one` is the form for n = 1, `key.result` the one for who wants only the result, F255), `headers` (the columns of the plan's
tables, as that language writes them), the names of what the author or a skill types (`fates`, `kinds`,
`remedies`) and `report`, the fixed words of the reports the skills write. This file depends on nothing."""
from __future__ import annotations

import json
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[2] / "lang"
FALLBACK = "en"  # the language of a project that names none and has no plan to tell it by
_now: dict = {"code": None, "texts": {}, "until": None}


def languages() -> list[str]:
    return sorted(f.stem for f in FOLDER.glob("*.json"))


@lru_cache(maxsize=None)
def read(code: str) -> dict:
    return json.loads((FOLDER / f"{code}.json").read_text(encoding="utf-8"))


def use(code: str | None, result: bool = False) -> str:
    """From here on the texts come in this language; one with no file falls back to English. With `result`, for who never
    programmed (F255), a text with a `key.result` is that one, for any n."""
    code = code if code in languages() else FALLBACK
    texts = {**read(FALLBACK)["texts"], **read(code)["texts"]}
    if result:
        own = {k.removesuffix(".result"): text for k, text in texts.items() if k.endswith(".result")}
        texts = {k: text for k, text in texts.items() if k.removesuffix(".one") not in own} | own
    _now.update(code=code, texts=texts)
    return code


def current() -> str:
    return _now["code"] or use(None)


def T(key: str, /, **blanks) -> str:
    """The text of this key in the language in use, with its blanks filled; `n=1` takes `key.one` when there is one."""
    current()
    texts = _now["texts"]
    text = texts.get(f"{key}.one") if blanks.get("n") == 1 else None
    text = texts[key] if text is None else text
    text = text.split(_now["until"])[0] if _now["until"] else text
    return text.format(**blanks) if blanks else text


@contextmanager
def until(mark: str):
    """Inside it each text comes up to this mark of its own, cut before its blanks are filled: a name that holds the mark is whole."""
    _now["until"] = mark
    try:
        yield
    finally:
        _now["until"] = None


def state_word(state: str) -> str:
    """A state as the tables show it: its own name, or what it means to who wants only the result."""
    current()
    return _now["texts"].get(f"state.{state}", state)


def names(group: str, key: str) -> tuple[str, ...]:
    """Every name a language gives this key of `headers`, `fates`, `kinds` or `remedies`: what a reader accepts."""
    return tuple(dict.fromkeys(read(c)[group][key] for c in languages() if key in read(c).get(group, {})))


def name(group: str, key: str) -> str:
    """Its name in the language in use."""
    return read(current()).get(group, {}).get(key) or read(FALLBACK)[group][key]


def key_of(group: str, typed: str) -> str | None:
    """The key a typed name stands for, in any language, or the key itself."""
    typed = typed.strip().lower()
    for c in languages():
        for key, said in read(c).get(group, {}).items():
            if typed in (key, said.lower()):
                return key
    return None


def written_in(headers: set[str]) -> str | None:
    """The language a plan is written in, by the headers of its tables that only one language uses; None when
    nothing tells."""
    said = {c: set(read(c)["headers"].values()) for c in languages()}
    for c, own in said.items():
        only = own - set().union(*(other for k, other in said.items() if k != c))
        if c != FALLBACK and only & headers:  # a header two languages write the same tells neither
            return c
    return None
