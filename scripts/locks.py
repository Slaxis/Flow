"""The locks of the repo that Flow is published from, read from what GitHub shows of it (T70, decision 0020).

    python scripts/locks.py                  asks GitHub about the repo of `origin`
    python scripts/locks.py --repo o/name    about another one

For each lock it says `on`, `off`, or `?` when GitHub could not be asked: an answer that did not come is never read
as a lock that is off. It sends the name of the repo and nothing else: no login, no token. It ends with 0 when every
lock is on. What nobody sees from outside (two-factor on the author's account) is not here: decision 0020 keeps the
author's word for it.
"""
from __future__ import annotations

import argparse
import http.client
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
API = "https://api.github.com"
A_RELEASE = "refs/tags/v1.2.3"


def repo_of(url: str | None) -> str | None:
    """`owner/name` of a GitHub remote, by https or by ssh; None for anything else."""
    m = re.fullmatch(r"(?:https://github\.com/|(?:ssh://)?git@github\.com[:/])([^/\s]+/[^/\s]+?)(?:\.git)?/?", (url or "").strip())
    return m.group(1) if m and a_repo(m.group(1)) else None


def a_repo(name: str | None) -> bool:
    """`owner/name`, each half a name and not a way up a path."""
    halves = (name or "").split("/")
    return len(halves) == 2 and all(re.fullmatch(r"[A-Za-z0-9_.-]+", h) and h.strip(".") for h in halves)


def ask(api: str, repo: str, path: str):
    """What GitHub answers, and why not when it does not: one of the two is None."""
    request = urllib.request.Request(f"{api}/repos/{repo}{path}", headers={
        "Accept": "application/vnd.github+json", "User-Agent": "flow-locks"})
    try:
        with urllib.request.urlopen(request, timeout=10) as answer:
            data = json.loads(answer.read().decode("utf-8"))
            return (data, None) if data is not None else (None, "GitHub answered nothing")
    except urllib.error.HTTPError as e:
        return None, f"GitHub answered {e.code}"
    except (OSError, ValueError, http.client.HTTPException) as e:
        return None, f"GitHub did not answer ({type(e).__name__})"


def matches(pattern: str, ref: str) -> bool:
    """A pattern as GitHub reads it, over a path: `*` and `?` stop at a `/`, and `**/` is any number of folders. A
    class in brackets is not read: it matches nothing, so a lock is said off before it is said on by mistake."""
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out, i = out + "(?:[^/]+/)*", i + 3
        else:
            out, i = out + {"*": "[^/]*", "?": "[^/]"}.get(pattern[i], re.escape(pattern[i])), i + 1
    return re.fullmatch(out, ref) is not None


def covers(ruleset: dict, ref: str) -> bool:
    names = (ruleset.get("conditions") or {}).get("ref_name") or {}
    hit = lambda patterns: any(p == "~ALL" or matches(str(p), ref) for p in patterns or [])
    return hit(names.get("include")) and not hit(names.get("exclude"))


def held(rulesets: list, target: str, ref: str, needed: set[str]) -> tuple[str, str]:
    """`on` when the active rulesets that cover the ref forbid, together, everything needed."""
    mine = [r for r in rulesets if isinstance(r, dict) and r.get("target") == target
            and r.get("enforcement") == "active" and covers(r, ref)]
    rules = {rule.get("type") for r in mine for rule in r.get("rules") or [] if isinstance(rule, dict)}
    names = ", ".join(str(r.get("name") or f"ruleset {r.get('id')}") for r in mine) if mine else "no active ruleset covers it"
    missing = sorted(needed - rules)
    return ("off", f"{names}; missing: {', '.join(missing)}") if missing else ("on", names)


def locks(on_main, rulesets, reporting) -> list[tuple[str, str, str]]:
    """Each lock, its state and why. The three are GitHub's answers, or the reason there is none: the rules that hold
    on `main` (GitHub says which branch is the default one, so it is never guessed here), the rulesets, and the
    private reporting."""
    out = []
    name = "`main` takes no forced push and no deletion"
    if isinstance(on_main, list):
        missing = sorted({"non_fast_forward", "deletion"} - {r.get("type") for r in on_main if isinstance(r, dict)})
        out.append((name, "off", f"missing: {', '.join(missing)}") if missing else (name, "on", "the rules GitHub applies to `main`"))
    else:
        out.append((name, "?", str(on_main)))
    name = "a release tag `v*` is never moved or deleted"
    out.append((name, *held(rulesets, "tag", A_RELEASE, {"update", "deletion"})) if isinstance(rulesets, list)
               else (name, "?", str(rulesets)))
    private = "a security problem is reported in private"
    if isinstance(reporting, dict) and isinstance(reporting.get("enabled"), bool):
        out.append((private, "on" if reporting["enabled"] else "off", "private vulnerability reporting"))
    else:
        out.append((private, "?", str(reporting)))
    return out


def read(api: str, repo: str):
    """The rules on `main`, the rulesets with their rules (the list comes without them), and the private reporting."""
    on_main, why_main = ask(api, repo, "/rules/branches/main?per_page=100")
    rulesets, why = ask(api, repo, "/rulesets?per_page=100")
    if isinstance(rulesets, list):
        for i, r in enumerate(rulesets):
            if isinstance(r, dict) and "rules" not in r:
                whole, why = ask(api, repo, f"/rulesets/{r.get('id')}")
                if whole is None:
                    rulesets = None
                    break
                rulesets[i] = whole
    elif rulesets is not None:
        rulesets, why = None, "GitHub answered something that is not a list"
    reporting, why_not = ask(api, repo, "/private-vulnerability-reporting")
    return ((on_main if on_main is not None else why_main), (rulesets if rulesets is not None else why),
            (reporting if reporting is not None else why_not))


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):  # the name of a ruleset is text of GitHub, in any letter
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="locks.py", description=__doc__.splitlines()[0])
    ap.add_argument("--repo", help="owner/name; by default, the one of `origin`")
    ap.add_argument("--api", default=API, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    repo = a.repo
    if repo is None:
        origin = subprocess.run(["git", "-C", str(REPO), "remote", "get-url", "origin"], capture_output=True, text=True)
        repo = repo_of(origin.stdout)
    if not a_repo(repo):
        print("locks: `origin` is not a GitHub repo; name one with --repo owner/name", file=sys.stderr)
        return 2
    found = locks(*read(a.api, repo))
    for name, state, why in found:
        print(f"{state:<3} {name}: {why}")
    return 0 if all(state == "on" for _, state, _ in found) else 1


if __name__ == "__main__":
    sys.exit(main())
