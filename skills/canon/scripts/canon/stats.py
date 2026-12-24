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
