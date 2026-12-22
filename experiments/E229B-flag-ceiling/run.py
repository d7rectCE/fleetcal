"""E229B. Upper and lower power bounds for all fixed monotone flag severity thresholds."""

import argparse
import hashlib
import json
from itertools import pairwise, product
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.stats import beta, binom

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "E212-native-rate" / "results"
PLAN = json.loads((HERE / "protocol.json").read_text(encoding="utf-8"))
Q = PLAN["q"]
GRID = PLAN["grid"]
ALTS = PLAN["alternatives"]
EPS = 0.05 / (len(PLAN["seeds"]) * len(PLAN["detectors"]) * (len(GRID) + 1) * (1 + len(ALTS)))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encode(obj):
    return (json.dumps(obj, allow_nan=False, indent=2) + "\n").encode()


def load(path, manifest, inputs, n):
    digest = sha(path)
    require(manifest["cells"][path.name]["sha256"] == digest, "E212 input hash")
    inputs[path.name] = digest
    with np.load(path, allow_pickle=False) as data:
        offsets = data["offsets"][: n + 1]
        scores = data["scores"][: offsets[-1]]
        ticks = data["ticks"][: offsets[-1]]
        maxima = data["maxima"][:n]
    require(len(maxima) == n and len(offsets) == n + 1 and len(ticks) == len(scores) == offsets[-1], "record count")
    ids = np.repeat(np.arange(n), np.diff(offsets))
    best = np.full(n, -np.inf)
    np.maximum.at(best, ids, scores)
    require(np.array_equal(best, maxima) and np.isfinite(scores).all(), "record maximum")
    inside = (ticks >= 241) & (ticks <= 432)
    timely = np.full(n, -np.inf)
    np.maximum.at(timely, ids[inside], scores[inside])
    return maxima, timely, (ids, ticks, scores)


def allowed(scores, ticks, ids, n, c):
    times = np.full(n, 721)
    mask = scores > c
    np.minimum.at(times, ids[mask], ticks[mask])
    return int(np.count_nonzero((times >= 241) & (times <= 432)))


def upper_rank(n, x):
    if x == 1:
        return n + 1
    m = int(binom.isf(EPS, n, x)) + 1
    require(binom.sf(m - 1, n, x) <= EPS < binom.sf(m - 2, n, x), "upper rank indexing")
    return m


def lower_rank(n):
    r = int(binom.ppf(EPS, n, Q))
    require(binom.cdf(r - 1, n, Q) <= EPS < binom.cdf(r, n, Q), "lower rank indexing")
    return r


def cp_upper(k, n):
    return float(beta.isf(EPS, k + 1, n - k)) if k < n else 1.0


def cp_lower(k, n):
    return float(beta.ppf(EPS, k, n - k + 1)) if k else 0.0


def mix(y):
    costs = [0.0, *GRID[:-1]]
    best = max(p for cost, p in zip(costs, y, strict=True) if cost <= Q)
    for i, x in enumerate(costs):
        for j, z in enumerate(costs):
            if x < Q < z:
                best = max(best, y[i] + (y[j] - y[i]) * (Q - x) / (z - x))
    lp = linprog(-np.asarray(y), A_ub=[costs], b_ub=[Q], A_eq=[np.ones(len(y))], b_eq=[1.0], method="highs")
    require(lp.success and abs(best + lp.fun) < 1e-8, "mixture LP")
    return best


def threshold(c):
    if c == -np.inf:
        return "any_flag"
    if c == np.inf:
        return "never"
    return float(c)


def cell(seed, detector, pilot, manifest, inputs):
    n, m = (200, 128) if pilot else (40000, 4000)

    def cohort(key, count):
        return load(SOURCE / f"{seed}-{key}-{detector}.npz", manifest, inputs, count)

    null = np.sort(cohort("null", n)[0])[::-1]
    r = lower_rank(n)
    strict = null[r - 1] if r else np.inf
    ms = [upper_rank(n, x) for x in GRID]
    cutoffs = [null[j - 1] if j <= n else -np.inf for j in ms]
    rows = {}
    for alt in ALTS:
        _, peak, (ids, ticks, scores) = cohort(alt, m)
        k = allowed(scores, ticks, ids, m, strict)
        counts = [int(np.count_nonzero(peak > c)) for c in cutoffs]
        require(all(a <= b for a, b in pairwise(counts)), "budgets out of order")
        upper = [cp_upper(j, m) for j in counts]
        upper = np.minimum.accumulate(upper[::-1])[::-1].tolist()
        marginal = mix(upper)
        fixed = upper[GRID.index(Q)]
        lower = cp_lower(k, m)
        require(fixed <= marginal + 1e-12 and lower <= fixed + 1e-12, "inconsistent bounds")
        if pilot:
            direct = np.zeros(m, dtype=bool)
            for i, t, s in zip(ids, ticks, scores, strict=True):
                if 241 <= t <= 432 and s > cutoffs[GRID.index(Q)]:
                    direct[i] = True
            require(int(direct.sum()) == counts[GRID.index(Q)], "pilot event mismatch")
        rows[alt] = {
            "first_timely_count": k,
            "feasible_lower": lower,
            "fixed_upper": fixed,
            "mixture_upper": marginal,
            "necessary_event_counts": counts,
            "simultaneous_uppers": upper,
        }
    return {
        "seed": seed,
        "detector": detector,
        "null_n": n,
        "alt_n": m,
        "n_null_with_flag": int(np.isfinite(null).sum()),
        "r": r,
        "strict_cutoff": threshold(strict),
        "m": ms,
        "upper_cutoffs": [threshold(c) for c in cutoffs],
        "alternatives": rows,
    }


def toy():
    ids = np.array([0, 0, 1, 1, 2])
    ticks = np.array([240, 241, 241, 432, 433])
    scores = np.array([3, 5, 3, 5, 5])
    require(allowed(scores, ticks, ids, 4, 2) == 1, "early or missing")
    require(allowed(scores, ticks, ids, 4, 3) == 2, "strict ties")
    require(allowed(scores, ticks, ids, 4, 5) == 0, "max tie")
    require(allowed(scores, ticks, ids, 4, -np.inf) == 1, "any flag")
    require(abs(mix([0.7] * len(GRID)) - 0.7) < 1e-12, "flat envelope")
    require(abs(mix([0.0] + GRID[:-1]) - Q) < 1e-12, "linear envelope")


def verdict(rows):
    results = {}
    for detector, alt in product(PLAN["detectors"], ALTS):
        v = [cell["alternatives"][alt] for cell in rows if cell["detector"] == detector]

        def decide(key, items=v):
            if all(x[key] < PLAN["goal"] for x in items):
                return "target_excluded"
            if all(x["feasible_lower"] >= PLAN["goal"] for x in items):
                return "feasible_with_large_bank"
            return "unresolved"

        results[f"{detector}_{alt}"] = {"fixed": decide("fixed_upper"), "mixture": decide("mixture_upper")}
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    out = HERE / "results"
    src = {name: sha(HERE / name) for name in ("run.py", "protocol.json")}
    if not args.pilot:
        prior = json.loads((out / "pilot-v2-status.json").read_text(encoding="utf-8"))
        require(prior["source"] == src and prior["sha256"] == sha(out / "pilot-v2.json"), "invalid pilot")
    toy()
    manifest = json.loads((SOURCE / "status.json").read_text(encoding="utf-8"))
    require(manifest["state"] == "complete" and not manifest["pilot"], "incomplete E212")
    inputs = {"E212-status.json": sha(SOURCE / "status.json")}
    seeds = PLAN["seeds"][:1] if args.pilot else PLAN["seeds"]
    rows = [cell(seed, d, args.pilot, manifest, inputs) for seed, d in product(seeds, PLAN["detectors"])]
    decisions = None if args.pilot else verdict(rows)
    summary = encode({"epsilon": EPS, "grid": GRID, "cells": rows, "verdict": decisions})
    status = encode(
        {
            "state": "complete",
            "pilot": args.pilot,
            "source": src,
            "input": inputs,
            "sha256": hashlib.sha256(summary).hexdigest(),
        }
    )
    files = {
        "pilot-v2.json" if args.pilot else "summary.json": summary,
        "pilot-v2-status.json" if args.pilot else "status.json": status,
    }
    if args.verify:
        for name, body in files.items():
            require((out / name).read_bytes() == body, f"replay mismatch: {name}")
    else:
        out.mkdir(exist_ok=True)
        require(not any((out / name).exists() for name in files), "outputs exist, use --verify")
        for name, body in files.items():
            with (out / name).open("xb") as file:
                file.write(body)
    print(json.dumps({"pilot": args.pilot, "verified": args.verify, "cells": len(rows), "verdict": decisions}))


if __name__ == "__main__":
    main()
