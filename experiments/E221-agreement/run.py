"""Audit operational recovery by forecast agreement under unchanged inference."""

import argparse
import itertools
import json
import math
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
from fleetcal.agreement import AgreementMonitor

old = load("signed_guard", "E220-rearm/run.py")
src = old.src
src.HERE = old.prev.HERE = HERE
src.OUT = HERE / "results"
DEV = [*old.DEV, *(HERE.parent / f"E220-rearm/results/facts{i}.jsonl" for i in range(2))]
PRIOR = (12, "bias", 0.1)
LENGTHS = (3, 4, 5, 6, 8, 10, 12, 15, 18, 24, 30, 36)
SPREAD = (0.025, 0.05, 0.075, 0.10, 0.125, 0.15, 0.175, 0.20, 0.225, 0.25, 0.30, 0.35, 0.40, 0.45)
LOSS = (0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.75, 1.0)
CASES = (*old.CASES, "common4")


def rolling(path, w):
    spread = np.abs(path[:, 6]).tolist()
    loss = path[:, 2].tolist()
    out = np.full((len(path), 2), np.inf)
    for t in range(w, len(path) + 1):
        out[t - 1, 0] = math.fsum(spread[t - w : t])
        out[t - 1, 1] = math.fsum(loss[t - w : t])
    return out


@njit
def kernel(path, windows, length, a, b):
    times = []
    block = -1
    total = 0.0
    for j in range(len(path)):
        if block >= 0:
            if j - block >= length and windows[j, 0] <= a * length and windows[j, 1] <= b * length:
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


def options(cfg, ph=False):
    w, a, b = cfg
    return {**old.params((w, "none", 1.0), ph), "agreement_limit": a, "loss_limit": b}


def direct(key, path, cfg, ph=False, trace=None, case=None):
    monitor = AgreementMonitor([key] + [f"_{i}" for i in range(5)], **options(cfg, ph))
    times = []
    for t, (when, index, y, c, _, _bias, contrast) in enumerate(path):
        r = monitor.update(key, y, c, tick=t + 1, spread=abs(contrast))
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


def objective(row):
    d = row["counts"]
    excess = sum(
        max(0, x)
        for x in (
            34 - d["two8"],
            30 - d["two4"],
            d["sustain2"] - 5,
            d["sustain_neg2"] - 5,
            d["sustain4"] - 2,
            d["sustain8"] - 2,
        )
    )
    return (-excess, *old.objective(row)[1:])


def screen():
    dev = old.prev.pack([json.loads(r) for file in DEV for r in file.read_bytes().splitlines()])
    assert len(dev) == 42 and not set(dev).intersection(s for cohort in COHORTS for s in cohort)
    batches = {case: [old.prepare(v, case) for v in dev.values()] for case in old.CASES}
    for case in ("natural", "sustain2", "two8"):
        for path in batches[case][:3]:
            cfg = (6, 0.15, 0.4)
            assert direct("pilot", path, cfg) == kernel(path, rolling(path, cfg[0]), *cfg)
    scores = []
    for w in LENGTHS:
        blocks = {case: [(p, rolling(p, w)) for p in paths] for case, paths in batches.items()}
        for a, b in itertools.product(SPREAD, LOSS):
            cfg = (w, a, b)
            counts = {
                case: sum(old.metric(p, kernel(p, windows, *cfg), case) for p, windows in pairs)
                for case, pairs in blocks.items()
            }
            scores.append({"config": cfg, "counts": counts})
    choice = max(scores, key=objective)
    eligible = sum(objective(r)[0] == 0 for r in scores)
    cfg = choice["config"]
    for paths in batches.values():
        for path in paths:
            assert direct("audit", path, cfg) == kernel(path, rolling(path, cfg[0]), *cfg)
    return {"selected": choice, "eligible": eligible, "screen": scores}


def prepare(rows, case):
    if case != "common4":
        return old.prepare(rows, case)
    # Both predictions shift together, the label and arrival time stay intact.
    shifted = rows.copy()
    shifted[shifted[:, 1] >= 12, 2:4] += 4
    return old.prepare(shifted, "natural")


def validate(number, cohort, cfg, trace, verify):
    raw = []
    meta = {}
    for key in cohort:
        items, meta[key] = old.prev.fresh(key)
        raw.extend(items)
    raw.sort(key=lambda r: (datetime.fromisoformat(r["received_at"]), r["id"]))
    assert len({r["id"] for r in raw}) == len(raw)
    fleet = old.prev.pack(raw)
    assert set(fleet) == set(cohort)
    plan = {"addresses": cohort, "scale": 4, "guard_mode": "agreement", **options(cfg)}
    group = {
        "meta": meta,
        "n": len(raw),
        "facts_sha": src.save(f"facts{number}.jsonl", src.lines(raw), verify),
        "plan_sha": src.save(f"plan{number}.json", old.packed(plan), verify),
    }
    for policy in ("primary", "PH24", "prior"):
        group[policy] = {}
        for case in CASES:
            alerts = {}
            count = 0
            for key, rows in fleet.items():
                path = prepare(rows, case)
                if policy == "prior":
                    times = old.direct(key, path, PRIOR)
                else:
                    times = direct(key, path, cfg, policy == "PH24", trace, case)
                if policy == "primary":
                    assert times == kernel(path, rolling(path, cfg[0]), *cfg)
                count += int(bool(times)) if case == "common4" else old.metric(path, times, case)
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
    digest = src.save("development.json", old.packed(dev), args.verify)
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
        Path(old.__file__),
        Path(old.prev.__file__),
        Path(src.__file__),
        HERE / "fetch.py",
        HERE / "input/manifest.json",
        HERE / "input/early-manifest.json",
        CODE / "fleetcal/episodes.py",
        CODE / "fleetcal/recurrent.py",
        CODE / "fleetcal/guarded.py",
        CODE / "fleetcal/agreement.py",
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
    src.save("summary.json", old.packed(summary), args.verify)
    print(json.dumps({"observations": sum(g["n"] for g in groups), "total": total, "checks": checks}))


if __name__ == "__main__":
    main()
