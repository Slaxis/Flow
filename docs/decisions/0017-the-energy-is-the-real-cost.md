# 0017: the energy is the real cost, by mode and effort

Status: accepted · 2026-12-21 · built 2026-12-21 (F3)

## The author's words

- [D] "o custo real é um dado valioso demais e tem q entrar, é a base da energia do kalman. e eu quero medir energia
  no cartesiano modo x effort, entende?"
- [D] 2026-12-14 · `E_t` is the tokens spent to take `C_t` to `C_{t+1}` (`research/canon-theory.md`).

## What was decided

1. **Measured, not reported.** `flow.py --ledger` reads what the batch cost from the sessions Claude Code keeps on
   this machine (`energy.py`): the counters, the model and the time of each answer, never what was said. It sends
   nothing anywhere. No session found → the line has no `cost`, and the output says so.
2. **The raw counters stay in the line** (`cost.main` and `cost.agents`, by model): fresh input, cache written for 5
   minutes and for 1 hour, cache read, output. Any other definition of energy can be worked out from them later.
3. **The unit** [P]: one fresh input token of the same model. Each kind of token weighs its price over that one's
   (`skills/flow/energy.json`, with the source and the day it was read): output 5, cache written 1.25 or 2, cache read
   0.1 or less. Added with no weight, the cache read would be nearly all of the number, and it is the cheapest token.
   The unit is per model: energies of different models do not compare in money.
4. **The window:** from the base commit of the batch to the line, or from the line before, when that is later, so
   nothing counts twice. What was spent between the line before and the base is `talk`: the conversation that led to
   the batch, kept apart. It is everything said in the folder in that time, so another subject inside it counts too.
5. **The cartesian product:** each line keeps the `mode`, the `effort` and the flags of its batch, and
   the size of the skills that built it (`skills_tokens`), and
   `flow.py --energy` shows the mean energy of a feature in each mode × effort, with how many features it comes from.
   An empty cell says so. It is a mean of what was built there, not an experiment: features differ in size.
6. **It is never a target** for the agent, as the rest of the ledger.

7. **A model with no price read is said, never silent (F146).** `energy.json` names every model whose prices were read. One
   that is not there weighs by the common weights, and the block of the turn, the line of a release that closes and `--energy` name it. The energy of a line
   is weighed again from its tokens each time it is read, so a weight put right corrects the batches before it, with the
   file untouched. On 2026-12-22 the 5.6 models were missing: reading their cache counted at 0.1 instead of 0.05.

## What the batches before it cost

Measured on 2026-12-21 by the same code; their lines did not keep mode nor effort, so they are in no cell.

| Batch | Energy | Per feature | Agents | Talk before |
|---|--:|--:|--:|--:|
| F88 | 623k | 623k | 165k | 265k |
| F90 | 769k | 769k | 0 | 0 |
| F91, F21, F92 | 1.2M | 404k | 524k | 333k |
| F94 | 108k | 108k | 0 | 199k |
| F95 | 716k | 716k | 450k | 54k |
| F93 | 501k | 501k | 173k | 212k |
| F96, F97, F98 | 1.2M | 417k | 686k | 0 |
| F99, F100, F101 | 1.2M | 404k | 690k | 327k |
| F103 | 1.5M | 1.5M | 482k | 140k |
