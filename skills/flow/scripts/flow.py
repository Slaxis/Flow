"""Where a Flow project stands, read from its plan files and from git: the size of the plan, the piles
of the states, the open releases, the next skill to run, and the ledger. No model tokens are spent here.

    python flow.py                      the header, the piles and the open releases
    python flow.py --save S.json        ... and keep the numbers in S.json
    python flow.py --since S.json       ... with what changed since S.json (or git:REV, docs in git)
    python flow.py --top 10             the bar of a priority list of 10
    python flow.py --next               the one skill to run next
    python flow.py --auto [--go [plan|remedy]] [--flags subagents,verify]   the next step of the automatic /flow, as JSON
    python flow.py --config [FLAGS]     the flags this project keeps on; with FLAGS (subagents,no-hostile), keep them
    python flow.py --brief RELEASE|P1,P2   the plan of a release or of packs before they are built
    python flow.py --pack               the table of the open release, a line for each pack, and the one to build next; with no
                                        release cut, the same as --pack new
    python flow.py --pack RELEASE       the same table, of that release, with no suggestion
    python flow.py --pack new|- [--flags delegate|subagents]   the next features that no open release took, as JSON; with -, reads
                                        the files each one touches and prints the packs to run, one suggestion at the end
    python flow.py --pack P1 --show     one pack opened: the graph of its features and its story; builds nothing
    python flow.py --pack yes           writes the proposal in the roadmap: the packs of the next release
    python flow.py --pack P1,P3 [--flags F] [--high S]   the /feature that builds those packs of the plan
    python flow.py --split F1,F2 [--flags subagents,max]   how a batch is shared out among agents, from the files each feature
                                        touches (the JSON of --pack -); max is the most parallel split
    python flow.py --sync [--fix]       compare the states with git and the provider; --fix writes them
    python flow.py --keep               the last closed version kept: merged in the stable branch and tagged, here, with no checkout; with a
                                        remote it writes nothing, and says which commit is to be published
    python flow.py --ledger REV --ids A1,A2 [--model M] [--tests P/F/S] [--kind feature|release]
                    [--hostile bugs=1,old=2,hypotheses=0,questions=1,accepted=0,tokens=90000]
                    [--effort low|medium|high] [--flags verify] [--since S.json]
                                        append one line for a closed batch, counted from REV to HEAD, with what
                                        it really cost, read from the sessions of the agent; a
                                        batch also prints its canon block, against the last release's
                                        (S.json, kept by --save when the batch started, gives the state it started
                                        from and what was recommended)
    python flow.py --turns              each batch as state, action and reward, the reward read from its hand test
    python flow.py --canon RELEASE      measure the canon when a release is composed: one `kind: canon` line in
                                        the ledger, and what changed since the canon of the release before
    python flow.py --doctor             the health of the canon across the releases: the dossier of each measure,
                                        the episodes of alert and the smallest sequence of remedies
    python flow.py --config --remedy WORD   keep when the doctor speaks here: early, standard, late, or off (the
                                        process neither asks nor holds the close; the alert stays in the header)
    python flow.py --note [-]           the loose notes waiting; with -, keep one more, read from the standard input
    python flow.py --cases              what varies in the hand test (.claude/flow-cases.json) and which cases were already played
    python flow.py --case VERSION       keep the cases played in the test of a version, read from the standard input as JSON
                                        [--player] a player's, not the author's; [--broke F1] the items that fix what broke
    python flow.py --roll [N]           the case to play now, and why; N gives the next ones; [--touched -] what the delivery touched
    python flow.py --quadrant           the last 3 releases in the quadrant: the score, S̄, ρ
    python flow.py --engine [--effort X] [--high attack] [--flags ...]   what each of the five stations runs in this call: how
                                        many, what they see, the angle, how they join (engines.json); --high raises one
                                        station for one call, here and in --auto, --leap and --ledger
    python flow.py --energy             the energy of a feature, by mode and effort
    python flow.py --leap [ID] [--flags dont-ask,verify] [--effort high] [--go]
                                        the track: what is left up to the pointer of the release, and after it;
                                        with ID, moves the pointer there first; then the command that builds it
    python flow.py --json               everything, as JSON
    python flow.py --preset NAME        a flow.json to start from: indie, client, team or corporate
    python flow.py --config --language CODE   keep the language this project prints in (en, pt); the plan is not rewritten
    python flow.py --words [--language CODE]  the fixed words of a report in that language, for the skills; needs no project
    python flow.py --workspace          one row per project of the workspace
    python flow.py --inbox              what the other projects of the workspace ask of this one
    python flow.py --requests           what this project asked of the others, and where each stands
    python flow.py --project NAME ...   any call above, on a project of the workspace by its name

The project is the nearest folder, from the current one up, with `.claude/flow.json`:

    {
      "title": "🎷 Game B",           the name in the header
      "root": ".",                              where the docs live, from the folder of .claude/
      "roadmap": "docs/ROADMAP.md",
      "checklist": "docs/CHECKLIST.md",
      "version": "project.godot",               a file with the version (from root)
      "ids": "MCT",                             the letters of the features
      "hand_proof": ["T1"],                     the author's hand test: in no pack
      "git": true,                              whether root is a git repo the docs are committed in
      "ship": "pr",                             "pr" (feature → PR → integration) or "direct"
      "branches": {"integration": "dev", "stable": "main", "feature": "feature/"},
      "limits": {"built": 5, "review": 3},
      "size": {"ok": 1000, "max": 1500},       optional: the lines a feature may change; none in indie
      "provider": "github",                     "github" (through gh) or "none"
      "review": 0,                              approvals of someone else a PR needs before its merge
      "tracker": "none",                        "none", "github" or "jira": who owns releases and packs
      "origin": "harvested",                    the origin a new release takes: "harvested" or "planned"
      "uses": {"engine": "addons/engine"},      checkouts of other projects (from the folder of .claude/):
                                                read-only here, changed only through a request
      "flags": {"subagents": true},             optional: the flags kept on or off (--config writes them)
      "remedy": "late",                         optional: when the doctor speaks (early, standard, late, off; with
                                                none, by the effort), or its numbers written by hand:
                                                {"limits": [1.2, 2.4, 3.6], "horizon": 2}
      "core": ["src/engine.py"],                optional: the files where a mistake costs most; a feature that
                                                touches one gets two angles of the hostile review
      "ledger": ".claude/flow-ledger.jsonl"
    }

`ship`, `provider`, `review`, `tracker`, `origin` and `size` are what a preset fills (--preset), and
`preset` keeps its name: the header shows each field that differs from it, and a value Flow cannot read.
The presets: `indie` (alone,
commits straight to the integration branch), `client` (alone, a client's scope, PRs), `team` (PRs
reviewed by a peer) and `corporate` (PRs, a review, a tracker that owns the releases).

The plan. A feature is a row of a table `| Id | Item | ... |` of the roadmap; its last column holds a
version when its release closed. A pack is a row of `| Id | Pack | Features | Release |`. A release is a
row of `| Release | Packs | ... |`; a name that starts with x.y.z is closed. A feature's state is the
column `Estado` (or `State`) of a table of the checklist:

    todo → doing → built → review → dev → done

`done` also holds for a feature whose release has a version. With no `branches.integration`, a project
skips `review` and `dev`, and a feature closes as `done`. Observed truth wins: --sync
reads the branches (merged into the integration branch → `dev`) and, with the provider, the open PRs
(→ `review`); it never moves a state backwards.

The workspace. A folder above several projects may hold `.claude/flow-workspace.json`:

    {
      "title": "🎮 Arcade",
      "home": "engine",                         the project a session opened in this folder works on
      "projects": {"engine": "engine", "game-a": "own/GameA"}      name: folder of its .claude/
    }

A project asks another one for a change with a row of `| Id | Para | Pedido | Espera | Estado |` (or
`| Id | To | Request | Waits | State |`) in its own roadmap: `R1`, the name of the project asked, the
author's words, the features that wait for it. The project asked adopts it by writing `<asker>:R1` in the
row of the item it becomes. Nobody writes in the files of another project: where a request stands is
read from both plans (asked → adopted → delivered) and, with `uses`, from the tag `v<version>` in the
asker's checkout (→ in use). The asker closes the row with `done` in its state.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from step import engines
from turn import history
from pack import cut as cuts
from pack import forecast
from pack import proposal
from pack import round as rounds
from pack import run as running
from pack import split
from pack import table as tables
from pack.show import show
from release.asks import ASKED, asked_of, inbox, own_requests, request_lines, request_table, waited_on
from pack.blocks import answers, candidates, form_of, propose
from case.cases import case_table, keep_cases, said
from case.die import FIXED_IN, roll_lines
from health.doctor import ANSWERS, DUE, answer, screen, shape_line
from ledger.energy import energy_line, energy_table, per_feature, short
from step.engines import EFFORTS
from sources.gitwatch import git, observe
from sources.lang import T, languages, use, read as words_of
from ledger.ledger import REVIEWED, keep_line, ledger_lines, unread_line
from project.notes import keep_note, named as named_notes, note_table, take, waiting
from pack.packview import blank, lettered, pipelines, told, view
from project.plan import Plan, STATES, write_states
from project import recipe
from project.project import DEFAULTS, Project
from project.releases import WORDS, named as named_release, uncut
from project.version import versions_in
from project.workspace import WORKSPACE, Workspace
from release import map as release_map
from release.keep import NotKept, keep, some, unkept, went_on, what_was_tested
from release.rc import proof, proof_lines, verdict_lines, verdicts
from health.satisfaction import counts, hand_test, instruction_quality, notes_line, parse_notes, quality_line, satisfaction, satisfaction_line
from health.scoreboard import CANON_MEASURES, blind_lines, canon, canon_delta, ledger, quadrant_table, quadrants
from screen.screens import briefing, details, doctor_lines, header, prepare_auto, repo_warning, top, warnings, workspace_table
from step.settings import (DELEGATE, EVERY_MODE, KEPT_FLAGS, PASS_FLAGS, PRESETS, RELEASE, REMEDY_WORDS, TYPED_ONLY, effort_of, flag_words,
                      flags_on, flags_table, keep_flags, keep_member, preset, refused, remedy_of, remedy_said, remedy_to_keep)
from step.steps import auto_step, examined, next_line, settled, suggest
from project.track import move_pointer, pointer, refusal, stretch, track_table
from turn.turn import object_lines, turn_block

HERE = Path(__file__).resolve().parent


def _json(x, indent: int | None = None) -> None:
    print(json.dumps(x, ensure_ascii=False, indent=indent))


def refuse_language(code: str | None) -> None:
    """A language Flow has no file for is refused by name, before anything is written (F47)."""
    if code is not None and code not in languages():
        sys.exit(f"flow: {T('nothing_written')}\n- "
                 + T("config.bad_language", value=json.dumps(code, ensure_ascii=False), allowed=", ".join(languages())))


def refuse_remedy(word: str | None) -> None:
    """A word the doctor does not know is refused by name, before anything is written (F168)."""
    if word is not None and word not in REMEDY_WORDS:
        sys.exit(f"flow: {T('nothing_written')}\n- "
                 + T("config.bad_remedy_word", value=json.dumps(word, ensure_ascii=False), allowed=", ".join(REMEDY_WORDS)))


def cmd_preset(args) -> None:
    refuse_language(args.language)
    _json(preset(args.preset, args.language), 2)


def cmd_words(args) -> None:
    """The fixed words of Flow in one language (F47), for a skill to write its report with: the headers of the plan's
    tables, the fates, the kinds, the remedies, the chips and the headings of the reports. The language typed, else
    the project's, else English; it needs no project, so the start can ask before there is one."""
    refuse_language(args.language)
    code = args.language
    if code is None:
        try:
            code = Project.find(Path.cwd(), args.project).language
        except SystemExit:
            code = None
    code = use(code)
    said = words_of(code)
    _json({"language": code, "name": said["name"], "languages": languages(),
           **{group: said[group] for group in ("headers", "fates", "kinds", "remedies", "report")},
           "chips": {key: T(f"chip.{key}") for key in ("healthy", "stable", "debt", "noise", "align", "critical")},
           "measures": {m[0]: T(f"measure.{m[0]}") for m in CANON_MEASURES}}, 1)


def workspace_language(ws: Workspace) -> str | None:
    """The language a workspace is shown in: the one of its home, else of the first project it has."""
    home = ws.cfg.get("home")
    return next((p.language for n in ([home] if home else []) + list(ws.projects) if (p := Project.named(ws, n))), None)


def cmd_workspace(args) -> None:
    ws = Workspace.find(Path.cwd())
    if ws is None:
        sys.exit(f"flow: no .claude/{WORKSPACE} from here up")
    use(workspace_language(ws))
    print("\n".join(workspace_table(ws)))


def cmd_requests(args, now: Plan) -> None:
    """--inbox, what the others ask of this project; --requests, what it asks of them."""
    p = now.project
    if not p.ws or not p.name:
        sys.exit(f"flow: {p.title} is in no workspace (.claude/{WORKSPACE} above it, naming its folder)")
    rows, way, column = (inbox(p), T("req.way.to"), "from") if args.inbox else (own_requests(now), T("req.way.from"), "to")
    if args.json:
        return _json(rows, 1)
    if not rows:
        print(T("req.none", way=way, name=p.name))
    else:
        new = sum(1 for r in rows if r["status"] == ASKED)
        print(T("req.count", n=len(rows), way=way, name=p.name, new=new) + "\n")
        print("\n".join(request_table(rows, column)))
    pr = proof(p) if args.inbox else None
    if pr:  # the rc this library has in proof, and where each project that uses it stands (F112)
        print("\n" + "\n".join(proof_lines(pr)))


def cmd_top(args, now: Plan) -> None:
    print(top(now, args.top))


def cmd_notes(args, now: Plan) -> None:
    p = now.project
    named = versions_in(args.notes)
    try:
        if args.notes and len(named) != 1:
            raise ValueError(f"{args.notes!r}: say the one version tested, as {now['version']}")
        fates, kinds = parse_notes(args.fates, args.kinds)
        if args.conflicts < 0:
            raise ValueError(f"--conflicts {args.conflicts}: a count is 0 or more")
        asked, loose = asked_of(now, args.asked), named_notes(p, args.loose)
        fixing = rounds.named(now, kinds, round=args.round, ideas=args.ideas)
    except ValueError as e:
        sys.exit(f"flow: --notes {e}; nothing written")
    tested_version = ".".join(map(str, named.pop())) if named else now["version"]
    rcs = verdicts(p, asked)
    line, before = hand_test(p, now, tested_version, fates, kinds, args.conflicts, rcs, fixing)
    said = [notes_line(line, before), *filter(None, [unread_line(p)])]  # all that reads the ledger comes before the line is written (F242)
    keep_line(p, line)
    take(p, loose)
    print("\n".join(said))
    print("\n".join(verdict_lines(rcs)), end="\n" if rcs else "")
    sat = satisfaction_line(satisfaction(p))
    if sat and not p.result_only:
        print(sat)
    if flags_on(p, flag_words(args.flags))["tips"]:  # off: no word on the prompt (F95); q is still worked out from the ledger
        print(quality_line(instruction_quality(p)))


def cmd_note(args, now: Plan) -> None:
    p = now.project
    if args.note:
        try:
            if args.note != "-":
                raise ValueError(T("note.stdin"))
            keep_note(p, now["version"], sys.stdin.buffer.read())
        except (ValueError, OSError) as e:  # nothing typed, not UTF-8, or a file that cannot be written
            sys.exit(f"flow: --note: {e}; {T('nothing_written')}")
        print(f"📝 {T('note.kept')} · {T('note.waiting', n=len(waiting(p)))}")
    elif args.json:
        _json({"notes": waiting(p)}, 1)
    else:
        print("\n".join(note_table(p)))


def cmd_case(args, now: Plan) -> None:
    named = versions_in(args.case)
    try:
        if len(named) != 1:
            raise ValueError(f"{args.case!r}: say the one version tested, as {now['version']}")
        broke = [i.strip() for i in args.broke.split(",") if i.strip()]
        lost = [i for i in broke if i not in now["state"]]
        if lost:
            raise ValueError(T("die.no_item", ids=", ".join(lost)))
        found = keep_cases(now.project, ".".join(map(str, named.pop())), sys.stdin.buffer.read(), args.player, broke,
                           frozenset(i for i, s in now["state"].items() if s in FIXED_IN))
    except (ValueError, OSError) as e:
        sys.exit(f"flow: --case: {e}; {T('nothing_written')}")
    print("\n".join(f"🎲 {T('case.kept')}: {said(c)}" for c in found))


def cmd_cases(args, now: Plan) -> None:
    try:
        print("\n".join(case_table(now.project)))
    except (ValueError, OSError) as e:
        sys.exit(f"flow: --cases: {e}")


def cmd_roll(args, now: Plan) -> None:
    try:
        if args.touched not in ("", "-"):
            raise ValueError(T("die.sent"))
        if not (args.roll.isdecimal() and int(args.roll)):
            raise ValueError(T("die.nth"))
        sent = sys.stdin.buffer.read() if args.touched else b""
        print("\n".join(roll_lines(now.project, now["version"], now["state"], int(args.roll), sent)))
    except (ValueError, OSError) as e:
        sys.exit(f"flow: --roll: {e}")


def usual_energy(p: Project, effort: str | None) -> float | None:
    """The mean energy of a feature here: in this mode and effort, or in all of them."""
    lines = ledger_lines(p)
    mean = per_feature(lines, p.mode, effort_of(p, effort)) or per_feature(lines)
    return mean and mean[0]


def cmd_split(args, now: Plan) -> None:
    """How `/feature [ids] --subagents` shares a batch out (F200)."""
    p, typed = now.project, flag_words(args.flags)
    try:
        form_of(typed)  # one agent or several: both typed is refused
        found = split.batch(now, args.split, waited_on(now))
        said, rest = answers(sys.stdin.buffer.read(), found, p.root)
    except ValueError as e:
        sys.exit(f"flow: --split: {e}")
    print("\n".join(split.view(found, said, bool(rest["one_writer"]), typed.get(split.MAX, False), usual_energy(p, args.effort))))


def cmd_pack(args, now: Plan) -> None:
    p, release = now.project, running.current(now)
    args.pack = args.pack.lower() if args.pack.lower() in WORDS else args.pack
    if not args.pack and release:
        proposal.drop_old(p)
        return print("\n".join(table_of(now, release, suggest=True)))
    if args.pack not in WORDS and (named := named_release(now, args.pack)):
        return print("\n".join(table_of(now, named)))
    try:
        if args.pack == "yes":
            return print("\n".join(accepted(now)))
        if args.show and args.pack not in ("", "new", "-"):
            screen, then = show(p, now, args.pack, waited_on(now))
            return print("\n".join([*screen, "", then or next_line(now)]))
        if args.pack not in ("", "new", "-"):
            return _json(running.run(p, now, args.pack, waited_on(now), flag_words(args.flags), args.effort, args.high), 1)
        found = candidates(now, waited_on(now))
        if args.pack != "-":
            return _json({"candidates": found}, 1)
        form = form_of(flag_words(args.flags))
        said, rest = answers(sys.stdin.buffer.read(), found, p.root)
        cut, held = propose(found, said)
        named = uncut(now) or {"name": "", "sees": ""}
        cut = cuts.numbered(now, cut, rest["release"] or named["name"])
        if cut and rest["blocks"] is None:
            return _json({"release": named["name"], "sees": named["sees"], "blocks": blank(cut, found, said)}, 1)
        if cut:
            cut, rest["release"] = told(cut, rest["blocks"]), cuts.release_name(now, rest["release"] or named["name"])
        ways = pipelines(cut, form, rest) if cut else {}
        screen = view(f"{p.title} · v{now['version']}", cut, found, held, usual_energy(p, args.effort), form, rest, ways)
    except ValueError as e:
        sys.exit(f"flow: --pack: {e}")
    if cut:
        proposal.keep(p, rest["release"], rest["sees"] or named["sees"], cut, said, bool(rest["one_writer"]), lettered(ways))
    else:
        proposal.drop(p)
    print("\n".join(screen))


def cmd_map(args, now: Plan) -> None:
    """The map of the releases (F271); with `--fix`, the ones with no id get theirs first."""
    if args.fix:
        try:
            done = release_map.number(now.project, now)
        except ValueError as e:
            sys.exit(f"flow: --map: {e}")
        now = Plan.load(now.project)
        print(release_map.numbered(done) + "\n")
    print("\n".join([*release_map.view(now), "", next_line(now)]))


def accepted(now: Plan) -> list[str]:
    """The author's yes to the cut proposed: the roadmap gets it, and the forecast of its files stays on this machine."""
    p = now.project
    said = proposal.waiting(p)
    release = cuts.accept(p, now, said)
    forecast.keep(p, release, **{k: said.get(k) for k in ("files", "alone", "one_writer", "pipelines")}, follows=None)
    proposal.drop(p)
    now = Plan.load(p)
    return [T("cut.done", name=release, n=len(said["blocks"])), "", *table_of(now, named_release(now, release), suggest=True)]


def table_of(now: Plan, release: dict, suggest: bool = False) -> list[str]:
    """The table of a release; bare `/pack` ends it with what to type next, the only suggestion of the screen (F222)."""
    rows = tables.lines(now.project, now, release, waited_on(now), settled(now).out)
    return tables.view(now, release, rows) + (["", not unkept(now) and tables.suggestion(rows) or next_line(now)] if suggest else [])


def cmd_canon(args, now: Plan) -> None:
    p = now.project
    block = canon_delta(*canon(p, now, args.canon))
    if p.result_only:  # measured and kept, and no part of the report (F255)
        print("flow: the canon is measured and kept; with `explain: result` the report carries none of it", file=sys.stderr)
    else:
        print("\n".join(block))


def _off_line(dose: dict) -> str:
    """The 🔕 line of the screen: what brings the question back with the alert read as it is, the word of the limits
    in force. Numbers no word names stay as they are only by the author's hand."""
    return T("doctor.off", word=dose["word"]) if dose["word"] else T("doctor.off_hand")


def _answered(word: str, found: dict, off: bool) -> str:
    """Which line confirms the answer. A no says what goes on after it, and that is the process's to say: with
    `remedy: off` only the alert of the header goes on, at any level; under time for the remedy nothing was asking."""
    if word != "no":
        return word
    if off:
        return "no_off"
    return word if found["level"] >= DUE else "no_warning"


def cmd_doctor(args, now: Plan) -> None:
    """The doctor's screen, read with the limits of the project (F168); with `yes`, `no` or `unconfirmed`, keeps
    the answer to its first remedy (F167, F257)."""
    p = now.project
    dose, found = remedy_of(p), examined(p)
    off = dose["off"]
    if args.doctor:
        if not (found and found["treatment"]):
            sys.exit(f"flow: {T('nothing_written')}\n- {T('doctor.no_remedy')}")
        line = answer(p, found, args.doctor)
        print(T(f"doctor.answered.{_answered(args.doctor, found, off)}", v=line["version"], command=found["treatment"][0]["command"]))
        return
    if args.json:
        return _json(found and {**found, "off": off}, 1)
    print("\n".join(screen(p.title, found, shape_line(recipe.named(p), recipe.known())) + (["", _off_line(dose)] if off and found else [])))


def cmd_quadrant(args, now: Plan) -> None:
    p = now.project
    rows = quadrants(p)
    if args.json:
        _json({"releases": rows}, 1)
    else:
        print("\n".join(quadrant_table(rows)) if rows else T("canon.none"))


def built_with(on: dict[str, bool], typed: dict[str, bool]) -> list[str]:
    """The flags of a batch, as its line keeps them: the ones that were on, and how its agents were asked for."""
    return [f for f in PASS_FLAGS if on[f]] + [DELEGATE] * typed.get(DELEGATE, False) + [split.MAX] * (on["subagents"] and typed.get(split.MAX, False))


def cmd_ledger(args, now: Plan) -> None:
    p = now.project
    if git(p.root, "rev-parse", "--verify", "--quiet", f"{args.ledger}^{{commit}}") is None:
        why = repo_warning(p)
        sys.exit(f"flow: --ledger {args.ledger} is not a commit of {p.root}; nothing written"
                 + (f"\nflow: {why}" if why else ""))
    try:
        found = counts(args.hostile, REVIEWED, "counts of the hostile review") if args.hostile else None
    except ValueError as e:
        sys.exit(f"flow: --hostile {e}; nothing written")
    before = ledger_lines(p)
    typed = engines.raised(flag_words(args.flags), args.high)
    ids = [i for i in args.ids.split(",") if i]
    turn = began(p, now, args.since, ids) if args.kind == "feature" else {}
    if typed.get(DELEGATE):  # one agent in series: a `subagents` kept, or turned on by the effort, gives way
        typed["subagents"] = False
    line = ledger(p, now, args.ledger, ids, args.model, args.tests, args.kind, found,
                  {"mode": p.mode, "effort": effort_of(p, args.effort), "flags": built_with(flags_on(p, typed, args.effort), typed),
                   "high": args.high, **turn})
    why, objects, unread = line.pop("why", None), line.pop("objects", {}), line.pop("unread", {})
    print(json.dumps(line, ensure_ascii=False, default=int))
    print("\n" + ("\n".join(turn_block(line, before, now["names"], why, unread, p.result_only)) if args.kind == "feature" else energy_line(line)))
    if not p.result_only and (mixed := blind_lines(unread) + object_lines(objects)):
        print("\n" + "\n".join(mixed))


def began(p: Project, now: Plan, start: str | None, ids: list[str]) -> dict:
    """The turn of a batch, for its line (F192): the state it started from and what was recommended, when its start was kept,
    and the state after. With none, the line goes without them, and it is said."""
    try:
        kept, why = history.read_start(p, start)
    except ValueError as e:
        sys.exit(f"flow: --since: {e}; {T('nothing_written')}")
    if why:
        print(f"flow: {why}", file=sys.stderr)
    return {**kept, "after": history.close(p, now, examined(p), ids)}


def cmd_turns(args, now: Plan) -> None:
    p = now.project
    found = history.turns(ledger_lines(p))
    if args.json:
        return _json({"turns": found}, 1)
    print("\n".join(history.table(p.title, found)))


def cmd_engine(args, now: Plan) -> None:
    """What each station runs in this call (F206): the blueprint, by the effort, the flags and the stations raised."""
    p, effort = now.project, effort_of(now.project, args.effort)
    rows = engines.running(effort, flags_on(p, engines.raised(flag_words(args.flags), args.high), args.effort), args.high)
    if args.json:
        return _json({"effort": effort, "high": args.high, "stations": rows}, 1)
    print("\n".join(engines.table(p.title, effort, rows)))


def stations_raised(args) -> list[str]:
    """The stations of `--high`, for this call only: one that cannot be raised is refused before anything runs."""
    try:
        high = engines.stations(args.high, flag_words(args.flags))
        if high and args.config is not None:
            raise ValueError(T("flag.one_call", flag=f"high {high[0]}"))
    except ValueError as e:
        sys.exit(f"flow: {T('nothing_written')}\n- {e}")
    return high


def cmd_energy(args, now: Plan) -> None:
    p = now.project
    print("\n".join(energy_table(p.title, ledger_lines(p), EVERY_MODE, tuple(EFFORTS))))


def cmd_leap(args, now: Plan) -> None:
    """Bare, the track and where the pointer stands on it; with an id, moves the pointer there first. Then what runs."""
    p = now.project
    if args.leap:
        typed_id = args.leap.strip().lower()
        to = next((i for i in now["state"] if i.lower() == typed_id), args.leap.strip())
        why = refusal(now, to)
        if why:
            sys.exit(f"flow: {why}; {T('nothing_written')}")
        move_pointer(p.root / p.cfg.get("roadmap", DEFAULTS["roadmap"]), to)
        now = Plan.load(p)
    typed = flag_words(args.flags)
    st = auto_step(now, args.go or typed.get("dont-ask", False), typed, args.effort, leap=True, high=args.high)
    ids = stretch(now)
    cost = estimate(now, len(ids), args.effort)
    if args.json:
        return _json({"track": now.get("track"), "stretch": ids, "estimate": cost, "step": st})
    print("\n".join(track_table(now)))
    if pointer(now):
        step = suggest(now) if p.mode == "manual" and not ids else \
            f"👉 `{st['run'] or st.get('then') or T('leap.notes_command')}` · {st['why']}"
        print("\n" + (f"{cost}\n\n" if cost else "") + step)


def estimate(now: Plan, n: int, typed: str | None = None) -> str | None:
    """What a stretch of n features may cost: the mean measured in this mode and effort, or in all of them (F3)."""
    p = now.project
    lines, effort = ledger_lines(p), effort_of(p, typed)
    here, any_ = per_feature(lines, p.mode, effort), per_feature(lines)
    if not n or not any_:
        return None
    mean, seen = here or any_
    where = T("energy.here", mode=p.mode, effort=effort) if here else T("energy.anywhere")
    return T("energy.estimate", total=short(mean * n), mean=short(mean), seen=seen, where=where)


def cmd_sync(args, now: Plan) -> None:
    p = now.project
    seen, notes = observe(p, now["state"], STATES)
    why = repo_warning(p)
    for n in ([why] if why else []) + notes:
        print(f"! {n}")
    if not seen:
        print(T("sync.same"))
    for i, s in seen.items():
        print(f"{i}: {now['state'][i]} -> {s}")
    if args.fix and seen:
        for i in write_states(p, seen):
            print(T("sync.not_listed", id=i))
        now = Plan.load(p)
    if args.json:
        cmd_json(args, now)


def cmd_keep(args, now: Plan) -> None:
    """Keeps the last closed version (F256). With a remote it writes nothing: it says what the author's own command has to take."""
    p, found = now.project, unkept(now)
    if not found:
        return print(T("keep.nothing"))
    try:
        sha, texts = (what_was_tested if found["remote"] else keep)(now, found)
    except NotKept as why:
        sys.exit(f"flow: {why}; {T('nothing_written')}")
    after = T("keep.went_on") if went_on(p, found, sha) else ""
    print(T("keep.to_publish" if found["remote"] else "keep.done", v=found["version"], stable=found["stable"], commit=sha[:7]) + after + (T("keep.texts", files=some(texts)) if texts else ""))


def cmd_json(args, now: Plan) -> None:
    p = now.project
    _json({**now, "name": p.name, "workspace": str(p.ws.home) if p.ws else None, "piles": now.piles(),
           "next": suggest(now), "inbox": inbox(p), "asked": own_requests(now)}, 1)


def news() -> list[str]:
    """After an update of Flow (F134): the two versions and the rows of the changelog between them. The update keeps
    the two versions outside the project; the first header shows them and clears them. Where the home cannot be
    written (a sandbox), it is said again until it can: said twice is better than never."""
    try:
        import update  # here, and not on top: it names the home folder, and a machine with none still runs every command
        move = update.waiting(__file__)
    except (OSError, RuntimeError):
        return []
    if not move:
        return []
    try:
        update.shown()
    except OSError:
        pass
    rows = update.changes(*move)
    out = [T("news.title", before=move[0], after=move[1]), *(f"- **{v}** · {text}" for v, text in rows[:update.SHOWN])]
    if len(rows) > update.SHOWN:
        out.append(T("news.more", n=len(rows) - update.SHOWN, path=update.CHANGELOG.as_posix()))
    return out


def cmd_auto(args, now: Plan) -> None:
    said = news()
    _json({**auto_step(now, args.go, flag_words(args.flags), args.effort, high=args.high), **({"news": said} if said else {})})


def cmd_config(args, now: Plan) -> None:
    """The flags the project keeps on; with flags, writes them first. One refused, and nothing is written."""
    p = now.project
    words = flag_words(args.config)
    # turning off what cannot be kept takes nothing from the author: it cleans a leftover of another mode
    why = [w for w in (refused(p, f) for f, on in words.items() if on or f not in KEPT_FLAGS) if w]
    if why:
        sys.exit(f"flow: {T('nothing_written')}\n" + "\n".join(f"- {w}" for w in why))
    refuse_language(args.language)
    refuse_remedy(args.remedy)
    if args.language:  # the table below already comes in it
        keep_member(p, "language", args.language)
        use(args.language)
    if args.effort:  # first: the flags typed beside it are written against it
        keep_member(p, "effort", args.effort)
    if args.remedy:
        keep_member(p, "remedy", remedy_to_keep(p, args.remedy))
    if words:
        keep_flags(p, words)
    _json({**flags_on(p), "effort": effort_of(p), "remedy": remedy_said(remedy_of(p)), "language": p.language}) if args.json \
        else print("\n".join(flags_table(p)))


def cmd_brief(args, now: Plan) -> None:
    print("\n".join(briefing(now, args.brief)))


def cmd_prepare_auto(args, now: Plan) -> None:
    _json(prepare_auto(now))


def cmd_next(args, now: Plan) -> None:
    print(next_line(now))


def cmd_header(args, now: Plan) -> None:
    """No command: where the project stands, and what changed --since a saved plan or a git revision."""
    p = now.project
    before = None
    if args.since:
        before = Plan.load(p, args.since[4:]) if args.since.startswith("git:") else \
            json.loads(Path(args.since).read_text(encoding="utf-8"))
    said = [] if args.save and not args.since else news()  # a call that only keeps the numbers is no reply
    if said:
        print("\n".join(said) + "\n")
    print("\n".join(header(now, before)))
    extra = details(now, before) + request_lines(now) + [f"- {line}" for line in doctor_lines(p) + warnings(p)]
    if extra:
        print("\n" + "\n".join(extra))
    if args.save:
        args.save.parent.mkdir(parents=True, exist_ok=True)
        start = history.start(p, now, examined(p), auto_step(now, go=True))
        args.save.write_text(json.dumps({**now, "start": start}, ensure_ascii=False, indent=1), encoding="utf-8")


# The option that calls each command. With more than one typed, the first of the table runs, so the order is
# part of the behavior: --json comes after the commands that take it as their format.
ANYWHERE = {"preset": cmd_preset, "workspace": cmd_workspace, "words": cmd_words}  # need no project
COMMANDS = {"note": cmd_note, "case": cmd_case, "cases": cmd_cases, "roll": cmd_roll, "pack": cmd_pack, "map": cmd_map, "split": cmd_split, "inbox": cmd_requests, "requests": cmd_requests, "top": cmd_top, "notes": cmd_notes, "canon": cmd_canon,
            "doctor": cmd_doctor, "quadrant": cmd_quadrant, "ledger": cmd_ledger, "energy": cmd_energy, "engine": cmd_engine, "turns": cmd_turns,
            "leap": cmd_leap, "keep": cmd_keep, "sync": cmd_sync, "config": cmd_config,
            "json": cmd_json, "auto": cmd_auto, "brief": cmd_brief, "prepare_auto": cmd_prepare_auto, "next": cmd_next}


def command(table: dict, args):
    return next((run for name, run in table.items() if getattr(args, name) not in (None, False)), None)


def _joined(option: str) -> tuple:
    """The flags with dashes that are the value of this option: the ones it can keep or refuse by name, and in `--flags` all
    that /feature takes."""
    mine = (*KEPT_FLAGS, *TYPED_ONLY, DELEGATE, split.MAX)
    return {"--config": mine, "--flags": (*mine, RELEASE)}.get(option, ())


def dashed(argv: list[str]) -> list[str]:
    """`--config --subagents --no-hostile` as `--config=--subagents,--no-hostile`: argparse takes a value with
    dashes for an option; each flag after the first joins the same value (F96)."""
    out: list[str] = []
    valued_options = ("--effort", "--language", "--remedy")
    argv = [part for a in argv  # `--language=en` is `--language en`, as argparse reads it
            for part in (a.split("=", 1) if a.split("=", 1)[0] in valued_options and "=" in a else [a])]
    for valued in valued_options:
        i = next((k for k, a in enumerate(argv) if a == valued), None)
        if i is not None:  # `--config --effort low --verify`: the level is no flag, so it goes to the end (F103)
            argv = argv[:i] + argv[i + 2:] + argv[i:i + 2]
    for a, after in zip(argv, [*argv[1:], ""]):
        if a == "--hostile" and "=" in after and not after.startswith("-"):
            out.append(a)  # the counts of the ledger, not the flag of the same name (F3)
        elif out and out[-1] in ("--config", "--flags") and not a.startswith("-"):
            out[-1] += f"={a}"  # `--config a,b` is `--config=a,b`, so a dashed flag after it joins too
        elif out and a.lstrip("-").removeprefix("no-") in _joined(out[-1].split("=", 1)[0]):
            out[-1] += f"{',' if '=' in out[-1] else '='}{a}"
        else:
            out.append(a)
    return out


def options() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="flow.py", description=__doc__.splitlines()[0])
    ap.add_argument("--save", type=Path, metavar="FILE")
    ap.add_argument("--since", metavar="FILE|git:REV")
    ap.add_argument("--top", type=int, metavar="N")
    ap.add_argument("--next", action="store_true")
    ap.add_argument("--auto", action="store_true")
    ap.add_argument("--go", nargs="?", const=True, default=False, choices=("plan", "remedy"), metavar="KIND")
    ap.add_argument("--flags", default="")
    ap.add_argument("--brief")
    ap.add_argument("--config", nargs="?", const="", metavar="FLAGS")
    ap.add_argument("--effort", choices=tuple(EFFORTS))
    ap.add_argument("--high", action="append", metavar="STATION")
    ap.add_argument("--engine", action="store_true")
    ap.add_argument("--turns", action="store_true")
    ap.add_argument("--language", metavar="CODE")
    ap.add_argument("--remedy", metavar="WORD")
    ap.add_argument("--words", action="store_true")
    ap.add_argument("--prepare-auto", action="store_true")
    ap.add_argument("--sync", action="store_true")
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--ledger", metavar="REV")
    ap.add_argument("--canon", metavar="RELEASE")
    ap.add_argument("--quadrant", action="store_true")
    ap.add_argument("--energy", action="store_true")
    ap.add_argument("--leap", nargs="?", const="", metavar="ID")
    ap.add_argument("--doctor", nargs="?", const="", choices=("", *ANSWERS), metavar="yes|no|unconfirmed")
    ap.add_argument("--note", nargs="?", const="", metavar="-")
    ap.add_argument("--pack", nargs="?", const="", metavar="RELEASE|new|-|yes|P1,P2")
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--map", action="store_true")
    ap.add_argument("--split", metavar="IDS")
    ap.add_argument("--notes", metavar="VERSION")
    ap.add_argument("--case", metavar="VERSION")
    ap.add_argument("--player", action="store_true")
    ap.add_argument("--broke", default="", metavar="F1,F2")
    ap.add_argument("--cases", action="store_true")
    ap.add_argument("--roll", nargs="?", const="1", metavar="N")
    ap.add_argument("--touched", default="", metavar="-")
    ap.add_argument("--loose", default="", metavar="IDS")
    ap.add_argument("--fates", default="")
    ap.add_argument("--kinds", default="")
    ap.add_argument("--conflicts", type=int, default=0)
    ap.add_argument("--round", metavar="F8,F9")
    ap.add_argument("--ideas", metavar="F9")
    ap.add_argument("--asked", default="", metavar="R7,R8")
    ap.add_argument("--ids", default="")
    ap.add_argument("--model", default="")
    ap.add_argument("--tests", default="")
    ap.add_argument("--hostile", default="")
    ap.add_argument("--kind", default="feature", choices=["feature", "release"])
    ap.add_argument("--preset", choices=sorted(PRESETS))
    ap.add_argument("--workspace", action="store_true")
    ap.add_argument("--inbox", action="store_true")
    ap.add_argument("--requests", action="store_true")
    ap.add_argument("--project", metavar="NAME")
    return ap


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    args = options().parse_args(dashed(sys.argv[1:] if argv is None else argv))
    run = command(ANYWHERE, args)
    if run:
        run(args)
        return 0
    p = Project.find(Path.cwd(), args.project)
    use(p.language, p.result_only)
    args.high = stations_raised(args)
    (command(COMMANDS, args) or cmd_header)(args, Plan.load(p))
    return 0


if __name__ == "__main__":
    sys.exit(main())
