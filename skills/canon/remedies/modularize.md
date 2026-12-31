# Remedy: modularize

**Called by:** cycles, modules in cycles, propagation, cross commits, large files, mass (C1, C5).
**What it cures:** parts that do not know which comes first, changes that leak through the repo, things that
change together living apart. **Solidity of the remedy:** ●●●○○. Parnas's criterion (1972) and domain-driven
design (Evans) are the source. The 2023 review of domain-driven design found 36 studies with reported
benefits, and asks for more empirical evaluation.

The order is: the recipe of this kind of project, when there is one (F238); the domain; the seams after; and the patterns only
where the seam asks for one.

## 1. Confirm the diagnosis

Read `canon_stats` (`graph`, `history.cochange_code`, `functions`) and open the files it points to. The
measure is a sign, not a verdict. An architecture detector got 63.1% of the cases wrong in a 2026 study,
and Flow has already got two of its three reds wrong. Say in one line what the measure shows in the code:

- a **cycle**: which modules, and which import closes the circle;
- high **propagation** or **mass**: the module everyone imports, or that imports everyone;
- **cross commits**: the pairs of `cochange_code` with `same_package: false`;
- a **large file**: the different reasons to change that it joins;
- **everything in few files**: here the graph is quiet (one file closes no cycle and leaks nothing), and that proves nothing. What
  confirms it is `objects.files`, or a file that does the work of two layers of the recipe of section 3 (a route, a rule and the
  database side by side).

When the reading does not confirm the problem (a cycle of types only, a "large file" that is a data
table), stop. Report that the diagnosis was not confirmed and why: that is a finding too, about the
ruler.

## 2. The net

Read `reached_by_tests_ratio` and the tests of the modules that will change. If any of them is not reached
by a test, the first item is the one of `test.md` for those modules.

## 3. The shape: the recipe of its kind

A recipe (`../recipes/`) says how one kind of application is arranged: its folders, who may import whom, and when each
layer is worth it. The one `.claude/flow.md` names (`recipe: web`) is it. None named → read **It fits** in each and take the one
that holds for what this repo is; say which, and why, in one line. `recipe: none`, one Flow does not have, or none fits → say it
in one line and go on with section 4: the parts are found by reading. None is bent to fit.

With a recipe:

- **The target** is its folders at the size the project has **today**, by the second table of its first section (what is already built
  says when a layer enters), and not the size it may have one day.
- **The names are the project's.** A folder that already plays the role of a layer keeps its name and place. The parts of section 4
  name the folder of the work.
- **The map:** a table `| What it is today | Where it goes |`, one line for each class or group of functions, with its `file:line`.
  What has no place in the recipe is said, never forced into one.
- **The order of the items is `order` of the recipe, from the bottom up:** first the net of section 2, then `domain`, the doors, the work,
  the routes. What was not moved yet stays where it is, as the top layer, so nothing below ever imports it.
  From the top down, each folder would import the file it came from, and close a cycle.
- **Each item takes out one folder,** with its tests and its line in `.flow/layers.toml`, and ends with `layer_violations` at 0
  beside its own measure. The first one also writes the recipe and the size in `flow.md`, in a line of its own (`recipe: web, size app`; `recipe: none` when none fits), so that `/feature`
  builds what is new in it.

## 4. The domain

Name the **parts of the domain** the code mixes, in the words the README and `CLAUDE.md` use: what the
system does, for whom, and with what data. Two to five parts, each in one sentence. Parnas's test is the
question: which decision does this part hide from the others? A part that hides nothing is not a part.

## 5. The seams

For each problem confirmed in step 1, draw the seam: what stays on each side, and the only direction in
which one side may import the other.

- **Break a cycle:** move what the two use to a third part, below both. Or invert one of the arrows: the
  one below receives a function, or declares the interface the one above implements.
- **Lower the propagation:** the module everyone imports becomes a small facade, and the rest of it goes
  inside its part.
- **Join what changes together:** the pairs the history shows changing together go to the same part.
- **Split a large file:** one reason to change per file, following the parts of section 4.

A design pattern (facade, dependency inversion, adapter) enters only when the seam asks for one.
It is never the starting point.

When the project has no `.flow/layers.toml` and no recipe, propose one with the parts and the order between them.

## 6. The items

Return the steps as small items for `/roadmap`, never as code. Each item:

- moves one thing only, and leaves the tests green when it ends;
- says the measure, the number of now and what must change ("cycles 1 → 0", "propagation 31% → under 30%", "files with two subjects 1 → 0");
- comes in the order in which the steps depend on each other: the net first, the part below before the one above (with a
  recipe, its `order`).

Three to six items. If there are more, propose only the first ones, those that make the measure move, and say
the rest in one line. It is the strangler fig (Fowler): the new grows around the old, little by little.
