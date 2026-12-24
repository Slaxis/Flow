# Remedy: prune

**Called by:** dead code (C8). **What it cures:** code that nobody calls and that is read all the same.
**Solidity of the remedy:** ●●●○○. Dead code gets in the way of reading (Romano et al.), but the detection is
heuristic.

## 1. Confirm the diagnosis

For each candidate of `dead_code_candidates`, search with Grep for the name in the whole repo: in the strings, in
the configuration, in the entry points, in the plugins and in the dynamic imports. None of that appears in the graph.
Only what no search finds stays. Say how many candidates fell and why: that is a finding about the
ruler.

## 2. The items

One item that deletes the confirmed ones, with the tests green before and after. What is deleted stays in the
git history, and nothing is commented out "just in case". The item says the measure and the number ("dead code 4 → 0").
