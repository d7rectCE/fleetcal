"""Separate operational recovery from evidence for a new forecast degradation."""

import argparse
import itertools
import json
import sys
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

import numpy as np
from fetch import COHORTS, load
from numba import njit

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
import functools
import operator

from fleetcal.guarded import GuardedMonitor
from fleetcal.recurrent import RecurrentMonitor

prev = load("receipt", "E218-small-receipt/run.py")
src = prev.src
src.HERE = prev.HERE = HERE
src.OUT = HERE / "results"
DEV = [*prev.DEV, *(HERE.parent / f"E218-small-receipt/results/facts{i}.jsonl" for i in range(2))]
CASES = {
    "natural": (0, 0),
    "sustain2": (2, 0),
    "sustain_neg2": (-2, 0),
    "sustain4": (4, 0),
    "sustain8": (8, 0),
    "two2": (2, 60),
    "negative2": (-2, 60),
    "two4": (4, 60),
    "two8": (8, 60),
    "gap12": (8, 12),
    "gap36": (8, 36),
}
PREVIOUS = (18, "none", 1.0)
GRID = list(
    itertools.product(
        (4, 6, 8, 10, 12, 15, 18, 24, 30, 36),
        ("bias", "contrast"),
        (0.025, 0.05, 0.075, 0.10, 0.125, 0.15, 0.175, 0.20, 0.25, 0.30, 0.40, 0.50),
    )
)


def affected(index, gap):
    return index >= 12 if not gap else 12 <= index < 84 or 84 + gap <= index < 156 + gap


def prepare(path, case):
    dose, gap = CASES[case]
    rows = []
    for w, index, f, c, y in path:
        prediction = f + (dose if affected(index, gap) else 0)
        loss = min(1.0, abs(prediction - y) / 4)
        control = min(1.0, abs(c - y) / 4)
        bias = max(-1.0, min(1.0, (prediction - y) / 4))
        contrast = max(-1.0, min(1.0, (prediction - c) / 4))
        rows.append((w, index, loss, control, loss - control, bias, contrast))
    return np.asarray(rows)


@njit
def kernel(path, length, column, limit):
    times = []
    block = -1
    total = 0.0
    for j in range(len(path)):
        if block >= 0:
            if j - block >= length:
                gap = signed = 0.0
                for t in range(j - length + 1, j + 1):
                    gap += path[t, 4]
                    signed += path[t, column]
                if gap <= 0.025 * length and abs(signed) <= limit * length:
                    block = -1
            continue
        if j % 6 == 0:
            total += 0.5 / 40 + (0.5 if j == 0 else 0.0)
        total *= 1 + (0.9 / 1.025) * (path[j, 4] - 0.025)
        if total >= 120:
            times.append(j)
            block = j
            total = 0.0
    return times


def fast(path, cfg):
    length, mode, limit = cfg
    return kernel(path, length, 6 if mode == "contrast" else 5, limit)


def params(cfg, ph=False):
    length, mode, limit = cfg
    options = {
        "horizon": 240,
        "stride": 6,
        "delta": 0.025,
        "rule": "fixed90",
        "first_mass": 0.5,
        "alpha": 0.05,
        "mode": "flags" if ph else "standalone",
        "recovery": length,
    }
    if ph:
        options.update(detectors=["ph"], followup=24)
    if mode != "none":
        options.update(guard_limit=limit)
    return options


def direct(key, path, cfg, ph=False, trace=None, case=None):
    mode = cfg[1]
    constructor = RecurrentMonitor if mode == "none" else GuardedMonitor
    monitor = constructor([key] + [f"_{i}" for i in range(5)], **params(cfg, ph))
    times = []
    for t, (when, index, y, c, _, bias, contrast) in enumerate(path):
        kwargs = {} if mode == "none" else {"guard": contrast if mode == "contrast" else bias}
        r = monitor.update(key, y, c, tick=t + 1, **kwargs)
        if r.alert:
            times.append(t)
        if trace is not None and (r.alert or r.flags or r.recovered):
            trace.append(
                {
                    **asdict(r),
                    "target_hour": int(index),
                    "received_hour": when,
                    "case": case,
                    "mode": "PH24" if ph else "standalone",
                }
            )
    return times


def metric(path, times, case):
    _, gap = CASES[case]
    if case == "natural":
        return int(bool(times))
    if not gap:
        return int(len(times) > 1)
    if len(times) < 2:
        return 0
    (u, a), (v, b) = path[times[:2], :2]
    return int(12 <= a < 84 and u < 84 and 84 + gap <= b < 156 + gap and v < 156 + gap)


def objective(row):
    d = row["counts"]
    excess = sum(
        max(0, x)
        for x in (
            d["natural"] - 6,
            24 - d["two8"],
            20 - d["two4"],
            d["sustain2"] - 5,
            d["sustain_neg2"] - 5,
            d["sustain4"] - 2,
            d["sustain8"] - 2,
        )
    )
    return (
        -excess,
        min(d["gap12"], d["gap36"]),
        d["gap12"] + d["gap36"],
        min(d["two2"], d["negative2"]),
        d["two2"] + d["negative2"],
        d["two4"],
        d["two8"],
        -sum(v for k, v in d.items() if k.startswith("sustain")),
        row["config"][0],
    )


def screen():
    dev = prev.pack([json.loads(r) for file in DEV for r in file.read_bytes().splitlines()])
    assert len(dev) == 30 and not set(dev).intersection(functools.reduce(operator.iadd, COHORTS, []))
    batches = {case: [prepare(v, case) for v in dev.values()] for case in CASES}
    for case in ("natural", "sustain2", "two8"):
        for cfg in ((12, "bias", 0.1), (12, "contrast", 0.1)):
            for path in batches[case][:3]:
                assert direct("pilot", path, cfg) == fast(path, cfg)
    scores = []
    for cfg in [*GRID, PREVIOUS]:
        counts = {case: sum(metric(path, fast(path, cfg), case) for path in paths) for case, paths in batches.items()}
        scores.append({"config": cfg, "counts": counts})
    choice = max(scores[:-1], key=objective)
    eligible = sum(objective(r)[0] == 0 for r in scores[:-1])
    for paths in batches.values():
        for path in paths:
            assert direct("audit", path, choice["config"]) == fast(path, choice["config"])
    return {"selected": choice, "eligible": eligible, "previous": scores[-1], "screen": scores[:-1]}


def packed(value):
    return (json.dumps(value, indent=2, allow_nan=False) + "\n").encode()


def validate(number, cohort, cfg, trace, verify):
    raw = []
    meta = {}
    for key in cohort:
        items, meta[key] = prev.fresh(key)
        raw.extend(items)
    raw.sort(key=lambda r: (datetime.fromisoformat(r["received_at"]), r["id"]))
    assert len({r["id"] for r in raw}) == len(raw)
    fleet = prev.pack(raw)
    assert set(fleet) == set(cohort)
    plan = {"addresses": cohort, "scale": 4, "guard_mode": cfg[1], **params(cfg)}
    group = {
        "meta": meta,
        "n": len(raw),
        "facts_sha": src.save(f"facts{number}.jsonl", src.lines(raw), verify),
        "plan_sha": src.save(f"plan{number}.json", packed(plan), verify),
    }
    for policy, params_used, ph in (("primary", cfg, False), ("PH24", cfg, True), ("prior", PREVIOUS, False)):
        group[policy] = {}
        for case in CASES:
            alerts = {}
            count = 0
            for key, rows in fleet.items():
                path = prepare(rows, case)
                times = direct(key, path, params_used, ph, trace if policy != "prior" else None, case)
                if not ph:
                    assert times == fast(path, params_used)
                count += metric(path, times, case)
                alerts[key] = [float(path[t, 0]) for t in times]
            group[policy][case] = {"count": count, "alerts": alerts}
    for case in CASES:
        for key in cohort:
            assert group["primary"][case]["alerts"][key][:1] == group["prior"][case]["alerts"][key][:1]
    return group


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    src.OUT.mkdir(exist_ok=True)
    dev = screen()
    digest = src.save("development.json", packed(dev), args.verify)
    cfg = dev["selected"]["config"]
    print(json.dumps({k: v for k, v in dev.items() if k != "screen"}), flush=True)
    if args.pilot:
        return
    trace = []
    groups = [validate(i, cohort, cfg, trace, args.verify) for i, cohort in enumerate(COHORTS)]
    total = {
        tag: {case: sum(g[tag][case]["count"] for g in groups) for case in CASES}
        for tag in ("primary", "PH24", "prior")
    }
    p = total["primary"]
    checks = {
        "coverage": all(r["n"] >= 200 for g in groups for r in g["meta"].values()),
        "natural": p["natural"] <= 3,
        "sustain2": p["sustain2"] <= 2,
        "sustain_neg2": p["sustain_neg2"] <= 2,
        "sustain4": p["sustain4"] <= 1,
        "sustain8": p["sustain8"] <= 1,
        "gap12": p["gap12"] >= 8,
        "gap36": p["gap36"] >= 10,
        "two8": p["two8"] >= 10,
        "two4": p["two4"] >= 8,
        "two2": p["two2"] >= 6,
        "negative2": p["negative2"] >= 6,
    }
    files = [
        *DEV,
        HERE / "protocol.json",
        Path(__file__),
        Path(prev.__file__),
        Path(src.__file__),
        HERE / "fetch.py",
        HERE / "input/manifest.json",
        HERE / "input/early-manifest.json",
        CODE / "fleetcal/episodes.py",
        CODE / "fleetcal/recurrent.py",
        CODE / "fleetcal/guarded.py",
    ]
    summary = {
        "configuration": cfg,
        "groups": groups,
        "checks": checks,
        "total": total,
        "field_null_known": False,
        "sources": {file.relative_to(CODE).as_posix(): src.digest(file) for file in files},
        "screen_sha": digest,
        "trace_sha": src.save("events.jsonl", src.lines(trace), args.verify),
    }
    src.save("summary.json", packed(summary), args.verify)
    print(json.dumps({"observations": sum(g["n"] for g in groups), "total": total, "checks": checks}))


if __name__ == "__main__":
    main()
