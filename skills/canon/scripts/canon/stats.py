"""The arithmetic of the measures: tokens, percentiles, and the two excesses of the score."""
import math
import statistics

CHARS_PER_TOKEN = 4


def tokens(text):
    return math.ceil(len(text) / CHARS_PER_TOKEN)


def pct(values, q):
    if not values:
        return 0
    s = sorted(values)
    k = min(len(s) - 1, max(0, round(q * (len(s) - 1))))
    return s[k]


def dist(values):
    if not values:
        return {"n": 0}
    return {"n": len(values), "median": statistics.median(values), "p90": pct(values, 0.9), "max": max(values),
            "total": sum(values)}


def complexity_excess(funcs):
    """C4 (T36): how far the functions go past McCabe's 10, summed. Splitting a function of 30 into three of
    9 takes 20 off it, where a count of the functions over 10 moves by one."""
    return sum(max(0, f["complexity"] - 10) for f in funcs)


def file_excess(tokens):
    """C5 (F54): how far the source files go past 4k tokens, summed. Splitting a file of 19k into 14k and 5k
    takes 4k off it, where the count of the files over 4k went up by one."""
    return sum(max(0, t - 4000) for t in tokens)


# The zones of the measures a link not read could change, as the table "Solidez e zonas" of references/principles.md: up to
# the first bound is green, past the second is red. The scoreboard of Flow has the same table, and a test holds them equal.
ZONES = {"module_cycles": (0, 0), "modules_in_cycles": (0, 0), "propagation_cost": (0.10, 0.30), "reached_by_tests_ratio": (0.80, 0.60),
         "dead_candidates": (0, 5), "closure_tokens_median": (10000, 25000), "closure_tokens_p90": (25000, 50000)}


def zone(field, x):
    """Which of the three a value is in: 0 green, 1 between, 2 red; a count with no band is red past its bound."""
    green, red = ZONES[field]
    down = 1 if green <= red else -1  # the test coverage gets better going up
    return None if x is None else 0 if x * down <= green * down else 2 if x * down > red * down else 1
