"""E276. Freeze numerical results separately from irreproducible wall times."""

import argparse
import hashlib
import io
import json
import runpy
import sys
import time
import tracemalloc
from fractions import Fraction
from pathlib import Path

import numba
import numpy as np
import river
import scipy
from river import drift
from scipy import special

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

import audit

from fleetcal import FleetCal

OUT = HERE / "results"
NY = HERE.parent / "E275-open-flag"
KERNEL = HERE.parent / "E229-record-tail/record.py"


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def encode(row):
    return (json.dumps(row, sort_keys=True, allow_nan=False, indent=2) + "\n").encode()


def npy(a):
    s = io.BytesIO()
    np.save(s, a, allow_pickle=False)
    return s.getvalue()


def benchmark(seed):
    bank, sieve, test, info = audit.banks(seed)
    Bank = runpy.run_path(str(KERNEL))["Bank"]
    model = Bank(bank, mode="point", u=0)
    k = model.k
    total = float(model.total)
    gamma = special.gammaincinv(k, 0.05)
    rows = []
    for d in audit.LEVELS:
        q = Fraction(1, d)
        hits = {}
        for name, ref in [("rank", bank), ("sieve", sieve)]:
            rank = 1 + len(ref) - np.searchsorted(np.sort(ref), test, side="left")
            hits[name] = int((rank * d <= len(ref) + 1).sum())
        if d <= len(bank) + 1:
            hits["E229"] = hits["guard"] = hits["rank"]
        else:
            extreme = test[test > bank.max()]
            selected = [v for v in extreme if model.evaluate(float(v)).p <= q]
            hits["E229"] = len(selected)
            hits["guard"] = sum(int(gamma * v / total >= np.log(d)) for v in selected)
        rows.append(
            {
                "q": float(q),
                "rules": {key: {"count": v, "ci": audit.interval(v, len(test), 0.05)} for key, v in hits.items()},
            }
        )
    return {"fit": info, "rows": rows, "native": int((test > 50).sum()), "n": len(test)}, (bank, sieve, test)


def field():
    src = runpy.run_path(str(NY / "archive.py"))
    hashes = json.loads((NY / "results/summary.json").read_text("utf8"))["field"]["source_sha256"]
    archives = {}
    for kind in src["KINDS"]:
        file = src["path"]("202501", kind)
        assert hashes[file.name] == sha(file.read_bytes())
        archives[file.name] = hashes[file.name]
    data = src["read_month"]("202501")
    buf = io.BytesIO()
    stats = []
    timing = []
    for j, zone in enumerate(src["ZONES"]):
        for i, typ in enumerate((drift.PageHinkley, drift.binary.DDM, drift.ADWIN)):
            m = FleetCal(typ(), seed=276100 + 10 * j + i)
            rows = []
            ns = []
            for x in data[:, j]:
                value = float(x) if i == 0 else int(x > 0)
                start = time.perf_counter_ns()
                r = m.update(value)
                ns.append(time.perf_counter_ns() - start)
                rows.append(r)
                buf.write((json.dumps({"zone": zone, "input": value, **r}, allow_nan=False) + "\n").encode())
            scored = [r for r in rows if r["score"] is not None]
            flags = [r for r in scored if r["drift_detected"]]
            stats.append(
                {
                    "zone": zone,
                    "detector": typ.__name__,
                    "scores": len(scored),
                    "flags": len(flags),
                    "min_local": min(r["p_value"] for r in scored),
                    "min_period": rows[-1]["period_min"],
                    "ones": sum(r["p_value"] == 1 for r in scored),
                    "max_draws": max(r["draws"] for r in scored),
                    "median_draws": float(np.median([r["draws"] for r in scored])),
                    "first_flag": flags[0] if flags else None,
                }
            )
            q = np.percentile(np.array(ns) / 1e6, [50, 95, 99, 100])
            timing.append(
                {"zone": zone, "detector": typ.__name__, "ms_p50_p95_p99_max": q.tolist(), "seconds": sum(ns) / 1e9}
            )
            print("NYISO", zone, typ.__name__, len(scored), len(flags), flush=True)
    return {"input": archives, "rows": stats}, timing, buf.getvalue(), data


def memory(data):
    tracemalloc.start()
    try:
        m = FleetCal(drift.PageHinkley(), seed=276100)
        for x in data[:, 0]:
            m.update(float(x))
        return tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()


def pilot():
    for name in ("ar", "ddm", "adwin"):
        i = next(i for i, (k, _) in enumerate(audit.CELLS) if k == name)
        a = audit.cell(27600, i, 16)
        assert a.shape == (16, 1, 3)
        assert (a[:, 0, 0] > 0).all() and (a[:, 0, 0] <= a[:, 0, 1]).all()
        # Independent live update check on all three paths before timing.
        typ = {"ar": drift.PageHinkley, "ddm": drift.binary.DDM, "adwin": drift.ADWIN}[name]
        d = typ()
        m = FleetCal(typ(), seed=27600)
        for v in audit.generate(name, 0.7, 1, np.random.default_rng(27600))[0]:
            r = m.update(float(v))
            d.update(float(v))
            assert r["drift_detected"] == bool(d.drift_detected)
    print("pilot ok", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("assertions required")
    files = [
        HERE / "README.md",
        HERE / "run.py",
        HERE / "audit.py",
        KERNEL,
        NY / "archive.py",
        NY / "results/summary.json",
        *[ROOT / "fleetcal" / f for f in ("_river_score.py", "river_score.py", "calib.py")],
    ]
    manifest = {str(p.relative_to(ROOT).as_posix()): sha(p.read_bytes()) for p in files}
    outputs = {}
    if not args.verify:
        OUT.mkdir(exist_ok=True)

    def emit(name, blob):
        p = OUT / name
        if args.verify:
            if p.read_bytes() != blob:
                raise ValueError("mismatch " + name)
        else:
            p.write_bytes(blob)
        outputs[name] = sha(blob)

    pilot()
    result = {
        "input": manifest,
        "versions": [river.__version__, np.__version__, numba.__version__, scipy.__version__],
        "cells": {},
        "banks": {},
    }
    for seed in audit.SEEDS:
        for i, (name, _) in enumerate(audit.CELLS):
            key = f"{seed}-{name}"
            a = audit.cell(seed, i, 128 if name == "full" else 40000)
            emit(key + ".npy", npy(a))
            result["cells"][key] = audit.summarize(name, a)
            print(key, a.shape, round(float(a[:, :, 2].mean()), 2), flush=True)
        record, arrays = benchmark(seed)
        result["banks"][str(seed)] = record
        for k, a in zip(("rank", "sieve", "query"), arrays):
            emit(f"{seed}-{k}.npy", npy(a))
        print("banks", seed, flush=True)
    result["field"], timing, log, data = field()
    emit("nyiso.jsonl", log)
    result["outputs"] = dict(outputs)
    emit("summary.json", encode(result))
    if not args.verify:
        (OUT / "timing.json").write_bytes(
            encode({"timings": timing, "traced_CAPITL_PH_bytes": memory(data), "summary": outputs["summary.json"]})
        )
    print("verified" if args.verify else "written", len(outputs), outputs["summary.json"])


if __name__ == "__main__":
    main()
