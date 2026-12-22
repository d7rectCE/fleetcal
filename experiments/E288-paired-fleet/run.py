"""Frozen E288 paired comparison: deterministic independent batches, no test-set tuning."""

import argparse
import hashlib
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"

import numpy as np
from common import E_CUT, P_CUT, baselines, data
from graph_sp import graph
from local260 import score

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
SIZES = {"A": 12000, "B": 2000, "one": 1500, "chain": 1500, "random": 1500}
SEEDS = (28811, 28812)


def block_eval(x, ties, cuts):
    times, mx, lr = baselines(x, ties, cuts)
    local, solo, noflag = score(x, cuts["local"] if cuts else 1.0, cuts["noflag"] if cuts else 1.0)
    if not cuts:
        return {**mx, "local": solo, "noflag": noflag}
    times.update(local)
    times["graph"] = graph(lr, E_CUT)
    times["graph_match"] = graph(lr, cuts["edBonf"])
    for suff in ("", "_match"):
        uniform = times["edBonf" + suff]
        assert np.all(uniform >= times["edBH" + suff]) if not suff else True
        assert np.array_equal(uniform.reshape(-1, 100).min(axis=1), times["graph" + suff].reshape(-1, 100).min(axis=1))
    assert np.all(times["E260"] >= times["no_flag"])
    assert np.all(times["E260"] >= times["OR"])
    assert all(v.shape == (len(x),) and v.min() >= 1 and v.max() <= 721 for v in times.values())
    return times


def pilot():
    cuts = {
        "Bonf": P_CUT,
        "BH": P_CUT,
        "edBH": E_CUT,
        "edBonf": E_CUT,
        "SR1": E_CUT,
        "SR20": E_CUT,
        "local": 0.97,
        "noflag": 1.1,
    }
    for case in ("A", "one", "chain"):
        x, dates, r = data(28800, case, 3, 3)
        t = block_eval(x, r, cuts)
        maxes = block_eval(x, r, None)
        for key, threshold in cuts.items():
            np.testing.assert_array_equal(t[key + "_match"] < 721, maxes[key] >= threshold)
        # A future perturbation may not affect an earlier declaration.
        y = x.copy()
        y[:, 1080:] ^= 1
        later = block_eval(y, r, cuts)
        for key in t:
            np.testing.assert_array_equal(t[key].clip(max=361), later[key].clip(max=361))
        print("pilot", case, "addresses", len(dates), "methods", len(t), "ok", flush=True)


def shard(job):
    seed, case, part, cuts, folder = job
    begin = time.monotonic()
    archive = folder / f"{case}-{seed}-{part:02}.npz"
    if archive.exists():
        raise FileExistsError(archive)
    h = hashlib.sha256()
    arrays = {}
    for i in range(10 * part, 10 * part + 10):
        x, dates, r = data(seed, case, i)
        for a in (x, dates, r):
            h.update(a.tobytes())
        values = block_eval(x, r, cuts)
        if cuts:
            values["onset"] = dates
        for name, value in values.items():
            arrays.setdefault(name, []).append(value.copy())
    with archive.open("xb") as f:
        np.savez_compressed(f, sha256=h.hexdigest(), **{k: np.concatenate(v) for k, v in arrays.items()})
    return archive.name, round(time.monotonic() - begin, 2)


def calibrate(folder):
    stats = {}
    for i in range(80):
        with np.load(folder / f"cal-28801-{i:02}.npz") as raw:
            for k in raw.files:
                if k != "sha256":
                    stats.setdefault(k, []).append(raw[k])
    info = {}
    for k, ls in stats.items():
        v = np.concatenate(ls)
        assert len(v) == 2000000 and np.isfinite(v).all()
        z = np.partition(v, [-961, -960])
        cut = z[-960] if z[-960] > z[-961] else np.nextafter(z[-960], np.inf)
        info[k] = {"threshold": float(cut), "count": int((v >= cut).sum()), "available": int((v > 0).sum())}
    return info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--out", type=Path, default=RESULTS)
    args = ap.parse_args()
    if args.pilot:
        pilot()
        return
    output = args.out.resolve()
    folder = output / "raw"
    folder.mkdir(exist_ok=False, parents=True)
    start = time.monotonic()
    with ProcessPoolExecutor(max_workers=args.workers) as pool, (output / "progress.log").open("x") as log:

        def batch(jobs):
            for j, (fname, elapsed) in enumerate(pool.map(shard, jobs), 1):
                print(fname, elapsed, file=log, flush=True)
                if j % 20 == 0 or j == len(jobs):
                    print(fname, j, len(jobs), round(time.monotonic() - start, 1), "sec", flush=True)

        batch([(28801, "cal", i, None, folder) for i in range(80)])
        settings = calibrate(folder)
        cuts = {k: s["threshold"] for k, s in settings.items()}
        (output / "frozen.json").write_text(json.dumps(settings, indent=2))
        print("Calibration locked", settings, flush=True)
        batch([(seed, case, i, cuts, folder) for case, n in SIZES.items() for seed in SEEDS for i in range(n // 250)])
    (output / "complete.json").write_text(
        json.dumps({"seeds": SEEDS, "per_seed": SIZES, "seconds": time.monotonic() - start}, indent=2)
    )


if __name__ == "__main__":
    main()
