"""E237 I. Directed counts of accepted paths, reweighted under two exact nulls."""

import json
import sys
from fractions import Fraction as F
from pathlib import Path

import numpy as np
from scipy.stats import binom

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))

from tools.markov_terminal import _difference, _product, _size, _table
from tools.markov_terminal_bounds import _ordered, _prefix, _products, _scan, _states, _upper

NIGHT = CODE / "docs/research/markov-selective/night"
E236 = HERE.parent / "E236-markov-stream"
NULLS = {"A": (50, (47, 3, 17, 33)), "B": (40, (37, 3, 12, 28))}


def check(ok, reason):
    if not ok:
        raise ArithmeticError(reason)


def stop():
    if (NIGHT / "STOP").exists() or (HERE / "STOP").exists():
        raise InterruptedError("STOP requested")


def exact_count(i, j, total, ordered, inverse):
    """Integer cumulative rank over full tied blocks. Never split the last block."""
    size = _size(i, j, total)
    used = accepted = 0
    for _, b, counts, w, _ in ordered:
        weight = w * _size(i, b, _difference(total, counts))
        used += weight
        if used * inverse <= size:
            accepted = used
    check(used == size, "class decomposition")
    return accepted


def whole_paths(lower, terms, shift, size, k):
    """Recover an integer enclosure for B from the first excluded block."""
    upper = int(_upper(lower, terms))
    if shift >= 0:
        lo, hi = lower << shift, upper << shift
    else:
        step = 1 << (-shift)
        lo, hi = (lower + step - 1) // step, upper // step
    return lo, min(hi, size // k)


def enumerate_levels(m, d, k, max_up, max_ones, *, audit=(), full_check=False):
    """Unconditional exact rational endpoints, including omitted classes above."""
    n = m + d
    suffixes = [_ordered(j, d) for j in (0, 1)]
    weights = {name: _products(row, n) for name, (_, row) in NULLS.items()}
    totals = {name: [0, 0, 0] for name in NULLS}
    count = exact = ties = 0
    traces = []
    for i in (0, 1):
        stop()
        prefix = _prefix(i, m, max_up, max_ones)
        for j, (suffix, ordered, _) in enumerate(suffixes):
            states = np.array(list(_states(n, i, j, max_up, max_ones)), dtype=np.int64)
            for start in range(0, len(states), 4096):
                stop()
                batch = states[start : start + 4096]
                out, _, near = _scan(prefix, suffix, batch, np.array([k], np.int64))
                for pos, row in enumerate(batch):
                    u, v, _, shift = map(int, row)
                    total = _table(n, i, j, u, v)
                    size = _size(i, j, total)
                    uncertain = bool(near[pos])
                    if not uncertain:
                        # Field 2 is the lower cumulative count BEFORE the
                        # boundary, not the step-07 alternative probability.
                        lo, hi = whole_paths(int(out[pos, 0, 2]), len(suffix), shift, size, k)
                    if full_check or uncertain or (u, v) in audit:
                        actual = exact_count(i, j, total, ordered, k)
                        ties += int(k * actual == size)
                        exact += 1
                        if uncertain:
                            lo = hi = actual
                        check(lo <= actual <= hi, "integer audit")
                        if not full_check:
                            traces.append(
                                {
                                    "state": [i, j, u, v],
                                    "M": str(size),
                                    "B": str(actual),
                                    "bounds": [str(lo), str(hi)],
                                    "fallback": uncertain,
                                }
                            )
                    check(0 <= lo <= hi <= size // k, "class quota")
                    for name, table in weights.items():
                        w = (3 if i else 17) * _product(table, total)
                        t = totals[name]
                        t[0] += w * size
                        t[1] += w * lo
                        t[2] += w * hi
                    count += 1
    answer = {}
    for name, (den, _) in NULLS.items():
        total = 20 * den**n
        cover, lower, upper = totals[name]
        missing = total - cover
        check(0 <= missing <= total, "missing mass")
        answer[name] = (F(lower, total), F(upper * k + missing, k * total), F(missing, total))
    return answer, {"classes": count, "audited": exact, "quota_equalities_in_audit": ties, "checks": traces}


def outward(lo, hi, places=14):
    base = 10**places
    out = []
    for j, value in enumerate((lo, hi)):
        num, den = value.numerator * base, value.denominator
        units = (num + j * (den - 1)) // den
        out.append(f"{units // base}.{units % base:0{places}d}")
    return out


def solve_level():
    results, checks = enumerate_levels(863, 192, 2000, 128, 432, audit=((1, 0), (50, 104), (63, 146), (80, 200)))
    source = json.loads((E236 / "report/summary.json").read_text(encoding="utf-8"))
    rows = {}
    for name, (lo, hi, missing) in results.items():
        check(100 * (hi - lo) <= F(1, 100000), "deterministic interval too wide")
        check(lo <= F(1, 2000), "contradiction with conditional validity")
        comparisons = []
        for c in source["cells"]:
            if c["law"] != name:
                continue
            e = c["modes"]["planned"]["standalone"]
            x = e["alerts"]
            check(c["n"] == 40000, "E236 sample size")
            tails = [float(binom.sf(x - 1, 40000, float(r))) for r in (lo, hi)]
            comparisons.append(
                {
                    "seed": c["seed"],
                    "observed": x,
                    "n": 40000,
                    "observed_fleet": e["fleet"],
                    "observed_fleet_cp": e["fleet_cp"],
                    "prob_at_least_descriptive": tails,
                }
            )
        check([c["seed"] for c in comparisons] == [23611, 23612], "E236 seeds")
        fleet = outward(100 * lo, 100 * hi)
        rows[name] = {
            "rate": outward(lo, hi, 16),
            "fleet": fleet,
            "midpoint": float(50 * (lo + hi)),
            "fraction_rate": [str(lo), str(hi)],
            "missing_upper": outward(0 * lo, missing, 18)[1],
            "filtered_fleet_upper": fleet[1],
            "budget_certified": hi <= F(1, 2000),
            "E236": comparisons,
        }
    return {
        "m": 863,
        "d": 192,
        "quota": "1/2000",
        "rectangle": {"N01": [0, 128], "N11": [0, 432]},
        "audit": checks,
        "rows": rows,
    }
