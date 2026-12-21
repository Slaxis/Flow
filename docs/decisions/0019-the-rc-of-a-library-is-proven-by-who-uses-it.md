# 0019: the rc of a library is proven by who uses it

Status: accepted · 2026-12-21 · built 2026-12-21 (F111 to F115)

## The author's words

- [D] "o teste de uma rc de lib sobe sozinho. Hoje, num workspace, eu testo o jogo, rodo o /test-notes nele, e depois
  tenho que subir na cabeça e digitar de novo que a rc da lib passou; com 4 libs e 3 jogos isso vira confirmar pra cima
  e pra baixo o tempo todo".
- [D] "uma nota cuja causa está na lib já vira pedido, então o ok é 'nenhuma nota caiu nela'".
- [D] "tudo lido e nada digitado, como já é com os pedidos".
- [D] "1 ok 2 ok 3 ok", to: the gate G4 takes the prover's ok; Flow only reads the rc; this comes before the education
  and the carousel.

## What was decided

1. **Flow never cuts an rc.** It reads the tags `v<version>-rc<n>` the author cut in the library. `/release` gains
   no way of cutting one.
2. **The verdict is written by the test of who uses the library** (F111): the notes line of a project carries, for
   each library of `uses` whose checkout stands on an rc, the tag, the commit, and ok or the requests that triage
   opened for it. The commit is what is proven; the tag is its name.
3. **The proof is read from above** (F112): the library's inbox and the workspace show, per project that uses it,
   moved, tested, ok. The newest rc is in proof until the final of its version is cut.
4. **The prover** (F113): a library names in `flow.json` the projects whose hand test is its own. The ok of each, for
   the newest rc of its version, is its hand test (G4). It is still the author testing by hand, the same commit,
   through who uses it; it is opt-in, by the library; with two provers, both. It holds while the library's branch is
   the code of that rc [P]: only the roadmap, the checklist and Flow's own
   files (`.claude/`) may change after the tag.
5. **The final on the commit of the rc is in use where the rc is** (F114): a request reads the commit the tag names in
   the library's own repo, so the game takes no new step.
6. **One open item moves a project to a library** (F115): the mark `lib@v1.2.0-rc1`; a new rc enters the item that is
   still open.

## What it leaves open

- The carousel (P47) keeps its plan: who opens the item of moving in each project (F81), one hand test for the round
  (F83).
- The satisfaction of the library counts only the tests typed in it: a prover's ok closes its release and is no note
  of its own [P].
- A final cut on a merge commit of the stable branch is not the commit of the rc: there the game still moves.
