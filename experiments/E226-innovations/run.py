"""One fixed E226 replay. Use E225 loaders and locked marker matching verbatim."""

import argparse
import importlib.util
import json
import sys
import warnings
from dataclasses import asdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "E225-local"
OUT = HERE / "results"
spec = importlib.util.spec_from_file_location("locked_e225", OLD / "run.py")
local = importlib.util.module_from_spec(spec)
spec.loader.exec_module(local)
base = local.base
prev = local.prev
sys.path.insert(0, str(local.CODE))
from fleetcal.innovations import InnovationMonitor, _grid, _times
from fleetcal.local import _Policy, _schedule


def augment(x, block, data, cols):
    """Append within-block movement only if >=2 valid measurements exist."""
    blocks = len(x) // block
    values = x[: blocks * block].reshape(blocks, block, -1)[-len(data) :, :, cols]
    values = np.where(np.isfinite(values), values, np.nan)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="All-NaN slice encountered", category=RuntimeWarning)
        spread = np.nanmax(values, axis=1) - np.nanmin(values, axis=1)
    spread[np.isfinite(values).sum(axis=1) < 2] = np.nan
    assert spread.shape == data.shape
    return np.column_stack((data, spread))


def replay(x, k, flags, full, check=False):
    plan = _schedule(*x.shape)
    tables = [_grid(x, j, c) for j, (_, c) in enumerate(plan)]
    states = [_Policy(k, "standalone", 0), _Policy(k, "flags", 24)]
    if check:
        monitors = [
            InnovationMonitor(horizon=len(x), channels=x.shape[1], fleet_size=k, mode=p.mode, followup=p.followup)
            for p in states
        ]
    logs = {"robust": [], "PH24": []}
    present = np.isfinite(x).any(axis=1)
    fact = 0
    for t, (observed, flag) in enumerate(zip(present, flags, strict=True), 1):
        fact += int(observed)
        available = []
        if t % 4 == 0:
            for j, (w, c) in enumerate(plan):
                if t >= 2 * w and t % (w // 4) == 0:
                    available.append((w, c, tables[j][(t - 2 * w) // (w // 4)]))
        for j, mode in enumerate(logs):
            use_flag = bool(j and flag)
            row = states[j].step(t, use_flag, available, bool(observed))
            if check:
                v = [float(a) if np.isfinite(a) else None for a in x[t - 1]]
                assert monitors[j].update(v, tick=t, flag=use_flag) == row
            if row.flag or row.alert:
                assert observed
                logs[mode].append(
                    {
                        **asdict(row),
                        "fact": fact,
                        "index": int(full[t - 1]),
                        "split_index": int(full[row.split - 1]) if row.split else None,
                        "end_index": int(full[row.end - 1]) if row.end else None,
                    }
                )
    return full[present], logs


def matched(clock, events, width, n, marks, ends, reference):
    decisions = [{"tick": r["fact"], "alert": r["alert"]} for r in events]
    windows = base.measure(clock, n, marks, decisions, width, ends)
    assert local.restore(windows) == local.restore(reference)
    issues = [e for e in events if e["alert"]]
    for w in windows:
        if w["hits"]:
            hit = next(e for e in issues if e["index"] == w["index"] + w["delay"])
            w["split_before"] = hit["split_index"] < w["index"]
            w["test_before"] = hit["end_index"] < w["index"]
    return {"flags": sum(e["flag"] for e in events), "releases": len(issues), "events": events, "windows": windows}


def stats(rows, mode):
    d = base.totals(rows, mode)
    hits = [w for row in rows for w in row[mode]["windows"] if w["hits"]]
    d["test_before_mark"] = sum(w["test_before"] for w in hits)
    d["split_before_mark"] = sum(w["split_before"] for w in hits)
    d["split_inside"] = d["hits"] - d["split_before_mark"]
    return d


def calculate(family, verify):
    old, _, _ = local.parent(family)
    previous = OLD / "results" / (family + ".json")
    archived = json.loads(previous.read_bytes())
    for name, sha in archived["inputs"].items():
        assert base.sha(local.CODE / name) == sha
    paths = [previous, HERE / "protocol.json", HERE / "run.py", local.CODE / "fleetcal/innovations.py"]
    sources = {p.relative_to(local.CODE).as_posix(): base.sha(p) for p in paths}
    k, block, width = base.SPECS[prev.EXTRA.get(family, family)]
    prior = {d["name"]: d for d in archived["streams"]}
    rows = []
    for name, x, marks, meta in prev.load(family):
        data, full, flags, cols, pair_sha = local.features(x, block, family == "insects")
        before = prior[name]
        assert pair_sha == before["old_pair_sha256"]
        assert local.hashlib.sha256(data.astype("<f8").tobytes()).hexdigest() == before["signal_sha256"]
        row = {
            field: before[field] for field in ("name", "n", "scored", "horizon", "columns", "first_block_end", "block")
        }
        variants = {"": data}
        if block > 1:
            variants["movement_"] = augment(x, block, data, cols)
        for prefix, version in variants.items():
            clock, logs = replay(version, k, flags, full)
            assert len(clock) == before["scored"]
            for mode, events in logs.items():
                ends = meta["ends"] if family == "damadics" else None
                row[prefix + mode] = matched(clock, events, width, len(x), marks, ends, before["joint"]["windows"])
                if mode == "PH24":
                    assert [e["tick"] for e in events if e["flag"]] == [
                        e["tick"] for e in before["PH24"]["events"] if e["flag"]
                    ]
        rows.append(row)
    assert list(prior) == [r["name"] for r in rows] and k == old["address_budget_count"]
    modes = ["robust", "PH24"] + (["movement_robust", "movement_PH24"] if block > 1 else [])
    result = {m: stats(rows, m) for m in modes}
    document = {
        "family": family,
        "inputs": sources,
        "slots": k,
        "missing": k - len(rows),
        "stats": result,
        "streams": rows,
    }
    if family == "wells_extra":
        dup = json.loads((prev.HERE / "overlap.json").read_bytes())["duplicates"]
        unique = [r for r in rows if r["name"] not in dup]
        assert len(unique) == 24
        document["no_timestamp_overlap"] = {m: stats(unique, m) for m in modes}
    assert sources == {p.relative_to(local.CODE).as_posix(): base.sha(p) for p in paths}
    base.save(OUT / (family + ".json"), document, verify)
    print(
        json.dumps(
            {
                "family": family,
                "verified": verify,
                **{
                    m: [r[key] for key in ("hits", "marks", "releases", "rotation_hits", "split_inside", "screen_pass")]
                    for m, r in result.items()
                },
            }
        ),
        flush=True,
    )


def pilot():
    x = np.arange(60, dtype=float).reshape(20, 3)
    x[10:14, 2] = np.nan
    updated = augment(x, 5, np.ones((2, 2)), [0, 2])
    np.testing.assert_array_equal(updated[:, 2:], [[12, np.nan], [12, 12]])
    rng = np.random.default_rng(226)
    cases = [np.repeat([0.0, 1.0, 0.0], 64)[:, None], rng.normal(size=(1060, 3)), rng.standard_t(3, size=(720, 1))]
    cases[1][61] = np.nan
    cases[1][512:820, 1] *= 100
    cases[1][517:540, 2] = np.nan
    cases[2][256:512] *= 100
    for data in cases:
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
        for mode in logs:
            assert [e for e in logs[mode] if e["tick"] <= short] == [e for e in other[mode] if e["tick"] <= short]
        if data.shape[1] == 1:
            batch = _times(data.T, 2, True)[0]
            assert batch[batch > 0].tolist() == [e["tick"] for e in logs["robust"]]
    print(json.dumps({"pilot": "ok", "cases": len(cases)}), flush=True)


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
