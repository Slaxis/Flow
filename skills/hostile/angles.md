# The angles of the hostile review

One per round: an agent that looks for everything finds the easy things. Each row says when the files call for
it, and what the agent is told. A project adds its own in `.claude/hostile-angles.md`, in the same table.

| Angle | When the files have | What to try |
|---|---|---|
| `stale` | a cache, a memo, a saved copy, a derived value kept beside its source | change the source by every path there is, and read the kept value after each one |
| `reentry` | callbacks, signals, events, a walk over a collection that calls other code | from inside the call, add, remove or clear what is being walked, or call the same function again |
| `lifetime` | handles, subscriptions, nodes, files, threads, anything opened or registered | end things in the wrong order, twice, or never; use one after it ended; leave by an error in the middle |
| `collision` | keys, names, ids, paths, a text format built by joining | two different things with the same key: accents, case, empty, the separator inside the value, a number and its text |
| `frozen` | threads, async, shared state, defaults, objects that are meant to be constant | change a thing somebody else holds; run two at once; alter what came back from a call and call it again |
| `promise` | comments, docstrings, a README, names that say what they do | take each sentence as a contract and find the input that makes it false |
