"""Audit the frozen E218 rule. All outputs are JSON, times count from 1."""

import argparse
import hashlib
import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
from numba import njit
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
FOLDER = HERE.parent / "E218-small-receipt/results"
OUT = HERE / "results/summary.json"
ORIGIN = datetime(2026, 12, 6, tzinfo=UTC)
sys.path.insert(0, str(CODE))
from fleetcal.recurrent import RecurrentMonitor

PLAN = {
    "horizon": 240,
    "stride": 6,
    "alpha": 0.05,
    "mode": "standalone",
    "rule": "fixed90",
    "first_mass": 0.5,
    "recovery": 18,
    "delta": 0.025,
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs():
    groups = []
    hashes = {}
    manifest = json.loads((FOLDER / "summary.json").read_bytes())
    for i in range(2):
        plan = FOLDER / f"plan{i}.json"
        data = FOLDER / f"facts{i}.jsonl"
        spec = json.loads(plan.read_bytes())
        addresses = spec.pop("addresses")
        assert len(addresses) == 6 and spec == {**PLAN, "scale": 4}
        for path, key in ((plan, "plan_sha"), (data, "facts_sha")):
            hashes[path.name] = sha(path)
            assert hashes[path.name] == manifest["groups"][i][key]
        group = {k: [] for k in addresses}
        for line in data.read_bytes().splitlines():
            r = json.loads(line)
            arrival = (datetime.fromisoformat(r["received_at"]) - ORIGIN) / timedelta(hours=1)
            group[r["address"]].append((r["index"], arrival, r["candidate"], r["control"], r["actual"]))
        assert all(200 <= len(v) <= 240 and np.all(np.diff(np.asarray(v)[:, 1]) >= 0) for v in group.values())
        groups.append(group)
    for path in (
        HERE / "protocol.json",
        HERE / "run.py",
        CODE / "fleetcal/episodes.py",
        CODE / "fleetcal/recurrent.py",
    ):
        hashes[path.name] = sha(path)
    return groups, hashes


def diff(row, offset=0):
    _, _, f, c, y = row
    return min(1.0, abs(f + offset - y) / 4) - min(1.0, abs(c - y) / 4)


@njit
def draw(u, mag, dependent):
    for i in range(len(u)):
        prior = 0.0
        for j in range(len(mag)):
            a = (1.0 if prior < 0 else 0.4) if dependent else mag[j]
            prior = a if a <= 0.025 or u[i, j] < 0.5 * (1 + 0.025 / a) else -a
            u[i, j] = prior
    return u


@njit
def kernel(d, k):
    # All active starts have the very same fixed stake in this plan.
    counts = np.zeros(len(d), np.int32)
    times = np.zeros_like(d, dtype=np.int16)
    for i in range(len(d)):
        total = 0.0
        block = -1
        for t in range(d.shape[1]):
            if block >= 0:
                if t - block >= 18:
                    gap = 0.0
                    for j in range(t - 17, t + 1):
                        gap += d[i, j]
                    if gap <= 18 * 0.025:
                        block = -1
                continue
            if t % 6 == 0:
                total += 0.5 / 40 + (0.5 if t == 0 else 0.0)
            total *= 1 + (0.90 / 1.025) * (d[i, t] - 0.025)
            if total >= k / 0.05:
                times[i, counts[i]] = t + 1
                counts[i] += 1
                block = t
                total = 0.0
    return counts, times


def public(path, k):
    monitor = RecurrentMonitor([str(i) for i in range(k)], **PLAN)
    times = []
    for t, d in enumerate(path, 1):
        if monitor.update("0", max(d, 0.0), max(-d, 0.0), tick=t).alert:
            times.append(t)
    return times


def audit(paths, k):
    counts, events = kernel(paths, k)
    for path, count, times in zip(paths, counts, events, strict=True):
        assert public(path, k) == times[:count].tolist()
    return len(paths)


def pilot():
    quiet = np.zeros(240)
    repeated = np.tile(np.r_[np.ones(20), np.zeros(20)], 6)
    null = draw(np.random.default_rng(219).random((8, 240)), quiet, True)
    paths = np.vstack([quiet, repeated, null])
    checks = 0
    for k in (6, 100):
        checks += audit(paths, k)
        assert not public(quiet, k) and len(public(repeated, k)) >= 3
    return checks


def cell(seed, idx, k, case, n, mag):
    rng = np.random.default_rng(np.random.SeedSequence([seed, idx]))
    hits = total = multiple = audits = 0
    for start in range(0, n, 2048):
        u = rng.random((min(n - start, 2048), len(mag)))
        paths = draw(u, mag, case == "dependent")
        counts, times = kernel(paths, k)
        if not start:
            audits += audit(paths[:1], k)
        if not hits and counts.any():
            i = int(np.argmax(counts))
            assert public(paths[i], k) == times[i, : counts[i]].tolist()
            audits += 1
        hits += int(np.count_nonzero(counts))
        total += int(counts.sum())
        multiple += int(np.count_nonzero(counts > 1))
    # Conditional on any release, each next release costs another
    # crossing with probability at most q under these pointwise nulls.
    upper = float(beta.isf(0.05 / 32, hits + 1, n - hits)) if hits < n else 1.0
    return {
        "case": case,
        "k": k,
        "paths": n,
        "length": len(mag),
        "any": hits,
        "releases": total,
        "extra": total - hits,
        "multiple": multiple,
        "mean": total / n,
        "upper": upper / (1 - 0.05 / k),
        "api_checks": audits,
    }


def simulate(groups, seed):
    cells = []
    bounds = {}
    for case, k, a in (("unit", 6, 1.0), ("quarter", 6, 0.25), ("dependent", 6, 0.4), ("unit100", 100, 1.0)):
        row = cell(seed, len(cells), k, case, 80000 if k == 6 else 400000, np.full(240, a))
        cells.append(row)
        bounds[case] = k * row["upper"]
    for i, group in enumerate(groups):
        for station, path in group.items():
            mag = np.array([abs(diff(r)) for r in path])
            cells.append(cell(seed, len(cells), 6, station, 40000, mag))
        bounds[f"magnitudes{i}"] = sum(c["upper"] for c in cells[-6:])
    return {"seed": seed, "cells": cells, "fleet_upper": bounds, "paths": sum(r["paths"] for r in cells)}


def affected(i, gap):
    return i >= 12 if gap is None else 12 <= i < 84 or 84 + gap <= i < 156 + gap


def stress(groups):
    output = {}
    for dose, gap in ((2, None), (4, None), (8, None), (8, 12), (8, 36)):
        times = {}
        pairs = 0
        for group in groups:
            for station, path in group.items():
                d = np.array([diff(r, dose if affected(r[0], gap) else 0) for r in path])
                events = public(d, 6)
                counts, ticks = kernel(d[None, :], 6)
                assert ticks[0, : counts[0]].tolist() == events
                times[station] = [path[t - 1][:2] for t in events]
                if gap is not None and len(events) >= 2:
                    (a, u), (b, v) = times[station][:2]
                    pairs += int(12 <= a < 84 and u < 84 and 84 + gap <= b < 156 + gap and v < 156 + gap)
        name = f"sustained{dose}" if gap is None else f"two8_gap{gap}"
        output[name] = {
            "issued": sum(bool(v) for v in times.values()),
            "more_than_one": sum(len(v) > 1 for v in times.values()),
            "timely_pairs": pairs if gap is not None else None,
            "target_and_receipt_hours": times,
        }
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    groups, hashes = inputs()
    checks = pilot()
    practical = stress(groups)
    if args.pilot:
        print(json.dumps({"pilot_paths": checks, "real_checks": 60}))
        return
    sims = [simulate(groups, seed) for seed in (219016, 219116)]
    upper = max(max(s["fleet_upper"].values()) for s in sims)
    result = {
        "plan": PLAN,
        "hashes": hashes,
        "pilot_paths": checks,
        "path_count": sum(s["paths"] for s in sims),
        "simulations": sims,
        "max_upper": upper,
        "null_result": "pass" if upper <= 0.05 else "inconclusive",
        "observed_stress": practical,
        "field_false_count_known": False,
    }
    raw = (json.dumps(result, indent=2, allow_nan=False) + "\n").encode()
    if args.verify:
        if OUT.read_bytes() != raw:
            raise ValueError("E219 output changed")
    else:
        OUT.parent.mkdir(exist_ok=True)
        OUT.write_bytes(raw)
    print(
        json.dumps(
            {
                "verified": args.verify,
                "paths": result["path_count"],
                "max_upper": upper,
                "bounds": [s["fleet_upper"] for s in sims],
                "stress": {
                    k: {field: v[field] for field in ("issued", "more_than_one", "timely_pairs")}
                    for k, v in practical.items()
                },
            }
        )
    )


if __name__ == "__main__":
    main()
