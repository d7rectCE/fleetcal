"""Panel-level outcomes. One independent unit is a history of 24 panels."""

import itertools
from pathlib import Path

import blocks
import numpy as np
from numba import njit

T = 24
ENDS = (1, 3, 6, 12, 24)
SIZES = {10: 3999, 100: 43999}
DEPS = ((0.0, 0.0), (0.0, 0.3), (0.7, 0.0), (0.7, 0.3))
BATCH = 500
RUNS = 80
COHORT = RUNS * BATCH
BANKS = ("reuse", "new")
CASES = list(itertools.product(SIZES, range(4), range(2)))
TOOL = Path(__file__).resolve()


def name(k, d, mix, c, i):
    return f"k{k}-d{d}-a{mix}-c{c}-{i:03d}.npz"


def tasks():
    return [(name(*args), args) for args in itertools.product(SIZES, range(4), range(2), range(2), range(RUNS))]


@njit(nogil=True)
def observed(decisions, origin, mix, k):
    # Rows: cumulative false, true, distinct falsely signalled addresses, first false or T+1.
    n, r, _ = decisions.shape
    out = np.zeros((n, r, T, 4), dtype=np.int16)
    changed = k // 10 if mix else 0
    for i in range(n):
        for a in range(r):
            seen = np.zeros(k, np.bool_)
            v = 0
            good = 0
            unique = 0
            first = T + 1
            for j in range(T):
                start = (origin[i] + (j // 12) * changed) % k
                for b in range(k):
                    if decisions[i, a, j * k + b]:
                        if (b - start) % k < changed:
                            good += 1
                        else:
                            v += 1
                            if not seen[b]:
                                seen[b] = True
                                unique += 1
                            first = min(first, j + 1)
                out[i, a, j, 0] = v
                out[i, a, j, 1] = good
                out[i, a, j, 2] = unique
                out[i, a, j, 3] = first
    return out


@njit(nogil=True)
def sums(out):
    n, r, t, _ = out.shape
    result = np.zeros((r, t, 10), dtype=np.float64)
    for i in range(n):
        for a in range(r):
            for j in range(t):
                v = int(out[i, a, j, 0])
                d = int(out[i, a, j, 1])
                h = int(out[i, a, j, 3])
                fdp = v / max(1, v + d)
                row = result[a, j]
                row[0] += v
                row[1] += v * v
                row[2] += d
                row[3] += fdp
                row[4] += fdp * fdp
                row[5] += int(v > 0)
                row[6] += out[i, a, j, 2]
                row[7] += min(j + 2, h)
                row[8] += h * int(v > 0)
                row[9] += int(v + d > 0)
    return result


def summarize_cell(k, mix, stats, n, tail, alltail, zero=False):
    data = {}
    for j in ENDS:
        v, v2, d, f, f2, x, u, h, hh, activity = stats[j - 1]
        assert 0 <= u <= v <= n * j * k and 0 <= x <= n and 0 <= f <= x + 1e-8
        mu = f / n
        var = max(0.0, (f2 - f * f / n) / (n - 1))

        def f_ci(err, mu=mu, var=var, x=x, activity=activity, f=f, f2=f2, d=d):
            if zero:
                assert not activity
                return [0.0, 0.0]
            if not mix:
                assert f == x and f2 == x and not d
                return blocks.cp(int(x), n, err)
            return blocks.emp(mu, var, n, 1, err)

        vmean = v / n / j
        ci = [0.0, 0.0] if zero else blocks.emp(vmean, (v2 - v * v / n) / (n - 1) / (j * j), n, k, alltail)
        data[str(j)] = {
            "V": float(v / n),
            "per_period": float(vmean),
            "period_ci": ci,
            "D": float(d / n),
            "distinct": float(u / n),
            "hit": float(d / (n * j * (k // 10))) if mix else None,
            "fwer": float(x / n),
            "fdr": float(mu),
            "fdr_ci": f_ci(alltail),
            "active": float(activity / n),
            "first_cond": float(hh / x) if x else None,
            "first_capped": float(h / n),
        }
        if j == T:
            final = f_ci(tail)
            data[str(j)]["primary"] = final
            data[str(j)]["result"] = (
                "above" if final[0] > 0.05 else "silent" if not activity else "within" if final[1] <= 0.05 else "open"
            )
    return data


def aggregate(fetch, rules, structural_zero):
    cells = {}
    total = 2 * len(CASES) * len(rules)
    tail = 0.05 / (2 * total)
    for k, d, mix in CASES:
        byseed = []
        for c in range(2):
            acc = np.zeros((2, len(rules), T, 10))
            for i in range(RUNS):
                z = fetch(name(k, d, mix, c, i))
                assert z["stats"].shape == acc.shape
                acc += z["stats"]
            byseed.append(acc)
        combined = byseed[0] + byseed[1]
        for b, bank in enumerate(BANKS):
            key = f"{k}-{d}-{mix}-{bank}"
            cells[key] = {}
            for r, rule in enumerate(rules):
                y = summarize_cell(
                    k, mix, combined[b, r], 2 * COHORT, tail, tail / len(ENDS), structural_zero(k, b, rule)
                )
                y["replications"] = [float(a[b, r, -1, 3] / COHORT) for a in byseed]
                cells[key][rule] = y
    verdict = {}
    for rule in rules:
        tags = [x[rule][str(T)]["result"] for x in cells.values()]
        verdict[rule] = {tag: tags.count(tag) for tag in ("above", "silent", "within", "open")}
    return {"n": 2 * COHORT, "tail": tail, "cells": cells, "verdict": verdict}
