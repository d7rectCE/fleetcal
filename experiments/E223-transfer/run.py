"""One locked transfer run. Human annotations never reach the prediction loop."""

import argparse
import hashlib
import json
import sys
from collections import Counter
from dataclasses import asdict
from pathlib import Path

import numpy as np
import pronto
import sources
import wells
from signals import classifier, numeric

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
OUT = HERE / "results"
sys.path.insert(0, str(CODE))
from fleetcal.recurrent import RecurrentMonitor

PROTOCOL = json.loads((HERE / "protocol.json").read_bytes())
# predeclared number of independent address slots (no assumption of statistical independence),
# raw samples per forecast, deadline in source samples
SPECS = {
    "tcpd": (27, 1, 5),
    "has": (125, 5, 250),
    "pronto": (4, 1, 120),
    "wells": (30, 10, 600),
    "insects": (5, 1, 1000),
    "damadics": (75, 10, 600),
}
MODES = ("standalone", "PH24")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def batches(family):
    if family == "tcpd":
        return sources.tcpd()
    if family == "has":
        return sources.has()
    if family == "pronto":
        return pronto.load(sources.ROOT / "drift-industrial")
    if family == "wells":
        return wells.load(sources.ROOT / "drift-3w")
    if family == "insects":
        return sources.insects(PROTOCOL["anchors"])
    import damadics

    return damadics.load(sources.ROOT / "drift-industrial")


def monitor(key, k, horizon, ph):
    # No state crosses addresses. Keep all K slots, even for empty streams.
    return RecurrentMonitor(
        [key] + [f"_peer{i}" for i in range(1, k)],
        horizon=horizon,
        stride=6,
        alpha=0.05,
        mode="flags" if ph else "standalone",
        followup=24 if ph else 0,
        detectors=("ph",) if ph else (),
        delta=0.025,
        rule="fixed90",
        first_mass=0.5,
        recovery=18,
    )


def replay(key, k, clock, pair, horizon, ph):
    mon = monitor(key, k, horizon, ph)
    records = []
    for i, ((loss, control), t) in enumerate(zip(pair, clock, strict=True), 1):
        r = mon.update(key, float(loss), float(control), tick=i)
        if r.alert or r.flags or r.recovered:
            records.append({**asdict(r), "index": int(t), "loss": float(loss), "control": float(control)})
    return records


def measure(clock, n, marks, events, width, ends=None):
    """Match at most one issue per disjoint evaluation window, including misses."""
    slots = np.array([r["tick"] - 1 for r in events if r["alert"]], int)
    issued = clock[slots]
    if len(issued):
        gaps = np.diff(np.r_[slots, slots[0] + len(clock)])
    labels = []
    for j, (start, kind) in enumerate(marks):
        following = marks[j + 1][0] if j + 1 < len(marks) else n
        stop = min(start + width, following, n)
        if ends is not None and ends[str(start)] is not None:
            stop = min(stop, ends[str(start)])
        assert 0 <= start < stop <= n
        a, b = clock.searchsorted([start, stop])
        times = issued[(issued >= start) & (issued < stop)]
        # For a window of L eligible ticks each cyclic gap contributes
        # min(gap,L) rotations hitting the window. All positions are equiprobable.
        chance = float(np.minimum(gaps, b - a).sum() / len(clock)) if len(issued) else 0.0
        labels.append(
            {
                "index": start,
                "end_exclusive": stop,
                "kind": kind,
                "opportunities": int(b - a),
                "hits": len(times),
                "delay": int(times[0] - start) if len(times) else None,
                "rotation": chance,
            }
        )
    return labels


def totals(rows, mode):
    labels = [m for row in rows for m in row[mode]["windows"]]
    issues = sum(row[mode]["releases"] for row in rows)
    hit = [m for m in labels if m["hits"]]
    chance = sum(m["rotation"] for m in labels)
    recall = len(hit) / len(labels) if labels else None
    precision = len(hit) / issues if issues else None
    return {
        "streams": len(rows),
        "observations": sum(d["n"] for d in rows),
        "scored": sum(d["scored"] for d in rows),
        "flags": sum(row[mode]["flags"] for row in rows),
        "marks": len(labels),
        "no_opportunity": sum(not m["opportunities"] for m in labels),
        "hits": len(hit),
        "releases": issues,
        "unmatched": issues - len(hit),
        "repeated_inside": sum(m["hits"] - 1 for m in hit),
        "rotation_hits": chance,
        "fraction_of_marks": recall,
        "matched_per_release": precision,
        "median_hit_lag_samples": float(np.median([m["delay"] for m in hit])) if hit else None,
        "by_kind": {
            kind: {"hits": sum(m["kind"] == kind for m in hit), "marks": count}
            for kind, count in sorted(Counter(m["kind"] for m in labels).items())
        },
        "screen_pass": bool(len(labels) >= 5 and recall >= 0.5 and issues and precision >= 0.5 and len(hit) > chance),
    }


def pilot():
    # A future outlier cannot change any score before its time of receipt.
    x = np.arange(360, dtype=float).reshape(-1, 1) % 7
    a, b, _, _ = numeric(x, 1)
    x[277:] = 500
    c, d, _, _ = numeric(x, 1)
    assert np.array_equal(a, c) and np.array_equal(b[a < 277], d[c < 277])
    assert np.allclose(b[0, 0], b[0, 1])
    raw = np.r_[np.zeros(80), np.ones(70), np.zeros(50), np.ones(80)]
    series = np.column_stack([raw, np.zeros(len(raw))])
    clock = np.arange(len(raw))
    result = replay("demo", 6, clock, series, len(raw), False)
    assert sum(r["alert"] for r in result) == 2
    for length in (1, 7, 23):
        ticks = np.arange(39)
        demo = [{"tick": t + 1, "alert": True} for t in (0, 10, 11, 38)]
        m = measure(ticks, 39, [(5, "a")], demo, length)[0]
        brute = sum(
            any(5 <= ((r["tick"] - 1 + shift) % len(ticks)) < 5 + length for r in demo) for shift in ticks
        ) / len(ticks)
        assert abs(m["rotation"] - brute) < 1.0e-12
    assert sources.consensus({"a": [10, 11], "b": [10], "c": []}) == []
    assert sources.consensus({"a": [10], "b": [11], "c": [12]}) == [11]
    toy = np.random.default_rng(223).normal(size=(2310, 34))
    toy[:, -1] = 2
    assert not classifier(toy)[1].any()
    print(json.dumps({"pilot": "passed"}), flush=True)


def save(path, data, verify):
    raw = (json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode()
    if verify or path.exists():
        if path.read_bytes() != raw:
            raise ValueError(f"{path.name} changed")
    else:
        with path.open("xb") as f:
            f.write(raw)


def calculate(family, verify):
    k, block, width = SPECS[family]
    out = []
    for name, x, marks, meta in batches(family):
        clock, losses, horizon, forecast = classifier(x) if family == "insects" else numeric(x, block)
        assert np.isfinite(losses).all() and (np.diff(clock) > 0).all()
        row = {
            "name": name,
            "n": len(x),
            "scored": len(clock),
            "horizon": horizon,
            "forecast": forecast,
            "meta": meta,
            "pair_sha256": hashlib.sha256(clock.astype("<i8").tobytes() + losses.astype("<f8").tobytes()).hexdigest(),
            "mean_losses": losses.mean(axis=0).tolist() if len(losses) else None,
        }
        # Never pass metadata or break locations to either monitor.
        for mode in MODES:
            records = replay(name, k, clock, losses, horizon, mode == "PH24")
            windows = measure(clock, len(x), marks, records, width, meta["ends"] if family == "damadics" else None)
            row[mode] = {
                "flags": sum(bool(r["flags"]) for r in records),
                "releases": sum(r["alert"] for r in records),
                "events": records,
                "windows": windows,
            }
        out.append(row)
    assert len(out) == k == len({d["name"] for d in out})
    stats = {m: totals(out, m) for m in MODES}
    if family == "damadics":
        for m in MODES:
            stats[m]["within_60s"] = sum(w["hits"] > 0 and w["delay"] < 60 for d in out for w in d[m]["windows"])
    paths = [
        Path(__file__),
        HERE / "protocol.json",
        HERE / "signals.py",
        HERE / "sources.py",
        *(CODE / "fleetcal" / (x + ".py") for x in ("episodes", "recurrent", "live", "risk", "paired")),
    ]
    if family in ("damadics", "wells", "pronto"):
        paths.extend([HERE / f"{family}.py", HERE / f"{family}_fetch.py"])
    if family == "damadics":
        paths.append(HERE / "damadics-protocol.json")
    data = {
        "family": family,
        "budget": 0.05,
        "width": width,
        "sources": {p.relative_to(CODE).as_posix(): sha(p) for p in paths},
        "input_files": {
            p.name: h
            for p, (_, h) in sources.FILES.items()
            if (family == "insects" and p.parent == sources.USP)
            or (family == "has" and p.name.startswith("has"))
            or (family == "tcpd" and p.name.startswith("TCPD"))
        },
        "stats": stats,
        "streams": out,
    }
    save(OUT / f"{family}.json", data, verify)
    print(
        json.dumps(
            {
                "source": family,
                "verified": verify,
                **{m: {key: v for key, v in row.items() if key != "by_kind"} for m, row in stats.items()},
            }
        ),
        flush=True,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--family", choices=SPECS)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    pilot()
    if args.pilot:
        return
    sources.check()
    OUT.mkdir(exist_ok=True)
    for name in [args.family] if args.family else SPECS:
        calculate(name, args.verify)


if __name__ == "__main__":
    main()
