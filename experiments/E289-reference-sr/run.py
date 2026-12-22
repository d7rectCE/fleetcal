"""E289 independent calibration and two fixed cohorts. Never overwrite raw shards."""

import argparse
import hashlib
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from model import NAMES, SAFE, data, evaluate

ROOT = Path(__file__).resolve().parent
SIZES = {"A": 20000, "B": 5000, "C": 5000, "hetero": 5000, "AQ": 8000, "BQ": 8000}
SEEDS = (28911, 28912)


def shard(job):
    out, seed, case, num, tuned, equal = job
    h = hashlib.sha256()
    chunks = []
    for block in range(num * 10, num * 10 + 10):
        x, onset, u = data(seed, case, block)
        for arr in (x, onset, u):
            h.update(arr.tobytes())
        times, peaks = evaluate(x, u, tuned, equal, case == "cal")
        assert np.isfinite(peaks).all()
        if case == "cal":
            chunks.append(peaks)
        else:
            assert 1 <= times.min() <= times.max() <= 721
            for col, cut in [(0, SAFE * (1.0 + 1e-10)), (7, tuned), (8, equal)]:
                assert np.array_equal(times[:, col] < 721, peaks[:, int(col == 8)] >= cut)
            for col in (0, 1, 7):
                empty = times[:, 10 if col == 1 else 9]
                assert ((times[:, col] == 721) | (times[:, col] < empty)).all()
            chunks.append(np.column_stack([onset, times]))
    name = f"{case}_{seed}_{num:02}.npz"
    with (out / "raw" / name).open("xb") as f:
        np.savez_compressed(f, records=np.vstack(chunks), digest=h.hexdigest())
    return name


def calibration(out):
    arrays = []
    for j in range(80):
        with np.load(out / "raw" / f"cal_28901_{j:02}.npz") as raw:
            arrays.append(raw["records"])
    peaks = np.vstack(arrays)
    assert peaks.shape == (2000000, 2)
    nominal = int((peaks[:, 0] >= SAFE * (1.0 + 1e-10)).sum())
    assert 0 < nominal < 2000000
    info = {"analytic_count": nominal}
    for i, (label, n) in enumerate([("tuned", 960), ("equal", nominal)]):
        curve = peaks[:, i]
        z = np.partition(curve, [-n - 1, -n])
        threshold = z[-n] if z[-n] > z[-n - 1] else np.nextafter(z[-n], np.inf)
        info[label] = float(threshold)
        info[label + "_count"] = int((curve >= threshold).sum())
    return info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT / "results")
    ap.add_argument("--workers", type=int, default=3)
    options = ap.parse_args()
    out = options.out.resolve()
    (out / "raw").mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    with ProcessPoolExecutor(max_workers=options.workers) as pool, (out / "progress.log").open("x") as log:

        def execute(jobs):
            for j, name in enumerate(pool.map(shard, jobs), 1):
                print(name, file=log, flush=True)
                if j % 40 == 0 or j == len(jobs):
                    print(j, len(jobs), name, round(time.monotonic() - start, 1), "sec", flush=True)

        execute([(out, 28901, "cal", i, np.inf, np.inf) for i in range(80)])
        cfg = calibration(out)
        (out / "frozen.json").write_text(json.dumps(cfg, indent=2))
        print("Frozen before testing:", cfg, flush=True)
        execute(
            [
                (out, seed, case, i, cfg["tuned"], cfg["equal"])
                for case, n in SIZES.items()
                for seed in SEEDS
                for i in range(n // 250)
            ]
        )
    meta = {
        "seeds": SEEDS,
        "per_seed": SIZES,
        "fields": ["onset", *NAMES, "empty529", "empty720"],
        "seconds": time.monotonic() - start,
    }
    (out / "complete.json").write_text(json.dumps(meta, indent=2))
    from summary import summarize

    summarize(out)


if __name__ == "__main__":
    main()
