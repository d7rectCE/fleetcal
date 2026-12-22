"""One prespecified model replacement trial across all E223 sources and two unused splits."""

import argparse
import importlib.util
import json
import sys
from dataclasses import asdict
from pathlib import Path

import numpy as np
from models import Marginal, Supervised, public_records

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "E223-transfer"
OUT = HERE / "results"
sys.path.insert(0, str(OLD))
spec = importlib.util.spec_from_file_location("locked_e223", OLD / "run.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
EXTRA = {"wells_extra": "wells", "has_public": "has"}
NAMES = [*EXTRA, *base.SPECS]


def load(family):
    if family == "has_public":
        return public_records(base.sources.CP / "has2023_master.csv.zip")
    if family == "wells_extra":
        return base.wells.load(base.sources.ROOT / "drift-3w-extra")
    return base.batches(family)


def execute(name, k, model, ph, refresh):
    mon = base.monitor(name, k, model.horizon, ph)
    records = []
    signals = model.stream()
    losses = np.empty((len(model.clock), 2))
    promote = None
    for i, t in enumerate(model.clock, 1):
        loss, control = signals.send(promote)
        losses[i - 1] = loss, control
        r = mon.update(name, loss, control, tick=i)
        promote = refresh and r.alert
        if r.alert or r.flags or r.recovered:
            records.append({**asdict(r), "index": int(t), "loss": loss, "control": control})
    return records, losses


def first(events):
    return next((e["tick"] for e in events if e["alert"]), None)


def summary(model, marks, n, data, ends):
    events, losses = data
    windows = base.measure(model.clock, n, marks, events, width=model.width, ends=ends)
    return {
        "events": events,
        "windows": windows,
        "flags": sum(bool(r["flags"]) for r in events),
        "releases": sum(r["alert"] for r in events),
        "mean_losses": losses.mean(axis=0).tolist() if len(losses) else None,
    }


def locked(windows, events):
    # State immediately before the first raw sample in a labelled window.
    states = [(e["index"], e["alert"]) for e in events if e["alert"] or e["recovered"]]
    return sum(next((blocked for t, blocked in reversed(states) if t < w["index"]), False) for w in windows)


def stats(rows, mode):
    d = base.totals(rows, mode)
    d["blocked_at_mark"] = sum(locked(r[mode]["windows"], r[mode]["events"]) for r in rows)
    d["within_60_samples"] = sum(w["delay"] is not None and w["delay"] < 60 for r in rows for w in r[mode]["windows"])
    return d


def calculate(family, verify):
    source = EXTRA.get(family, family)
    k, block, width = base.SPECS[source]
    initial = OLD / "results" / (source + ".json")
    orig = json.loads(initial.read_bytes())
    for path, digest in orig["sources"].items():
        assert base.sha(base.CODE / path) == digest
    prior = {r["name"]: r for r in orig["streams"]}
    records = []
    for name, x, marks, meta in load(family):
        model = Supervised(x) if family == "insects" else Marginal(x, block)
        model.width = width
        row = {"name": name, "n": len(x), "horizon": model.horizon, "scored": len(model.clock), "meta": meta}
        ends = meta["ends"] if source == "damadics" else None
        if family in EXTRA:
            assert name not in prior
            clock, pair, horizon, _ = base.numeric(x, block)
            assert horizon == model.horizon and np.array_equal(clock, model.clock)
        else:
            assert prior[name]["horizon"] == model.horizon and prior[name]["scored"] == len(model.clock)
        for mode in base.MODES:
            ph = mode == "PH24"
            if family in EXTRA:
                old_events = base.replay(name, k, clock, pair, horizon, ph)
                row["original_" + mode] = summary(model, marks, len(x), (old_events, pair), ends)
            else:
                old_events = prior[name][mode]["events"]
            outcome = execute(name, k, model, ph, True)
            events, losses = outcome
            assert first(old_events) == first(events)
            if family in EXTRA:
                stop = first(events) or len(pair)
                np.testing.assert_array_equal(pair[:stop], losses[:stop])
            row[mode] = summary(model, marks, len(x), outcome, ends)
        records.append(row)
    expected = 28 if family == "wells_extra" else k
    assert len(records) == expected == len({r["name"] for r in records})
    result = {mode: stats(records, mode) for mode in base.MODES}
    for mode in base.MODES:
        result["original_" + mode] = (
            stats(records, "original_" + mode) if family in EXTRA else stats(orig["streams"], mode)
        )
    files = [Path(__file__), HERE / "protocol.json", HERE / "models.py", initial]
    if family == "wells_extra":
        files.extend([HERE / "fetch.py", HERE / "overlap.json"])
    output = {
        "source": family,
        "previously_evaluated": family not in EXTRA,
        "address_budget_count": k,
        "missing_slots": k - len(records),
        "input_hashes": {f.relative_to(base.CODE).as_posix(): base.sha(f) for f in files},
        "stats": result,
        "streams": records,
    }
    if family == "wells_extra":
        overlap = json.loads((HERE / "overlap.json").read_bytes())["duplicates"]
        unique = [r for r in records if r["name"] not in overlap]
        assert len(unique) == 24
        output["no_timestamp_overlap"] = {mode: stats(unique, mode) for mode in result}
    base.save(OUT / (family + ".json"), output, verify)
    print(
        json.dumps(
            {
                "family": family,
                "verified": verify,
                **{
                    mode: [
                        r[key]
                        for key in ("hits", "marks", "releases", "blocked_at_mark", "rotation_hits", "screen_pass")
                    ]
                    for mode, r in result.items()
                },
            }
        ),
        flush=True,
    )


def pilot():
    x = np.arange(1024, dtype=float).reshape(-1, 1) % 7
    x[250:800] = 100.0
    x[450:489] = np.nan
    rng = np.random.default_rng(224)
    z = rng.normal(size=(2400, 34))
    z[:, -1] = rng.choice([2, 3, 4, 5, 11, 12], len(z))
    for model, raw in ((Marginal(x, 1), base.numeric(x, 1)), (Supervised(z), base.classifier(z))):
        assert np.array_equal(model.clock, raw[0])
        events, unchanged = execute("pilot", 2, model, False, False)
        np.testing.assert_array_equal(unchanged, raw[1])
        new, updated = execute("pilot", 2, model, False, True)
        assert first(events) == first(new)
        if isinstance(model, Marginal):
            t = first(events)
            assert t and np.array_equal(updated[:t], unchanged[:t]) and updated[t, 0] == updated[t, 1]
    print(json.dumps({"pilot": "passed"}), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--family", nargs="+", choices=NAMES)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    pilot()
    if args.pilot:
        return
    base.sources.check()
    OUT.mkdir(exist_ok=True)
    for family in args.family or NAMES:
        calculate(family, args.verify)


if __name__ == "__main__":
    main()
