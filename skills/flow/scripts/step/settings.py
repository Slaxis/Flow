"""What a project keeps in its flow.json and Flow obeys: the preset, the flags, the effort, the remedy and the language. It
reads and writes them, and says what is wrong in them; what to do next is of steps.py."""
from __future__ import annotations

import json
import re

from pack import split
from health.doctor import HORIZON, SCHEDULES, by_hand, said_limits
from step.engines import BY_DEFAULT, EFFORTS
from sources.lang import T, languages, read as words_of
from project.project import DEFAULTS, Project

# What differs between the ways of working. A preset only fills these fields of flow.json; a project
# changes any of them afterwards.
PRESETS = {
    "indie": {"ship": "direct", "provider": "none", "review": 0, "tracker": "none", "origin": "harvested"},
    # A size caps a feature only where someone imposes a PR size: alone, a feature is cut by the idea.
    "client": {"ship": "pr", "provider": "github", "review": 0, "tracker": "none", "origin": "planned",
               "size": {"ok": 1000, "max": 1500}},
    "team": {"ship": "pr", "provider": "github", "review": 1, "tracker": "none", "origin": "harvested",
             "size": {"ok": 1000, "max": 1500}},
    "corporate": {"ship": "pr", "provider": "github", "review": 1, "tracker": "jira", "origin": "planned",
                  "size": {"ok": 1000, "max": 1500}},
}
# The values each field of a preset may take; anything else is read by no part of Flow.
ALLOWED = {"ship": ("pr", "direct"), "provider": ("github", "none"), "tracker": ("none", "github", "jira"),
           "origin": ("harvested", "planned"), "mode": ("manual", "semi", "auto"), "explain": ("short", "plain", "result")}


def preset_drift(p: "Project") -> list[str]:
    """What flow.json says against the preset it declares: a value Flow cannot read is wrong; a field that
    differs is the project's own choice, shown so it is a choice and not a leftover."""
    name = p.cfg.get("preset")
    out, differs, wrong = [], [], set()
    if name and name not in PRESETS:  # the values beside it are still checked (F64)
        out.append(f"{WRONG} {T('config.no_preset', name=name, presets=', '.join(PRESETS))}")
    for key, allowed in ALLOWED.items():
        value = p.cfg.get(key)
        if value is not None and value not in allowed:
            wrong.add(key)
            out.append(f"{WRONG} {T('config.bad_value', key=key, value=value, allowed=T('or').join(allowed))}")
    review = p.cfg.get("review")
    if review is not None and not (isinstance(review, int) and not isinstance(review, bool) and review >= 0):
        out.append(f"{WRONG} {T('config.bad_review', review=review)}")
    if name not in PRESETS:  # a wrong value is wrong with or without a preset (F64); only the comparison needs one
        return out
    expected = PRESETS[name]
    for key in ("ship", "provider", "review", "tracker", "origin", "size"):
        if key in p.cfg and key not in wrong and p.cfg[key] != expected.get(key):
            want = json.dumps(expected[key], ensure_ascii=False) if key in expected else T("config.none")
            differs.append(T("config.differs_one", key=key, want=want))
    if differs:
        out.append(f"{STILL} {T('config.differs', name=name, fields=', '.join(differs))}")
    return out


def preset(name: str, language: str | None = None) -> dict:
    return {"title": "", "preset": name, **({"language": language} if language else {}), "root": ".", "roadmap": DEFAULTS["roadmap"],
            "checklist": DEFAULTS["checklist"], "version": DEFAULTS["version"], "ids": "FT",
            "hand_proof": ["T1"], "git": True, **PRESETS[name],
            "branches": {"integration": "dev", "stable": "main", "feature": "feature/"},
            "limits": {"built": 5, "review": 3}, "uses": {},
            "ledger": ".claude/flow-ledger.jsonl"}


CLOSES, GROWS, WRONG, STILL = "🟢", "🟡", "🔴", "⚪"
# The flags a project can keep on (F53, decision 0012): the modes each one can be kept in, and whether it is on
# when nobody says. What a build takes, `/flow --<flag>` also passes to it (F26); publishing is typed each time.
EVERY_MODE = ("manual", "semi", "auto")
KEPT_FLAGS = {**{f: (EVERY_MODE, BY_DEFAULT[f]) for f in ("subagents", "verify", "hostile")},
              "dont-ask": (("manual",), False), "tips": (EVERY_MODE, True)}  # tips: the 💡 and the 💬 of a triage (F95)
PASS_FLAGS = ("subagents", "verify", "hostile")
TYPED_ONLY = ("act", "tracker")
DELEGATE = "delegate"  # of /feature, for one call (F201): the whole batch to one agent
RELEASE = "release"  # of /feature, which passes on what it was called with: nothing here reads it


def flag_words(text: str) -> dict[str, bool]:
    """`subagents,no-hostile`, with or without the dashes: each flag and whether it is on; the last one wins."""
    words = [w.lstrip("-") for w in text.replace(",", " ").split()]
    return {w.removeprefix("no-"): not w.startswith("no-") for w in words}


def refused(p: Project, flag: str) -> str | None:
    """Why this project cannot keep the flag, or None."""
    if flag in TYPED_ONLY:
        return T("flag.typed_only", flag=flag)
    if flag in (DELEGATE, split.MAX):
        return T("flag.one_call", flag=flag if flag == DELEGATE else f"subagents {flag}")
    if flag not in KEPT_FLAGS:
        return T("flag.unknown", flag=flag, flags=", ".join(f"--{f}" for f in KEPT_FLAGS))
    if p.mode not in KEPT_FLAGS[flag][0]:
        why = T("flag.auto_always") if p.mode == "auto" else T("flag.semi_yes")
        return T("flag.manual_only", flag=flag, why=why)
    return None


def kept(p: Project) -> dict[str, bool]:
    """The flags of flow.json that hold in this mode."""
    flags = p.cfg.get("flags")
    return {f: v for f, v in flags.items() if isinstance(v, bool) and not refused(p, f)} \
        if isinstance(flags, dict) else {}


def effort_of(p: Project, typed: str | None = None) -> str:
    """The effort of this call: typed, else kept in flow.json, else medium (F103)."""
    kept_one = p.cfg.get("effort")
    return typed or (kept_one if kept_one in tuple(EFFORTS) else "medium")


# F168: when the doctor speaks is each project's. With no word kept, the effort says it: who spends less is told
# later, who asks for more care is told earlier. `off` changes no limit: it silences the process, and is kept beside
# the limits it was typed over.
REMEDY_BY_EFFORT = {"low": "late", "medium": "standard", "high": "early"}
REMEDY_OFF = "off"
REMEDY_WORDS = (*SCHEDULES, REMEDY_OFF)


def _off_apart(written) -> tuple:
    """`off`, and what it was typed over: `"off"` alone, or `"off": true` beside the numbers."""
    if written == REMEDY_OFF:
        return None, True
    if isinstance(written, dict) and isinstance(written.get("off"), bool):
        return {k: v for k, v in written.items() if k != "off"} or None, written["off"]
    return written, False


def remedy_of(p: Project) -> dict:
    """When the doctor speaks in this project (F168): the `remedy` of flow.json, else the word of the effort kept. A
    word gives the three limits; numbers written by hand hold when the doctor can read them, and those of a word read
    as that word. `off` silences the process (no question, no hold of the close) and changes no limit: the alert is
    read by what `off` was typed over, else by the effort. `own` says the limits are the project's and not the
    effort's. A value nobody can read is as none, and `wrong` says so."""
    when, off = _off_apart(p.cfg.get("remedy"))
    word = REMEDY_BY_EFFORT[effort_of(p)]
    dose = {"word": word, "limits": SCHEDULES[word], "horizon": HORIZON, "off": off, "kept": off, "own": False, "wrong": False}
    if when is None:
        return dose
    numbers = (SCHEDULES[when], HORIZON) if when in tuple(SCHEDULES) else by_hand(when, SCHEDULES[word])
    if not numbers:
        return {**dose, "off": False, "kept": False, "wrong": True}
    named = next((w for w, three in SCHEDULES.items() if (three, HORIZON) == numbers), None)
    return {**dose, "word": named, "limits": numbers[0], "horizon": numbers[1], "kept": True, "own": True}


def remedy_to_keep(p: Project, word: str):
    """What `--config --remedy <word>` writes. `off` typed over limits of the project's own is kept beside them, so
    that it changes no limit; a word takes the place of everything."""
    dose = remedy_of(p)
    if word != REMEDY_OFF or not dose["own"]:
        return word
    return {"limits": list(dose["limits"]), "horizon": dose["horizon"], "off": True}


def remedy_said(dose: dict):
    """The `remedy` of a project as flow.json would say it: the word or the numbers, and `off` alone or beside them."""
    numbers = {"limits": list(dose["limits"]), "horizon": dose["horizon"]}
    if dose["off"]:
        return {**numbers, "off": True} if dose["own"] else REMEDY_OFF
    return dose["word"] or numbers


def remedy_row(p: Project) -> str:
    dose = remedy_of(p)
    when = f"{dose['word']} ({said_limits(dose['limits'])})" if dose["word"] else said_limits(dose["limits"])
    now = when if not dose["off"] else f"{REMEDY_OFF} · {when}" if dose["own"] else REMEDY_OFF
    return f"| remedy | {now} | {T('flags.effort_kept') if dose['kept'] else f'effort {effort_of(p)}'} |"


def flags_on(p: Project, typed: dict[str, bool] | None = None, effort: str | None = None) -> dict[str, bool]:
    """Each flag on or off: what was typed in this call, else what the project keeps, else the effort, else the
    default."""
    on = {**EFFORTS[effort_of(p, effort)], **kept(p), **(typed or {})}
    return {f: on.get(f, default) for f, (_, default) in KEPT_FLAGS.items()}


def flag_warnings(p: Project) -> list[str]:
    """A kept flag Flow cannot follow is wrong; one kept for another mode only waits for it."""
    effort = p.cfg.get("effort")
    wrong_effort = [] if effort is None or effort in tuple(EFFORTS) else \
        [f"{WRONG} {T('config.bad_effort', effort=json.dumps(effort, ensure_ascii=False))}"]
    wrong_remedy = [f"{WRONG} {T('config.bad_remedy', value=json.dumps(p.cfg['remedy'], ensure_ascii=False), allowed=', '.join(REMEDY_WORDS))}"] \
        if remedy_of(p)["wrong"] else []
    return language_warnings(p) + wrong_effort + wrong_remedy + _flag_warnings(p)


def language_warnings(p: Project) -> list[str]:
    """A `language` with no file is read by nobody (F47): Flow prints by the plan, or in English, and says so."""
    said = p.cfg.get("language")
    return [] if said is None or said in languages() else \
        [f"{WRONG} {T('config.bad_language', value=json.dumps(said, ensure_ascii=False), allowed=', '.join(languages()))}"]


def language_row(p: Project) -> str:
    code, origin = p.language_from
    where = {"kept": T("flags.effort_kept"), "plan": T("flags.language_plan"), "default": T("flags.default")}[origin]
    return f"| {T('flags.language')} | {words_of(code)['name']} (`{code}`) | {where} |"


def _flag_warnings(p: Project) -> list[str]:
    flags = p.cfg.get("flags", {})
    if not isinstance(flags, dict):
        return [f"{WRONG} {T('config.flags_object')}"]
    out = [f"{WRONG} {T('config.flag_bool', flag=f, value=json.dumps(v, ensure_ascii=False))}"
           for f, v in flags.items() if not isinstance(v, bool)]
    for f, v in flags.items():
        why = refused(p, f)
        if why and isinstance(v, bool):
            out.append(f"{STILL if f in KEPT_FLAGS else WRONG} `flags`: {why}")
    return out


def keep_flags(p: Project, words: dict[str, bool]) -> None:
    """Writes the flags typed now in flow.json; the others kept, and the rest of the file, stay as they are. One
    typed back to its default leaves the file, unless the effort kept speaks of it: there the default must be
    said to hold (F103)."""
    old = p.cfg.get("flags")
    back = {f for f, v in words.items() if f not in EFFORTS[effort_of(p)] and f in KEPT_FLAGS and v == KEPT_FLAGS[f][1]}
    flags = {**(old if isinstance(old, dict) else {}), **words}
    keep_member(p, "flags", {f: v for f, v in flags.items() if f not in back})


def keep_member(p: Project, key: str, value) -> None:
    """Writes one top-level member of flow.json, and the rest of the file as the author laid it out."""
    cfg = {**p.cfg, key: value}
    with p.cfg_path.open(encoding="utf-8", newline="") as f:
        text = f.read()
    member = f'{json.dumps(key)}: {json.dumps(value, ensure_ascii=False)}'

    def once(pairs):  # json keeps the last of two equal keys, so a doubled one would pass unseen
        if len({k for k, _ in pairs}) < len(pairs):
            raise ValueError("a key twice")
        return dict(pairs)

    def right(t: str) -> bool:
        try:
            return json.loads(t, object_pairs_hook=once) == cfg
        except ValueError:
            return False

    # The top-level member, whatever its value (an object, or what a hand left: nested or not), replaced in place;
    # a "flags" elsewhere (a project of `uses` with that name) is not it, so each one is tried (F100).
    tries = []
    for m in re.finditer(re.escape(json.dumps(key)) + r'\s*:\s*', text):
        try:
            end = json.JSONDecoder().raw_decode(text, m.end())[1]
        except ValueError:
            continue
        tries.append(text[:m.start()] + member + text[end:])
    eol = "\r\n" if "\r\n" in text else "\n"
    tries.append(re.sub(r"\s*\}\s*$", lambda _: f",{eol}  {member}{eol}}}{eol}", text))
    new = next((t for t in tries if right(t)), None)
    if new is None:  # laid out in a way the edit above does not know
        new = json.dumps(cfg, ensure_ascii=False, indent=2) + "\n"
    with p.cfg_path.open("w", encoding="utf-8", newline="") as f:
        f.write(new)
    p.cfg = cfg


def flags_table(p: Project) -> list[str]:
    held, on, effort = kept(p), flags_on(p), effort_of(p)
    by_effort = EFFORTS[effort]
    origin = lambda f: T("flags.kept") if f in held else f"effort {effort}" if f in by_effort else T("flags.default")
    return [T("flags.title", title=p.title, mode=p.mode), "", T("flags.columns"), "|---|:-:|---|",
            f"| effort | {effort} | {T('flags.effort_kept') if p.cfg.get('effort') in tuple(EFFORTS) else T('flags.default')} |",
            *(f"| `--{f}` | {T('flags.on') if on[f] else T('flags.off')} | {origin(f)} |" for f in KEPT_FLAGS),
            remedy_row(p), language_row(p), "", T("flags.how"), "", T("flags.remedy_how", words=", ".join(REMEDY_WORDS)), "",
            T("flags.language_how", languages=", ".join(languages()))]
