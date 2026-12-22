"""Supplementary E268 replay with one independent stream per address and period."""

import argparse
import hashlib
import json

import numpy as np
from run import CODE, HERE, OUT, PREV, SEEDS, data, evaluate, old, samples, save, sha

from fleetcal.error_transform import ErrorTransform
from fleetcal.prepare_small import prepare


def pilot():
    for length in (750, 820, 1050):
        rng = np.random.default_rng([2681111, 0])
        x = rng.integers(0, 2, length)
        ext = np.zeros(length)
        fit = ErrorTransform.fit(x[:100], ext[:100])

        def encode(n, model=fit, bits=x, external=ext):
            return model.transform(bits[:n], external[:n], np.random.default_rng([2681111, 1]).random(n))

        assert np.array_equal(encode(500), encode(length)[:500])


def check_api(seed, x, external, frames, log, names):
    blocks = []
    groups = [names[i : i + 20] for i in range(0, 100, 20)]
    for j in range(12):
        part = frames[100 * j : 100 * j + 100]
        last = int(max(item[3][-1] for item in part)) + 1
        panel = {
            "target": {k: x[i, :last].tolist() for i, k in enumerate(names)},
            "external": {f"external_{i}": row[:last].tolist() for i, row in enumerate(external)},
            "groups": groups,
            "train_end": 6 * 2160,
            "control_start": (11 + j) * 2160,
        }
        r = prepare(panel, seed * 100 + j + 11, 12)
        assert all(t == 720 for t in r["counts"].values())
        histories = r["plan"]["histories"]
        for event in r["facts"]:
            histories[event["address"]].append(event["error"])
        blocks.append(np.array([histories[k] for k in names], np.uint8))
    matrix = np.concatenate(blocks)
    assert matrix.shape == (1200, 1440)
    assert hashlib.sha256(matrix.tobytes()).hexdigest() == log["original"]["sha256"]


def run(verify):
    pilot()
    inputs = data()
    x, ext, _, frames, shifted, _ = inputs
    errors, _ = old.src.data()
    names = list(errors)[:100]
    grid = old.pd.date_range("2021-01-15", periods=x.shape[1], freq="10min")
    external = np.stack([row.reindex(grid, fill_value=-1).to_numpy() for row in list(errors.values())[100:]])
    base = json.loads((PREV / "results/rows.json").read_bytes())
    summary = []
    for seed in SEEDS:
        audit, flip, _, u = samples(seed, x, ext, frames, shifted)
        draws = []
        for h, (i, start, first, ctl) in enumerate(frames):
            address = sorted(names).index(names[i])
            rng = np.random.default_rng([seed * 100 + 11 + h // 100, address])
            draws.append(np.pad(rng.random(ctl[-1] + 1 - start), (start - first, 0)))
        result, log = evaluate("full", seed, inputs, (audit, flip, draws, u), base)
        check_api(seed, x, external, frames, log, names)
        original = json.loads((OUT / f"full-{seed}.json").read_bytes())
        assert result["audit"] == original["result"]["audit"]
        for k in result["archive"]:
            assert original["log"][k]["before"] == log[k]["before"]
        save(f"stream-{seed}.json", {"result": result, "log": log}, verify)
        summary.append(result)
        print(
            seed,
            result["substitution"]["timely"],
            [(k, r["alerts"], r["new"]) for k, r in result["archive"].items()],
            flush=True,
        )
    files = [
        HERE / "streams.py",
        HERE / "streams.md",
        OUT / "manifest.json",
        CODE / "fleetcal/prepare_small.py",
        CODE / "fleetcal/audit_small.py",
        *[OUT / f"stream-{s}.json" for s in SEEDS],
    ]
    save(
        "streams.json",
        {
            "api_rows_matched": 2400,
            "series": summary,
            "sha256": {f.relative_to(CODE).as_posix(): sha(f) for f in files},
        },
        verify,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--verify", action="store_true")
    run(p.parse_args().verify)
