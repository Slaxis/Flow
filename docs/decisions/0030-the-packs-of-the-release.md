# 0030: the packs of the release, in the plan

Status: accepted, 2026-12-31 · the words are the author's; what is marked [P] is Claude's.

## The author's words

- [D] 2026-12-29 · on a table of a release drawn by hand: "'The Robust Flow' é um release, as linhas seriam os packs (grafos) e os
  nós do grafo seriam as features".
- [D] 2026-12-29 · "sim", to two things: the packs stay as they are until the release closes, and the pack of `/pack` and the pack of
  the roadmap are one thing.

## What was wrong

`/pack` cut the next 12 features again each time, with new numbers, whatever the release. Its `P1` was not the `P1` of the
roadmap. A row that changed refused its pack, and one feature that wrote what it found in three rows was enough for the pack
just suggested to be refused.

## What holds now

1. **An id is of one pack.** The id typed is the one of the roadmap [P]. A proposal shows the ids its packs will have: the next free
   ones, and the id a pack of the roadmap already has when the block is that pack.
2. **Nothing is in the plan before the yes.** The proposal waits on this machine; `/pack yes` writes it in the roadmap: a row for each
   pack, their stories, and the row of the release. `/pack P125` before the yes is refused, and says so [P].
3. **The cut of a release happens once.** A release with packs is not cut again, whoever wrote them, `/pack` or a hand: one cut before
   this works as it is, and no read writes in a plan. Features of no open release are what the next cut takes.
4. **A pack runs as its row is now.** A finding written in a feature goes with it. What is built is left out; what is underway or
   waits is refused.
5. **An old command never runs another pack in silence.** A proposal of before this version is still on the machine: a number of it that
   is another pack in the plan is refused with the two names [P].
6. **No word of the author is lost** [P]. A feature leaves the pack it was in. A pack left with none leaves the roadmap, and its name,
   where the author's words may be, stays in the name of the pack that took its features. The rows
   of a closed release stay, even with no feature left.
7. **Every mode shows the same table** (F232, F233). `auto` builds the line the table marks and goes on to the hand test; `semi` stops for the
   yes on the next line, not only on the release (it adjusts decision 0009). A line already started asks for no second yes [P].

The files each feature should touch, and the pipelines, are a forecast: they stay on the machine. Without them (another clone, a cut
by hand) a pack runs all the same, and two typed together run in series by one agent, since nobody knows whether they
touch the same files [P].
