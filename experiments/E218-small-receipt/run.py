"""Screen on the old stations before decoding either holdout. Emit only JSON."""

import argparse
import hashlib
import itertools
import json
import math
import sys
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from fetch import COHORTS, load
from numba import njit

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
from fleetcal.recurrent import RecurrentMonitor

src = load("metar", "E215-receipt/run.py")
DEV = (HERE.parent / "E216-rolling/results/facts.jsonl", HERE.parent / "E217-distinct/results/facts.jsonl")
OLD = (4, 0.1, 36, "fixed80", 0.0)
DOSES = (0, 99, 2, -2, 4, 8)
NAMES = ("natural", "sustain8", "two2", "negative2", "two4", "two8")
OUT = HERE / "results"


def fresh(station):
    obs, bad, replaced = src.read_station(station)
    reports = []
    corrected = set()
    for prefix in ("early-", ""):
        for r in json.loads((HERE / "input" / f"{prefix}{station}.json").read_bytes()):
            o = datetime.fromtimestamp(r["obsTime"], UTC)
            w = datetime.fromisoformat(r["receiptTime"])
            if (
                (o < src.TEST) != bool(prefix)
                or r["metarType"] != "METAR"
                or not src.FIRST <= o < src.TEST + 240 * src.HOUR
            ):
                continue
            if w < o or r.get("temp") is None or not math.isfinite(r["temp"]):
                continue
            reports.append((w, o, float(r["temp"])))
            if "COR" in r["rawOb"].split():
                corrected.add((w, o))
    examples = []
    for hour, (receipt, o, y) in sorted(obs.items()):
        issue = hour - src.HOUR
        latest = max((v for v in reports if v[0] <= issue), key=lambda v: (v[1], v[0]), default=None)
        if latest is None:
            continue
        angle = 2 * math.pi * hour.hour / 24
        x = [1.0, math.sin(angle), math.cos(angle), latest[2]]
        examples.append((hour, x, latest[0], issue, o, receipt, y))
    train = [v for v in examples if v[5] < src.TEST - src.HOUR and v[0] < src.TEST]
    if len(train) < 24:
        raise ValueError(f"{station}: insufficient history")
    x = np.array([v[1] for v in train])
    y = np.array([v[-1] for v in train])
    coef = np.linalg.solve(x.T @ x + np.diag([0.0, 1.0, 1.0, 1.0]), x.T @ y)
    rows = []
    for hour, features, known, issue, o, w, y in examples:
        if hour < src.TEST:
            continue
        assert max(known, max(v[5] for v in train)) <= issue < o <= w
        rows.append(
            {
                "address": station,
                "id": station + "/" + o.isoformat(),
                "index": int((hour - src.TEST) / src.HOUR),
                "feature_received": known.isoformat(),
                "predicted_at": issue.isoformat(),
                "observed_at": o.isoformat(),
                "received_at": w.isoformat(),
                "candidate": features[3],
                "control": float(coef @ features),
                "actual": y,
            }
        )
    return rows, {
        "fit": len(train),
        "n": len(rows),
        "superseded": replaced,
        "invalid": bad,
        "corrections": sum((v[5], v[4]) in corrected for v in examples if v[0] >= src.TEST),
    }


def pack(rows):
    by_key = {}
    for r in rows:
        k = r["address"]
        w = datetime.fromisoformat(r["received_at"])
        by_key.setdefault(k, []).append(
            ((w - src.TEST) / src.HOUR, r["index"], r["candidate"], r["control"], r["actual"])
        )
    return {k: np.asarray(sorted(v)) for k, v in by_key.items()}


@njit
def kernel(path, scale, delta, recovery, rate, extra, dose):
    out = np.full(3, -1, np.int32)
    count = 0
    wealth = 0.0
    block = -1
    buffer = np.zeros(len(path))
    for j in range(len(path)):
        _arrival, index, forecast, control, actual = path[j]
        change = 12 <= index < 84 or 144 <= index < 216
        offset = (8 if index >= 12 else 0) if dose == 99 else (dose if change else 0)
        d = min(1.0, abs(forecast + offset - actual) / scale) - min(1.0, abs(control - actual) / scale)
        buffer[j] = d
        if block >= 0:
            if j - block >= recovery:
                gap = 0.0
                for k in range(j - recovery + 1, j + 1):
                    gap += buffer[k]
                if gap <= delta * recovery:
                    block = -1
            continue
        if j % 6 == 0:
            wealth += (1 - extra) / 40 + (extra if j == 0 else 0)
        wealth *= 1.0 + rate * (d - delta) / (1 + delta)
        if wealth >= 120:
            out[count] = j
            count += 1
            if count == 3:
                return out
            wealth = 0.0
            block = j
    return out


def evaluate(path, config, dose):
    scale, delta, window, rule, mass = config
    return kernel(path, float(scale), float(delta), window, 0.8 if rule == "fixed80" else 0.9, float(mass), dose)


def direct(key, path, config, dose, ph=False, trace=None):
    scale, delta, window, rule, mass = config
    addresses = [key] + [f"_peer{k}" for k in range(5)]
    mon = RecurrentMonitor(
        addresses,
        horizon=240,
        stride=6,
        alpha=0.05,
        mode="flags" if ph else "standalone",
        first_mass=mass,
        rule=rule,
        delta=delta,
        recovery=window,
        detectors=("ph",) if ph else (),
        followup=24 if ph else 0,
    )
    times = []
    for j, (received, i, f, c, y) in enumerate(path):
        change = 12 <= i < 84 or 144 <= i < 216
        offset = (8 if i >= 12 else 0) if dose == 99 else (dose if change else 0)
        r = mon.update(key, min(1.0, abs(f + offset - y) / scale), min(1.0, abs(c - y) / scale), tick=j + 1)
        if r.alert:
            times.append(j)
        if trace is not None and (r.alert or r.flags or r.recovered):
            trace.append(
                {
                    **asdict(r),
                    "received_hour": received,
                    "forecast_hour": int(i),
                    "case": NAMES[DOSES.index(dose)],
                    "mode": "PH24" if ph else "standalone",
                }
            )
    return times


def success(path, times, dose):
    if dose == 0:
        return bool(times)
    if dose == 99:
        return len(times) > 1
    return bool(
        len(times) >= 2
        and 12 <= path[times[0], 1] < 84
        and path[times[0], 0] < 84
        and 144 <= path[times[1], 1] < 216
        and path[times[1], 0] < 216
    )


def screen():
    dev = pack([json.loads(r) for path in DEV for r in path.read_bytes().splitlines()])
    assert len(dev) == 18
    scores = []
    for config in itertools.product(
        (2, 3, 4, 6), (0.0, 0.025, 0.05, 0.1), (18, 24, 36, 48), ("fixed80", "fixed90"), (0.0, 0.5)
    ):
        totals = []
        for dose in DOSES:
            number = 0
            for key, path in dev.items():
                times = [int(t) for t in evaluate(path, config, dose) if t >= 0]
                if len(scores) in (0, 67, 255):
                    assert times == direct(key, path, config, dose)[:3]
                number += success(path, times, dose)
            totals.append(number)
        scores.append({"config": config, **dict(zip(NAMES, totals, strict=True))})
    ok = [v for v in scores if v["natural"] <= 4 and v["sustain8"] <= 1 and v["two8"] >= 15 and v["two4"] >= 12]
    selected = (
        max(
            ok,
            key=lambda r: (
                r["two2"] + r["negative2"],
                min(r["two2"], r["negative2"]),
                r["two4"],
                r["two8"],
                -r["natural"],
                -r["sustain8"],
                r["config"][2],
            ),
        )["config"]
        if ok
        else OLD
    )
    for path in dev.values():
        for dose in DOSES:
            assert [int(t) for t in evaluate(path, selected, dose) if t >= 0] == direct("audit", path, selected, dose)[
                :3
            ]
    return selected, scores, len(ok)


def main(verify):
    src.pilot()
    cfg, scores, n = screen()
    print(json.dumps({"selected": cfg, "eligible": n, "grid": len(scores)}), flush=True)
    src.HERE = HERE
    summary = {"configuration": cfg, "eligible": n, "screen": scores, "groups": [], "sources": {}}
    trace = []
    all_rows = []
    OUT.mkdir(exist_ok=True)
    src.OUT = OUT
    for index, cohort in enumerate(COHORTS):
        meta = {}
        rows = []
        for key in cohort:
            batch, meta[key] = fresh(key)
            rows.extend(batch)
        rows.sort(key=lambda r: (datetime.fromisoformat(r["received_at"]), r["id"]))
        data = pack(rows)
        all_rows.extend(rows)
        group = {"meta": meta, "n": len(rows)}
        scale, delta, recovery, rule, extra = cfg
        plan = {
            "addresses": cohort,
            "scale": scale,
            "horizon": 240,
            "delta": delta,
            "recovery": recovery,
            "stride": 6,
            "rule": rule,
            "first_mass": extra,
            "mode": "standalone",
            "alpha": 0.05,
        }
        group["plan_sha"] = src.save(f"plan{index}.json", (json.dumps(plan, indent=2) + "\n").encode(), verify)
        group["facts_sha"] = src.save(f"facts{index}.jsonl", src.lines(rows), verify)
        for tag, policy, ph in (("primary", cfg, False), ("PH24", cfg, True), ("prior", OLD, False)):
            group[tag] = {}
            for dose, scenario in zip(DOSES, NAMES, strict=True):
                count = 0
                alerts = {}
                for key, path in data.items():
                    times = direct(key, path, policy, dose, ph, trace if tag != "prior" else None)
                    if not ph:
                        assert [t for t in evaluate(path, policy, dose) if t >= 0] == times[:3]
                    count += success(path, times, dose)
                    alerts[key] = [float(path[t, 0]) for t in times]
                group[tag][scenario] = {"count": count, "alerts": alerts}
        summary["groups"].append(group)
    assert len({r["id"] for r in all_rows}) == len(all_rows)
    summary["total"] = {
        tag: {case: sum(g[tag][case]["count"] for g in summary["groups"]) for case in NAMES}
        for tag in ("primary", "PH24", "prior")
    }
    p = summary["total"]["primary"]
    summary["checks"] = {
        "coverage": all(v["n"] >= 200 for g in summary["groups"] for v in g["meta"].values()),
        "positive2": p["two2"] >= 6,
        "negative2": p["negative2"] >= 6,
        "positive4": p["two4"] >= 8,
        "positive8": p["two8"] >= 10,
        "natural_workload": p["natural"] <= 3,
        "persistent_duplicates": p["sustain8"] <= 1,
    }
    summary["sources"] = {
        p.relative_to(CODE).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (
            Path(__file__),
            Path(src.__file__),
            *DEV,
            HERE / "fetch.py",
            HERE / "protocol.json",
            HERE / "input/manifest.json",
            HERE / "input/early-manifest.json",
            CODE / "fleetcal/episodes.py",
            CODE / "fleetcal/recurrent.py",
            CODE / "fleetcal/live.py",
        )
    }
    summary["trace_sha"] = src.save("events.jsonl", src.lines(trace), verify)
    src.save("summary.json", (json.dumps(summary, indent=2, allow_nan=False) + "\n").encode(), verify)
    print(json.dumps({"n": len(all_rows), "total": summary["total"], "checks": summary["checks"]}))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--verify", action="store_true")
    main(cli.parse_args().verify)
