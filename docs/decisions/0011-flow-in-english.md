# 0011 · Flow in English

[D] 2026-12-18 · the author, in the notes of the test of 0.9.0: "tudo tem q estar em ingles a partir de
agora. flow is going international."

**Decision.** From now on, what Flow writes is in English: what a reader of the repo sees (the README, the
sheets, the theory), what Flow itself prints, and the new rows of the plan. The author's words are law:
they stay quoted as they were said, in the language they were said in.

**Answered** [D] 2026-12-18, "1k 2k 3k ... o resto ok": the whole repo (README, sheets, theory, skills,
`CHANGES`) and everything `flow.py` prints are in English; the reports of the skills, which are the model
speaking, stay in the language of each user (contract, section 9). The rows already in the plan stay as
they are; new ones are written in English. The conversation with the author stays in Portuguese until the author
says otherwise. `research/` follows the repo: the theory is translated (T42); `CLAUDE.md` says so when it is.

**Items.** P25 "Flow goes international": T40, T41, T42, F47, F48.

**Changed** [D] 2026-12-22, from a tester who asked for all of it in English: "vale um `/flow config --language <language_id>`"; "ok".
What `flow.py` prints follows the language of each project, `en` or `pt`, and not English for everyone (F47). The repo stays in English.

**Built** [D] 2026-12-23, "traduz o flow todo pra ingles primeiro [...] dai depois faz ele ser compativel a en pt. vamo deisar ele
internacional"; `/f` to the five answers proposed. Two steps, landed together so that no project of the author turns English unasked:

- **T80, Flow in English.** No script holds a text for the author: each asks for it by a key, and the texts live in
  `skills/flow/lang/<code>.json`, one file per language with the same keys and the same blanks (a test holds them). The
  vocabulary in the code is keys (the fates, the kinds, the chips, the remedies, the measures); a name typed in any
  language is read, and a ledger written before reads the same. The `/canon` skill, the report templates of every
  skill, `TESTING.md` and `docs/CHANGES.md` are in English; the remedies are `modularize`, `simplify`, `test`, `prune`,
  and the Portuguese names keep working.
- **F47, en / pt.** A project has one language: `language` in `flow.json`, written by the start (the language the
  person writes in) and changed by `/flow config --language <code>`; with no field, the language its plan is written in,
  by the headers of its tables; with no plan, English. So the projects that were there before go on in Portuguese with
  nothing typed. Changing it rewrites nothing of the plan. `flow.py --words` gives a skill the fixed words of a report
  in that language, so the reports of two sessions say the same.
- **Chosen words:** healthy, stable, debt, noise, align, critical; canon score; Instruction tip; Got it, First, Later;
  approved, added, changed, adapted, merged, removed, already planned, already there, answered, decision.
- **Stay as they are:** the plan of Flow itself (`ROADMAP`, `CHECKLIST`: the author's dated words) and the theory of
  the canon in `research/`, which gets its own item with EN / PT (T81).
- **A third language** is one more file in `lang/`.
