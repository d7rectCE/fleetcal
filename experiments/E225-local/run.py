"""Locked replay of E225. JSON only. No detector sees event timestamps or labels."""

import argparse
import hashlib
import importlib.util
import json
import sys
import warnings
from dataclasses import asdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
OUT = HERE / "results"
PREV = HERE.parent / "E224-refresh"
MANIFEST = PREV / "results" / "summary.json"
sys.path[:0] = [str(CODE), str(PREV)]
spec = importlib.util.spec_from_file_location("locked_e224", PREV / "run.py")
prev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
base = prev.base
from fleetcal.live import _make
from fleetcal.local import LocalMonitor, _count_batch, _grid, _Policy, _schedule

POLICIES = ("joint", "rank", "ar", "PH24")


def parent(family):
    protocol = json.loads((HERE / "protocol.json").read_bytes())
    if base.sha(MANIFEST) != protocol["fixed_manifest"].split()[-1]:
        raise ValueError("the E224 record has changed")
    path = PREV / "results" / (family + ".json")
    if base.sha(path) != json.loads(MANIFEST.read_bytes())["sources"][family]["artifact_sha256"]:
        raise ValueError("unrecognized E224 family")
    old = json.loads(path.read_bytes())
    source = prev.EXTRA.get(family, family)
    first = json.loads((prev.OLD / "results" / (source + ".json")).read_bytes())
    for name, digest in {**old["input_hashes"], **first["sources"]}.items():
        if base.sha(CODE / name) != digest:
            raise ValueError(f"{name} changed")
    paths = [path, MANIFEST, HERE / "run.py", HERE / "protocol.json", CODE / "fleetcal" / "local.py"]
    return old, first, {p.relative_to(CODE).as_posix(): base.sha(p) for p in paths}


def features(x, block, supervised):
    if supervised:
        clock, pair, horizon, meta = base.classifier(x)
        data = np.column_stack((x[clock, :-1], pair[:, 0]))
        cols = list(range(x.shape[1] - 1)) + ["fixed_half_brier"]
    else:
        clock, pair, horizon, meta = base.numeric(x, block)
        cols = meta["columns"]
        data = np.where(np.isfinite(x), x, np.nan)
        if block > 1:
            n = len(data) // block
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore", message="All-NaN slice encountered", category=RuntimeWarning)
                data = np.nanmedian(data[: n * block].reshape(n, block, -1), axis=1)
        data = data[meta["warmup"] :, cols]
    full = (np.arange(horizon) + meta["warmup"] + 1) * block - 1
    present = np.isfinite(data).any(axis=1)
    np.testing.assert_array_equal(full[present], clock)
    assert len(data) == horizon
    ph = _make("ph")
    flags = np.zeros(horizon, dtype=bool)
    for i, loss in zip(np.flatnonzero(present), pair[:, 0], strict=True):
        ph.update(float(loss))
        flags[i] = ph.drift_detected
    digest = hashlib.sha256(clock.astype("<i8").tobytes() + pair.astype("<f8").tobytes()).hexdigest()
    return np.ascontiguousarray(data), full, flags, cols, digest


def replay(x, k, flags, full, check=False):
    plan = _schedule(*x.shape)
    tables = [_grid(x, j) for j in range(len(plan))]
    states = [_Policy(k, "standalone", 0) for _ in range(3)] + [_Policy(k, "flags", 24)]
    if check:
        monitors = {
            0: LocalMonitor(horizon=len(x), channels=x.shape[1], fleet_size=k),
            3: LocalMonitor(horizon=len(x), channels=x.shape[1], fleet_size=k, mode="flags", followup=24),
        }
    logs = {p: [] for p in POLICIES}
    present = np.isfinite(x).any(axis=1)
    fact = 0
    for t, (observed, flag) in enumerate(zip(present, flags, strict=True), 1):
        fact += int(observed)
        available = []
        if t % 4 == 0:
            for j, (w, c) in enumerate(plan):
                if t >= 2 * w and t % (w // 4) == 0:
                    available.append((w, c, tables[j][(t - 2 * w) // (w // 4)]))
        for j, mode in enumerate(POLICIES):
            gated = j == 3
            row = states[j].step(
                t, bool(flag) and gated, ((w, c, z[0 if gated else j]) for w, c, z in available), bool(observed)
            )
            if check and j in monitors:
                v = [float(a) if np.isfinite(a) else None for a in x[t - 1]]
                assert monitors[j].update(v, tick=t, flag=bool(flag) and gated) == row
            if row.flag or row.alert:
                assert observed
                logs[mode].append(
                    {
                        **asdict(row),
                        "fact": fact,
                        "index": int(full[t - 1]),
                        "split_index": int(full[row.split - 1]) if row.split else None,
                    }
                )
    return full[present], logs


def restore(rows):
    # Check every mark and opportunity against E224, not just totals.
    return [[w[key] for key in ("index", "end_exclusive", "kind", "opportunities")] for w in rows]


def calculate(family, verify):
    old, first, sources = parent(family)
    k, block, width = base.SPECS[prev.EXTRA.get(family, family)]
    prior = {d["name"]: d for d in old["streams"]}
    frozen = {d["name"]: d for d in first["streams"]}
    rows = []
    for name, x, marks, meta in prev.load(family):
        data, full, flags, columns, pair_sha = features(x, block, family == "insects")
        if family not in prev.EXTRA:
            assert pair_sha == frozen[name]["pair_sha256"]
        before = prior[name]
        assert meta == before["meta"] and len(full) == before["horizon"] and len(x) == before["n"]
        clock, logs = replay(data, k, flags, full)
        assert len(clock) == before["scored"]
        entry = {
            "name": name,
            "n": len(x),
            "scored": len(clock),
            "horizon": len(data),
            "columns": columns,
            "first_block_end": int(full[0]),
            "block": block,
            "signal_sha256": hashlib.sha256(data.astype("<f8").tobytes()).hexdigest(),
            "old_pair_sha256": pair_sha,
        }
        for policy, events in logs.items():
            decisions = [{"tick": r["fact"], "alert": r["alert"]} for r in events]
            ends = meta["ends"] if family == "damadics" else None
            windows = base.measure(clock, len(x), marks, decisions, width, ends)
            assert restore(windows) == restore(before["standalone"]["windows"])
            assert sum(e["flag"] for e in events) == (int(flags.sum()) if policy == "PH24" else 0)
            entry[policy] = {
                "flags": sum(e["flag"] for e in events),
                "releases": sum(e["alert"] for e in events),
                "events": events,
                "windows": windows,
            }
        rows.append(entry)
    assert list(prior) == [r["name"] for r in rows] and k == old["address_budget_count"]
    stats = {m: base.totals(rows, m) for m in POLICIES}
    document = {
        "family": family,
        "inputs": sources,
        "slots": k,
        "missing": k - len(rows),
        "stats": stats,
        "streams": rows,
    }
    if family == "wells_extra":
        dup = json.loads((PREV / "overlap.json").read_bytes())["duplicates"]
        unique = [r for r in rows if r["name"] not in dup]
        assert len(unique) == 24
        document["no_timestamp_overlap"] = {m: base.totals(unique, m) for m in POLICIES}
    assert parent(family)[2] == sources
    base.save(OUT / (family + ".json"), document, verify)
    print(
        json.dumps(
            {
                "family": family,
                "verified": verify,
                **{
                    m: [r[key] for key in ("hits", "marks", "releases", "rotation_hits", "screen_pass")]
                    for m, r in stats.items()
                },
            }
        ),
        flush=True,
    )


def pilot():
    rng = np.random.default_rng(225)
    cases = [
        np.repeat([0.0, 1.0, 0.0], 64)[:, None],
        rng.normal(size=(1060, 3)),
        np.cumsum(rng.normal(size=720))[:, None],
    ]
    cases[1][61] = np.nan
    cases[1][512:820, 1] *= 100
    cases[1][517:540, 2] = np.nan
    for index, data in enumerate(cases):
        t = np.arange(len(data))
        flags = (t % 9 == 0) & np.isfinite(data).any(axis=1)
        _, logs = replay(data, 2, flags, t, check=True)
        for events in logs.values():
            last = 0
            for event in events:
                if event["alert"]:
                    assert event["start"] > last
                    last = event["tick"]
        short = len(data) // 2
        y = data.copy()
        y[short:] = rng.normal(size=y[short:].shape)
        _, other = replay(y, 2, flags, t)
        for mode in POLICIES:
            assert [e for e in logs[mode] if e["tick"] <= short] == [e for e in other[mode] if e["tick"] <= short]
        if data.shape[1] == 1:
            assert _count_batch(data.T, 2)[0] == len(logs["joint"])
        if index == 0:
            assert len(logs["joint"]) == 2
    print(json.dumps({"pilot": "ok", "policies": POLICIES, "cases": len(cases)}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family", nargs="+", choices=prev.NAMES)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    pilot()
    if not args.pilot:
        base.sources.check()
        OUT.mkdir(exist_ok=True)
        for family in args.family or prev.NAMES:
            calculate(family, args.verify)
