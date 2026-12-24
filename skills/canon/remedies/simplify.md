# Remedy: simplify

**Called by:** complexity excess (C4), the sum of how far each function goes past 10. **What it cures:** functions that decide too much. **Solidity of the
remedy:** ●●●○○, by Fowler's catalog of refactorings and by Flow's rule "data, not branches".

## 1. Confirm the diagnosis

Read `functions.worst` and open the functions with the most paths, those that change most first (`history.hotspots`).
Say, of each one, which decisions it joins. Sometimes the complexity is a table written in `if`s, and sometimes
it is the problem itself. A parser of command-line arguments, for example, has one path per
option. When that is the case, say so and do not treat it.

## 2. The net

If the function is not reached by a test, the first item is the one of `test.md` for it.

## 3. The items

One item per function, with one of these moves, in this order of preference:

- **replace a chain of `if`s with a data table** (a dictionary, a data file), when the
  branches differ only in values;
- **extract one function per decision**, with a name that says the decision;
- **return early** in the guard cases, instead of nesting.

Each item says the function, the number of paths of now and the target (10 at most), and leaves the tests green.
