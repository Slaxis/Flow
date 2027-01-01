# 0013: approval, correction, expansion

Status: accepted · 2026-12-19 · built 2026-12-19 (F49)

## The author's words

- [D] "mudança (change) e nova coisa (inclusão) não são "ruins", na verdade, é mais criatividade por conta do
  que o release expandiu. então é expansão. Aprovação, correção, expansão. são 3 cores, 3 emoções. Aprovação é
  verde, expansão também é bom pq é evolução que foi aberta pela feature (mas muda o ponto de satisfação) e
  correção é ruim."
- [D] "7 coisa boa 8 sim 9 sim", to the questions on the formula, on the close of a release and on the past.
- [D] "a revisão hostil vai me apresentar e eventualmente eu vou aceitar, ou nao? ai entraria": a finding the
  author accepts is a correction.

## What was decided

1. **Three kinds.** 🟢 approval `a`; 🔵 expansion `x`: it works, and the author wants it different or wants
   more; 🔴 correction `c`: what was delivered is wrong, broken or bothers. In doubt, a correction [P]. The kind
   shows in the table of `/test-notes`, for the author to change.
2. **The satisfaction** is `S = (a + x) / (a + x + c)`: only a correction lowers it. `S̄` still pools the last
   three tests. A second number, `X = x / (a + x + c)`, says how far the test moved the target; it is neither
   good nor bad.
3. **A release closes** with an approval and no correction. An expansion goes to the next plan (a small one, since 0033, with the corrections of the same notes). This changes F27,
   by which the automatic Flow built every demand before closing. [P] 2026-12-20, F61: the three modes follow what
   the test said, `manual` too, and the version tested is read as the author writes it: with a `v` or without, at
   the end of a sentence or not.
4. **The hostile review (0012).** A finding the author accepts is a correction, kept with its origin
   (`hostile`), so the corrections the author met alone can be counted apart: their fall is what the review is
   worth. One it fixed by itself, in `auto` and `semi`, is shown in the report and is no correction.
   [P] 2026-12-20, F75: the findings enter the plan with no yes, so there is nothing to accept. Alone they are no note
   and do not move the satisfaction; a note of the author on one of them does.
5. **The past.** The seven tests of Flow are read again and get their kinds. In other projects, a line with no
   kind counts as it did until it leaves the window of three tests.

## In the theory

The correction is the error, which goes back to the next turn; the expansion is the reference moving, which goes
to the next plan; the approval is no error. The first loop converges when the corrections fall to zero, not when
the author stops asking. The quadrant and the closeness to the target keep their formulas, with the new `S̄`.
