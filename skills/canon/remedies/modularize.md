# Remedy: modularize

**Called by:** cycles, modules in cycles, propagation, cross commits, large files, mass (C1, C5).
**What it cures:** parts that do not know which comes first, changes that leak through the repo, things that
change together living apart. **Solidity of the remedy:** ●●●○○. Parnas's criterion (1972) and domain-driven
design (Evans) are the source. The 2023 review of domain-driven design found 36 studies with reported
benefits, and asks for more empirical evaluation.

The order is: the domain first, the seams after, and the patterns only where the seam asks for one.

## 1. Confirm the diagnosis

Read `canon_stats` (`graph`, `history.cochange_code`, `functions`) and open the files it points to. The
measure is a sign, not a verdict. An architecture detector got 63.1% of the cases wrong in a 2026 study,
and Flow has already got two of its three reds wrong. Say in one line what the measure shows in the code:

- a **cycle**: which modules, and which import closes the circle;
- high **propagation** or **mass**: the module everyone imports, or that imports everyone;
- **cross commits**: the pairs of `cochange_code` with `same_package: false`;
- a **large file**: the different reasons to change that it joins.

When the reading does not confirm the problem (a cycle of types only, a "large file" that is a data
table), stop. Report that the diagnosis was not confirmed and why: that is a finding too, about the
ruler.

## 2. The net

Read `reached_by_tests_ratio` and the tests of the modules that will change. If any of them is not reached
by a test, the first item is the one of `test.md` for those modules.

## 3. The domain

Name the **parts of the domain** the code mixes, in the words the README and `CLAUDE.md` use: what the
system does, for whom, and with what data. Two to five parts, each in one sentence. Parnas's test is the
question: which decision does this part hide from the others? A part that hides nothing is not a part.

## 4. The seams

For each problem confirmed in step 1, draw the seam: what stays on each side, and the only direction in
which one side may import the other.

- **Break a cycle:** move what the two use to a third part, below both. Or invert one of the arrows: the
  one below receives a function, or declares the interface the one above implements.
- **Lower the propagation:** the module everyone imports becomes a small facade, and the rest of it goes
  inside its part.
- **Join what changes together:** the pairs the history shows changing together go to the same part.
- **Split a large file:** one reason to change per file, following the parts of step 3.

A design pattern (facade, dependency inversion, adapter) enters only when the seam asks for one.
It is never the starting point.

When the project has no `.flow/layers.toml`, propose one with the parts and the order between them.

## 5. The items

Return the steps as small items for `/roadmap`, never as code. Each item:

- moves one thing only, and leaves the tests green when it ends;
- says the measure, the number of now and what must change ("cycles 1 → 0", "propagation 31% → under 30%");
- comes in the order in which the steps depend on each other: the net first, the part below before the one above.

Three to six items. If there are more, propose only the first ones, those that make the measure move, and say
the rest in one line. It is the strangler fig (Fowler): the new grows around the old, little by little.
