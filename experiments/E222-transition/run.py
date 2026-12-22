"""Evaluate short and long operational returns with exactly the same spending plan."""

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
from fleetcal.transition import TransitionMonitor

base = load("slow", "E221-agreement/run.py")
old = base.old
src = base.src
src.HERE = old.prev.HERE = HERE
src.OUT = HERE / "results"
DEV = [*base.DEV, *(HERE.parent / f"E221-agreement/results/facts{i}.jsonl" for i in range(2))]
SLOW = (18, 0.35, 0.4)
WIDTHS = (3, 4, 5, 6, 8, 10)
HIGHS = (0.70, 0.80, 0.85, 0.90, 0.95, 0.975, 1.0)
SPREAD = (0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50)
LOSS = (0.30, 0.40, 0.50, 0.60, 0.75, 1.0)


@njit
def kernel(path, slow, opening, fast, w, high, a, b):
    times = []
    block = -1
    total = 0.0
    for j in range(len(path)):
        if block >= 0:
            ordinary = j - block >= 18 and slow[j, 0] <= 0.35 * 18 and slow[j, 1] <= 0.4 * 18
            early = (
                j - block >= 8 + w and opening[block + 8, 0] >= high * 8 and fast[j, 0] <= a * w and fast[j, 1] <= b * w
            )
            if ordinary or early:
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
    if cfg is None:
        return base.options(SLOW, ph)
    w, high, a, b = cfg
    return {**base.options(SLOW, ph), "fast_window": w, "high_spread": high, "fast_spread": a, "fast_loss": b}


def direct(key, path, cfg, ph=False, trace=None, case=None):
    if cfg is None:
        return base.direct(key, path, SLOW, ph, trace, case)
    mon = TransitionMonitor([key] + [f"_{i}" for i in range(5)], **options(cfg, ph))
    times = []
    for t, (when, index, y, c, _, _bias, contrast) in enumerate(path):
        r = mon.update(key, y, c, tick=t + 1, spread=abs(contrast))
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


def fast(path, cfg):
    if cfg is None:
        return base.kernel(path, base.rolling(path, 18), *SLOW)
    return kernel(path, base.rolling(path, 18), base.rolling(path, 8), base.rolling(path, cfg[0]), *cfg)


def priority(row):
    d = row["counts"]
    w, h, a, b = row["config"]
    return (
        d["gap12"],
        d["gap36"],
        min(d["two2"], d["negative2"]),
        d["two2"] + d["negative2"],
        d["two4"],
        d["two8"],
        h,
        w,
        -a,
        -b,
    )


def screen():
    dev = old.prev.pack([json.loads(r) for file in DEV for r in file.read_bytes().splitlines()])
    assert len(dev) == 54 and not set(dev).intersection(s for cohort in COHORTS for s in cohort)
    batches = {case: [base.prepare(v, case) for v in dev.values()] for case in old.CASES}
    for case in ("natural", "sustain2", "gap12", "two8"):
        for path in batches[case][:3]:
            cfg = (6, 0.9, 0.4, 0.5)
            assert direct("pilot", path, cfg) == fast(path, cfg)
    ref = {
        case: {i for i, p in enumerate(paths) if old.metric(p, fast(p, None), case)} for case, paths in batches.items()
    }
    blocks = {case: [(p, base.rolling(p, 18), base.rolling(p, 8)) for p in paths] for case, paths in batches.items()}
    scores = []
    for w in WIDTHS:
        work = {case: [(*q, base.rolling(q[0], w)) for q in dataset] for case, dataset in blocks.items()}
        for h, a, b in itertools.product(HIGHS, SPREAD, LOSS):
            cfg = (w, h, a, b)
            hits = {
                case: {i for i, row in enumerate(records) if old.metric(row[0], kernel(*row, *cfg), case)}
                for case, records in work.items()
            }
            ok = all(hits[k] <= ref[k] for k in hits if k.startswith("sustain")) and all(
                len(hits[k]) >= len(ref[k]) for k in ("two4", "two8")
            )
            scores.append({"config": cfg, "eligible": ok, "counts": {k: len(v) for k, v in hits.items()}})
    accepted = [r for r in scores if r["eligible"]]
    prior = {k: len(v) for k, v in ref.items()}
    choice = max(accepted, key=priority) if accepted else {"config": None, "counts": prior}
    cfg = choice["config"]
    for paths in batches.values():
        for path in paths:
            assert direct("audit", path, cfg) == fast(path, cfg)
    return {"selected": choice, "eligible": len(accepted), "prior": prior, "screen": scores}


def lag(path, times):
    out = []
    for j, start in enumerate((12, 96)):
        if len(times) > j:
            when, index = path[times[j], :2]
            if start <= index < start + 72 and when < start + 72:
                out.append(float(when - start))
                continue
        out.append(72.0)
    return out


def validate(number, cohort, cfg, trace, verify):
    raw = []
    meta = {}
    manifests = [json.loads((HERE / "input" / f"{prefix}manifest.json").read_bytes()) for prefix in ("", "early-")]
    for key in cohort:
        if any(m[key]["status"] == 204 for m in manifests):
            meta[key] = {"n": 0, "reason": "AWC HTTP 204", "status": [m[key]["status"] for m in manifests]}
            continue
        items, meta[key] = old.prev.fresh(key)
        raw.extend(items)
    raw.sort(key=lambda r: (datetime.fromisoformat(r["received_at"]), r["id"]))
    assert len({r["id"] for r in raw}) == len(raw)
    fleet = old.prev.pack(raw)
    missing = {key for key, details in meta.items() if not details["n"]}
    assert set(fleet) == set(cohort) - missing
    plan = {"addresses": cohort, "scale": 4, "guard_mode": "transition" if cfg else "agreement", **options(cfg)}
    group = {
        "meta": meta,
        "n": len(raw),
        "facts_sha": src.save(f"facts{number}.jsonl", src.lines(raw), verify),
        "plan_sha": src.save(f"plan{number}.json", old.packed(plan), verify),
    }
    for policy in ("primary", "PH24", "prior"):
        group[policy] = {}
        for case in base.CASES:
            alerts = {key: [] for key in sorted(missing)}
            delays = {key: [72.0, 72.0] for key in sorted(missing)} if case == "gap12" else {}
            count = 0
            for key, rows in fleet.items():
                path = base.prepare(rows, case)
                times = direct(
                    key,
                    path,
                    None if policy == "prior" else cfg,
                    policy == "PH24",
                    trace if policy != "prior" else None,
                    case,
                )
                if policy != "PH24":
                    assert times == fast(path, None if policy == "prior" else cfg)
                count += int(bool(times)) if case == "common4" else old.metric(path, times, case)
                alerts[key] = [float(path[t, 0]) for t in times]
                if case == "gap12":
                    delays[key] = lag(path, times)
            group[policy][case] = {"count": count, "alerts": alerts}
            if delays:
                group[policy][case]["penalized_lag"] = delays
    for case in base.CASES:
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
        tag: {case: sum(g[tag][case]["count"] for g in groups) for case in base.CASES}
        for tag in ("primary", "PH24", "prior")
    }
    delay = {
        tag: np.mean([v for g in groups for v in g[tag]["gap12"]["penalized_lag"].values()], axis=0).tolist()
        for tag in total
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
        HERE / "availability.json",
        Path(__file__),
        Path(base.__file__),
        Path(old.__file__),
        Path(old.prev.__file__),
        Path(src.__file__),
        HERE / "fetch.py",
        HERE / "input/manifest.json",
        HERE / "input/early-manifest.json",
        CODE / "fleetcal/episodes.py",
        CODE / "fleetcal/recurrent.py",
        CODE / "fleetcal/agreement.py",
        CODE / "fleetcal/transition.py",
    ]
    summary = {
        "configuration": cfg,
        "planned": 12,
        "observed": sum(r["n"] > 0 for g in groups for r in g["meta"].values()),
        "unavailable": [k for g in groups for k, r in g["meta"].items() if r["n"] == 0],
        "groups": groups,
        "checks": checks,
        "total": total,
        "field_null_known": False,
        "mean_penalized_lag_gap12": delay,
        "sources": {file.relative_to(CODE).as_posix(): src.digest(file) for file in files},
        "screen_sha": digest,
        "trace_sha": src.save("events.jsonl", src.lines(trace), args.verify),
    }
    src.save("summary.json", old.packed(summary), args.verify)
    print(
        json.dumps({"observations": sum(g["n"] for g in groups), "total": total, "checks": checks, "mean_lag": delay})
    )


if __name__ == "__main__":
    main()
