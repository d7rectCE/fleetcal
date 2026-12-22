"""Post-decision likelihood decomposition. Only M is checked against an operational test."""

import math
from decimal import Decimal
from fractions import Fraction as F
from itertools import pairwise

import numpy as np
from field_monitor import H, check

OLD = (47, 3, 17, 33)
NEW = (41, 9, 11, 39)
LP = np.log(np.array(OLD) / 50)
LQ = np.log(np.array(NEW) / 50)
CUT = math.log(2000)
STEPS = ("G", "A", "F", "M")
XLOGX = np.array([i * math.log(i) if i else 0 for i in range(2 * H + 1)])


def counts(x):
    out = [0] * 4
    for i, j in pairwise(x):
        out[2 * int(i) + int(j)] += 1
    return out


def likelihood(n, row=None):
    if row:
        return F(math.prod(v**i for v, i in zip(row, n, strict=True)), 50 ** sum(n))
    a, b, c, d = n
    return F(a**a * b**b * c**c * d**d, (a + b) ** (a + b) * (c + d) ** (c + d))


def direct(ref, prefix, h):
    """Literal exact sum. Used in the small audit and at ambiguous thresholds."""
    x = tuple(map(int, ref)) + tuple(map(int, prefix))
    d = likelihood(counts(x))
    g = a = f = total = F(0)
    for s in range(1, h + 1):
        split = len(ref) + s - 1
        left = counts(x[:split])
        right = counts(x[split - 1 :])
        free = likelihood(left)
        alt = likelihood(right, NEW)
        both = likelihood(left, OLD) * alt
        g = max(g, free * likelihood(right))
        a = max(a, free * alt)
        f = max(f, both)
        total += both
    return (g / d, a / d, f / d, total / (h * d))


def table(x):
    edges = 2 * x[:-1] + x[1:]
    return np.vstack((np.zeros((1, 4), np.int64), np.cumsum(np.eye(4, dtype=np.int64)[edges], axis=0)))


def log_ml(n):
    return XLOGX[n].sum(axis=-1) - XLOGX[n[..., 0] + n[..., 1]] - XLOGX[n[..., 2] + n[..., 3]]


def decomposition(tab, m, h, t):
    """s=1..t use distinct prefixes, s>t share the null prefix with multiplicity h-t."""
    total = tab[m - 1 + t]
    d = log_ml(total)
    old = tab[m - 1 : m - 1 + t + int(t < h)]
    new = total - old
    before = log_ml(old)
    after = new @ LQ
    ll = [before + log_ml(new), before + after, old @ LP + after]
    arg = [int(v.argmax()) for v in ll]
    g, a, f = [float(v[k] - d) for v, k in zip(ll, arg, strict=True)]
    peak = ll[2][arg[2]]
    weights = np.exp(ll[2] - peak)
    if t < h:
        weights[-1] *= h - t
    mix = f + math.log(float(weights.sum()) / h)
    check(g + 1e-8 >= a and a + 1e-8 >= f and f + 1e-8 >= mix, "likelihood nesting")
    return [g, a, f, mix], [i + 1 for i in arg]


def log_compact(text):
    p = Decimal(text)
    e = p.adjusted()
    return math.log(float(p.scaleb(-e))) + e * math.log(10)


def diagnostics(bits, blocks, indices):
    """Take each maximum over every observable tick, including after an issue."""
    cache = {}
    rows = []
    close = 0
    worst = 0.0
    passed = [False] * 4
    for i in indices:
        b = i // H * H
        t = i - b + 1
        block = blocks[b // H - 1]
        check(block["start"] == b, "misaligned diagnostic")
        if b not in cache:
            cache[b] = (table(bits[b - H : b + H]), set(block["crossings"]))
        tab, cross = cache[b]
        logs, splits = decomposition(tab, H, H, t)
        predicted = [x >= CUT for x in logs[:3]]
        if any(abs(x - CUT) <= 1e-7 for x in logs[:3]):
            exact = direct(bits[b - H : b], bits[b : i + 1], H)
            predicted = [v >= 2000 for v in exact[:3]]
            check((exact[3] >= 2000) == (t in cross), "exact M mismatch")
            close += 1
        predicted.append(t in cross)
        check(predicted == sorted(predicted, reverse=True), "non-nested crossings")
        err = abs(max(0.0, logs[3]) + log_compact(block["p_now"][t - 1]))
        worst = max(worst, err)
        check(err <= 1e-8 and (abs(logs[3] - CUT) <= 1e-7 or (logs[3] >= CUT) == (t in cross)), "M versus API")
        passed = [a or b for a, b in zip(passed, predicted, strict=True)]
        rows.append([i, *logs, *splits, *map(int, predicted)])
    best = {}
    for k, n in enumerate(STEPS):
        if rows:
            top = max(rows, key=lambda v: v[k + 1])
            best[n] = {"log": top[k + 1], "index": top[0], "crossed": passed[k]}
        else:
            best[n] = None
    return {"ticks": rows, "max": best, "threshold_fallbacks": close, "max_log_p_error": worst}


def profile(x, edge=None):
    n = counts(x if edge is None else (edge, *x))
    return {
        "n": len(x),
        "errors": int(sum(map(int, x))),
        "error_rate": float(np.mean(x)),
        "transitions": n,
        "01": n[1] / sum(n[:2]) if sum(n[:2]) else None,
        "11": n[3] / sum(n[2:]) if sum(n[2:]) else None,
    }


def before_after(bits, a):
    pre = profile(bits[a - 864 : a])
    post = profile(bits[a : a + 192], bits[a - 1])
    return {
        "before": pre,
        "after": post,
        "plus_030": 10 * (864 * post["errors"] - 192 * pre["errors"]) >= 3 * 864 * 192,
    }
