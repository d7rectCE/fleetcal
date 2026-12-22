"""Retrospective frontier of every fixed monotone cutoff, without exporting a fitted policy."""

import argparse
import hashlib
import json
from bisect import bisect_left
from collections import Counter
from fractions import Fraction
from itertools import pairwise
from math import ceil, isfinite
from pathlib import Path

from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
H = 720
WIDTH = 192


def check(ok, why):
    if not ok:
        raise ValueError(why)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encode(obj):
    return (json.dumps(obj, indent=2, allow_nan=False) + "\n").encode()


def read_parent(folder, inputs):
    base = HERE.parent / folder / "results"
    status = json.loads((base / "status.json").read_bytes())
    check(status["state"] == "complete" and not status["pilot"], "incomplete parent")
    inputs[folder] = {"status.json": sha(base / "status.json")}
    for file, digest in status["outputs"].items():
        check(sha(base / file) == digest, "changed input " + file)
        inputs[folder][file] = digest
    return {f: json.loads((base / f).read_bytes()) for f in status["outputs"]}


def masks(pairs):
    """Sweep from none to all. Insert every tie together, keeping each period's first crossing."""
    by_score = {}
    for tick, score in pairs:
        check(isfinite(score), "finite flag scores required")
        by_score.setdefault(score, []).append(tick)
    first = {}
    result = {()}
    for score in sorted(by_score, reverse=True):
        for t in by_score[score]:
            k = t // H
            first[k] = min(first.get(k, t), t)
        result.add(tuple(sorted(first.values())))
    return sorted(result), len(by_score) + 1


def cell(issued, n, windows, stable):
    hits = sum(bisect_left(issued, lo) < bisect_left(issued, hi) for lo, hi in windows)
    widths = Counter(hi - lo for lo, hi in windows)
    gaps = [b - a for a, b in pairwise(issued)]
    if issued:
        gaps.append(issued[0] + n - issued[-1])
    circle = sum(count * sum(min(width, gap) for gap in gaps) for width, count in widths.items())
    return hits, len(issued), sum(t // H in stable for t in issued), circle


def dual(rows, stable_n, anchors, burden):
    """Upper bound for a random draw of ONE cutoff for the entire replay.

    For any nonnegative y, E[h] <= max_i(h_i - y A_i) + y b for feasible mixtures.
    Recompute this certificate as a rational number even if the optimizer rounds.
    """
    hits = [h for h, _, _, _ in rows]
    a = [[r - 2 * h for h, r, _, _ in rows]]
    b = [0]
    if burden:
        a.append([20 * s for _, _, s, _ in rows])
        b.append(stable_n)
    res = linprog([-v for v in hits], A_ub=a, b_ub=b, A_eq=[[1] * len(rows)], b_eq=[1], method="highs")
    check(res.success, res.message)
    y = [max(Fraction(), -Fraction(float(m)).limit_denominator(10**7)) for m in res.ineqlin.marginals]

    def product(col):
        return sum(k * v for k, v in zip(y, col, strict=True))

    z = max(h - product(col) for h, col in zip(hits, zip(*a, strict=True), strict=True))
    bound = z + product(b)
    check(abs(float(bound) + res.fun) < 1e-6, "optimizer gap")
    return {
        "upper_hits_rounded_up": ceil(bound * 1_000_000) / 1_000_000,
        "excludes_half": 2 * bound < anchors,
        "certificate": {"y": list(map(str, y)), "z": str(z), "bound": str(bound)},
    }


def frontier(rows, n, count, stable_n):
    share = [r for r in rows if 2 * r[0] >= r[1]]
    both = [r for r in share if 20 * r[2] <= stable_n]
    check(stable_n >= 20 and bool(rows), "insufficient history")

    def results(cells, burden):
        return {
            "max_fixed_hits": max(row[0] for row in cells),
            "passing_masks": sum(2 * h >= count and h * n > circ for h, _, _, circ in cells),
            "mixture": dual(rows, stable_n, count, burden),
        }

    return {"share": results(share, False), "share_and_workload": results(both, True)}


def pilot():
    empty, _ = masks([])
    check(empty == [()] and cell((), 9, [(3, 5)], set()) == (0, 0, 0, 0), "empty")
    tied, cuts = masks([(2, 1), (3, 2), (4, 2), (725, 2), (733, 1)])
    check(cuts == 3 and tied == [(), (2, 725), (3, 725)], "ties")
    windows = [(3, 6), (724, 726)]
    for issues in tied:
        brute = sum(any(lo <= (t + shift) % 740 < hi for t in issues) for shift in range(740) for lo, hi in windows)
        expected = 0 if not issues else 1 + (issues[0] == 3)
        check(cell(issues, 740, windows, {1}) == (expected, len(issues), int(bool(issues)), brute), "rotation")
    rows = [(0, 0, 0, 0), (1, 1, 0, 1), (4, 10, 4, 1)]
    a, b = [dual(rows, 20, 6, burden) for burden in (False, True)]
    check(a["upper_hits_rounded_up"] == 2 and b["upper_hits_rounded_up"] == 1.75, "mixture")
    return {"empty": empty, "ties_and_first": tied, "mixtures": [a, b]}


def series(source, marks, stats, traces):
    n = source["n"]
    events = source["events"]
    ticks = [e["selected_index"] for e in events]
    check(ticks == sorted(set(ticks)) and ticks[0] >= 0 and ticks[-1] < n, "event order")
    windows = [(r["index"], r["end_exclusive"]) for r in marks["primary"]]
    for i, (start, end) in enumerate(windows):
        nxt = windows[i + 1][0] if i + 1 < len(windows) else n
        check(0 <= start < end == min(start + WIDTH, nxt) <= n, "window")
    common = stats["stable192"]["common_start"]
    commands = [r["index"] for r in marks["any_setpoint"]]
    stable = {t // H for t in range(common, n - H + 1, H) if not any(t - WIDTH <= c < t + H for c in commands)}
    starts = {"immediate": 0, **{k: stats[k]["first_eligible_index"] for k in ("first19", "stable192")}}
    fun = {
        "change": lambda e: max(e["up"], e["down"]),
        "up": lambda e: e["up"],
        "down": lambda e: e["down"],
        "binary": lambda e: 1,
    }
    out = {
        "anchors": len(windows),
        "n": n,
        "flags": len(ticks),
        "stable_periods": len(stable),
        "starts": starts,
        "frontiers": {},
    }
    logs = {}
    for key, start in starts.items():
        out["frontiers"][key] = {}
        logs[key] = {}
        for score, value in fun.items():
            pairs = [(e["selected_index"], value(e)) for e in events if e["selected_index"] >= start]
            family, cut_count = masks(pairs)
            rows = [cell(issued, n, windows, stable) for issued in family]
            if score == "change" and key != "immediate":
                trace = traces[key]
                check(stats[key]["held_stable_complete"] == len(stable), "stable panels")
                check(len(trace["maxima"]) == 19 and trace["ready_from"] == start, "bank")
                peak = max((x for x in trace["maxima"] if x is not None), default=float("-inf"))
                first = {}
                for t, s in pairs:
                    if s > peak:
                        first.setdefault(t // H, t)
                actual = tuple(first.values())
                check(actual in family, "historical policy outside family")
                check(actual == tuple(e["selected_index"] for e in trace["events"] if e["would_issue"]), "I issues")
                if key == "first19":
                    check(
                        actual == tuple(e["selected_index"] for e in events if e["evidence"]["change"]["would_issue"]),
                        "H issues",
                    )
                h, r, w, c = cell(actual, n, windows, stable)
                old = stats[key]["full"]
                check(
                    (h, r, w, c / n)
                    == (old["outcomes"]["matched"], old["issues"], stats[key]["held_stable_issues"], old["circular"]),
                    "I summary",
                )
            out["frontiers"][key][score] = {
                "cut_intervals": cut_count,
                "distinct_masks": len(family),
                **frontier(rows, n, len(windows), len(stable)),
            }
            logs[key][score] = sorted(rows)
    return out, logs


def compute(inputs):
    h = read_parent("E229H-uci-transfer", inputs)
    i = read_parent("E229I-stable-history", inputs)
    stats, logs = {}, {}
    for name, stream in h["events.json"].items():
        stats[name], logs[name] = series(
            stream, h["markers.json"][name], i["summary.json"][name], i["trace.json"][name]
        )
    return {
        "summary.json": encode(stats),
        "cells.json": encode({"columns": ["matched", "issues", "held_issues", "rotation_sum"], "streams": logs}),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    out = HERE / "results"
    src = {f: sha(HERE / f) for f in ("run.py", "protocol.json")}
    inputs = {}
    if args.pilot:
        files = {"pilot.json": encode(pilot())}
    else:
        prev = json.loads((out / "pilot-status.json").read_bytes())
        check(prev["source"] == src and prev["outputs"]["pilot.json"] == sha(out / "pilot.json"), "pilot provenance")
        inputs["pilot-status.json"] = sha(out / "pilot-status.json")
        files = compute(inputs)
    files["pilot-status.json" if args.pilot else "status.json"] = encode(
        {
            "state": "complete",
            "pilot": args.pilot,
            "source": src,
            "input": inputs,
            "outputs": {f: hashlib.sha256(raw).hexdigest() for f, raw in files.items()},
        }
    )
    if not args.verify:
        out.mkdir(exist_ok=True)
        check(not any((out / f).exists() for f in files), "already recorded, use --verify")
    for f, raw in files.items():
        if args.verify:
            check((out / f).read_bytes() == raw, "changed " + f)
        else:
            with (out / f).open("xb") as file:
                file.write(raw)
    print(json.dumps({"pilot": args.pilot, "verified": args.verify, "files": list(files)}))


if __name__ == "__main__":
    main()
