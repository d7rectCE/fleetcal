"""E281: one frozen diagnostic profile, two sites, paired daily review logs."""

import argparse
import hashlib
import json
import runpy
import sys
from fractions import Fraction
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
import river
from river import drift

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from fleetcal import FleetCal
from fleetcal.readiness import audit_reference, triage

E09 = HERE.parent / "E09-rtu-labelled-transfer"
old = runpy.run_path(str(E09 / "run.py"))
Q = Fraction(1, 1200)
OUT = HERE / "results"


def encoded(a):
    return (json.dumps(a, sort_keys=True, allow_nan=False, ensure_ascii=False) + "\n").encode()


def hash_bytes(b):
    return hashlib.sha256(b).hexdigest()


def reference(bank, j, k):
    a = bank[:, k]
    valid = np.isfinite(a)
    start = 0
    size = 0
    for i in np.flatnonzero(np.diff(np.r_[0, valid.astype(int)]) == 1):
        n = 0
        for v in valid[i : i + 432]:
            if not v:
                break
            n += 1
        if n > size:
            size = n
            start = int(i)
        if size == 432:
            break
    xs = a[start : start + size]
    ts = 600 * np.arange(size)
    ref = audit_reference(xs, ts, step=600, cycle=144, streams=4, detector="ph", seed=[28100, j, k])
    return {"offset": start, **ref}, b"".join(
        encoded({"time": int(t), "x": float(v)}) for t, v in zip(ts, xs, strict=True)
    )


def pilot():
    for i, x in enumerate([np.zeros(432), np.arange(432.0), np.random.default_rng(28100).normal(size=432)]):
        ref, _ = reference(x[:, None], i, 0)
        m = FleetCal(drift.PageHinkley(), seed=28100 + i, horizon=144, flag_calibration=True)
        seen = []
        for v in x[:144]:
            r = m.update(float(v))
            seen.append(triage(r, ref, Q))
        if i == 0:
            assert ref["reason"] == "degenerate" and set(seen) == {"no_flag"}
        if i == 1:
            assert "manual_reference" in seen
        if i == 2:
            assert len(ref["checks"]) == 3
    print("pilot ok", flush=True)


def day(site, j, phase, index, date, x, seed, refs, logs):
    row = {"site": site, "phase": phase, "date": str(date.date()), "seed": seed, "complete": bool(np.isfinite(x).all())}
    if not row["complete"]:
        return row
    counts = {k: 0 for k in ("native", "e276", "e277", "manual_reference", "manual_resolution", "priority", "routine")}
    for k, channel in enumerate(old["CHANNELS"]):
        m = FleetCal(
            drift.PageHinkley(), seed=[seed, j, phase == "fault", index, k], horizon=144, flag_calibration=True
        )
        first = True
        for t, v in enumerate(x[:, k]):
            r = m.update(float(v))
            if not r["drift_detected"]:
                continue
            counts["native"] += 1
            old_pass = first and Fraction(r["period_fraction"]) <= Q
            if old_pass:
                first = False
            passed = Fraction(r["flag_period_fraction"]) <= Q
            label = triage(r, refs[channel], Q)
            counts["e276"] += int(old_pass)
            counts["e277"] += int(passed)
            counts[label] += 1
            logs.append(
                {
                    **row,
                    "channel": channel,
                    "window_start": str(date + pd.Timedelta(minutes=10 * t)),
                    "input": float(v),
                    "triage": label,
                    "e276": old_pass,
                    "e277": passed,
                    **r,
                }
            )
    counts["manual_or_priority"] = sum(counts[key] for key in ("manual_reference", "manual_resolution", "priority"))
    assert counts["native"] == counts["manual_or_priority"] + counts["routine"]
    return {**row, "counts": counts}


def aggregate(days):
    full = [d["counts"] for d in days if d["complete"]]
    if not full:
        raise ValueError("no complete days")
    return {
        "calendar": len(days),
        "complete": len(full),
        "days": {k: sum(row[k] > 0 for row in full) for k in full[0]},
        "flags": {k: sum(row[k] for row in full) for k in full[0]},
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--verify", action="store_true")
    args = p.parse_args()
    if not __debug__:
        raise RuntimeError("assertions required")
    pilot()
    if args.pilot:
        return
    if not args.verify:
        OUT.mkdir(exist_ok=True)
    outputs = {}

    def emit(name, blob):
        if args.verify:
            if (OUT / name).read_bytes() != blob:
                raise ValueError("mismatch " + name)
        else:
            (OUT / name).write_bytes(blob)
        outputs[name] = hash_bytes(blob)

    meta = E09 / "results/full/run.json"
    hashes = json.loads(meta.read_bytes())["source_csv_sha256"]
    files = [HERE / "README.md", HERE / "run.py", meta, E09 / "run.py"] + [
        ROOT / "fleetcal" / s
        for s in ("_river_score.py", "river_score.py", "river_flag.py", "readiness.py", "__init__.py")
    ]
    summary = {
        "csv": hashes,
        "inputs": {f.relative_to(ROOT).as_posix(): hash_bytes(f.read_bytes()) for f in files},
        "quota": str(Q),
        "versions": [np.__version__, pd.__version__, river.__version__],
        "sites": {},
    }
    with ZipFile(E09 / "input/field.zip") as source:
        for j, (site, cfg) in enumerate(old["SITES"].items()):
            frames = {}
            for key in ("normal", "fault"):
                name = cfg[key]
                frames[key], sha = old["load"](source, name)
                if sha != hashes[name]:
                    raise ValueError("different source")
            norm = frames["normal"]
            profile = old["Profile"](old["take"](norm, cfg["fit"]), "outdoor")
            bank = old["take"](norm, cfg["bank"])
            refs = {}
            for k, channel in enumerate(old["CHANNELS"]):
                ref, example = reference(profile.errors(bank) / profile.scale, j, k)
                refs[channel] = {**ref, "start": str(bank.index[ref["offset"]])}
                emit(f"{site}-{channel}.jsonl", example)
            result = {"reference": refs, "series": {}}
            summary["sites"][site] = result
            for seed in [28101, 28102]:
                stats = {}
                result["series"][str(seed)] = stats
                for phase in ("normal", "fault"):
                    frame = old["take"](frames[phase], cfg["test" if phase == "normal" else "fault_dates"])
                    x = (profile.errors(frame) / profile.scale).reshape(-1, 144, 2)
                    logs = []
                    days = [day(site, j, phase, i, frame.index[144 * i], a, seed, refs, logs) for i, a in enumerate(x)]
                    stats[phase] = aggregate(days)
                    for key, rows in (("flags", logs), ("days", days)):
                        emit(f"{site}-{seed}-{phase}-{key}.jsonl", b"".join(map(encoded, rows)))
                    print(site, seed, phase, stats[phase]["complete"], stats[phase]["days"], flush=True)
                n, f = stats["normal"]["days"], stats["fault"]["days"]
                stats["verdict"] = (
                    "undefined"
                    if not n["native"] or not f["native"]
                    else "pass"
                    if (n["e277"] < n["native"] and f["e277"] == f["native"])
                    else "fail"
                )
    summary["outputs"] = dict(outputs)
    emit("summary.json", (json.dumps(summary, indent=2, sort_keys=True, allow_nan=False) + "\n").encode())
    print("verified" if args.verify else "written", len(outputs), outputs["summary.json"])


if __name__ == "__main__":
    main()
