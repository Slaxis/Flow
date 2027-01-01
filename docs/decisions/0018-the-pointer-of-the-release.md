# 0018: the pointer of the release, and the leap

Status: accepted · 2026-12-20 · built 2026-12-21 (F105, F106)

## The author's words

- [D] "vamos so construir um conceito, que é o ponteiro do release [...] posiciona o ponteiro do release na feature ID e
  produz toda sequencia, um a um ou todo mundo, dependendo do modo habilitado".
- [D] "eu posso manualmente ir feature a feature testando ou jogar o ponteiro pra frente. eu to chamando esse processo de
  leap/adjustment. que é fazer um blocão de features pra testar depois ir lapidando".
- [D] 2026-12-21 "o leap manual aponta um release e vai iterando com aprovação e execução um a um".
- [D] "nao, so o teste do final", to whether the tries in the middle close the release.

## What was decided

1. **The track is saved** in the roadmap (`## Trilha`), one order for every session, with the pointer on it. `/roadmap`
   and `/test-notes` write the order, `/checklist` reads it, `/leap` moves the pointer.
2. **`/leap <id>`** builds every open feature up to the id, with what they depend on. `/release` never builds.
3. **By the mode:** `manual`, one plan, one yes and one build at a time, or all with `--dont-ask`; `semi`, one yes for
   the stretch; `auto`, no yes. In `manual` the report of a feature carries the plan of the next [P]: one stop
   per feature, not two.
4. **The pointer rules:** with a planned release open too, what the pointer asks for comes first.
5. **It may go back.** What was not built leaves the release; what is in `dev` stays.
6. **The end is the hand test,** the only one that closes. Corrections enter before the pointer, expansions after (a small one with the corrections, since 0033).
7. **The estimate** is the mean energy of a feature in the same mode × effort (decision 0017), or of all of them, and it
   says which.
