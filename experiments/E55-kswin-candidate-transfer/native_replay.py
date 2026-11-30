"""Record flags and oriented scores from the unmodified River KSWIN."""

import argparse
import hashlib
import json
import runpy
from pathlib import Path
from time import perf_counter

import numpy as np
import river
import scipy
from river.drift import KSWIN

HERE = Path(__file__).resolve().parent
E48 = runpy.run_path(str(HERE.parent / "E48-metropt-pressure-native/replay.py"), run_name="baseline")
SEEDS = (75500, 75501)
SETTINGS = {"alpha": 0.005, "window_size": 100, "stat_size": 30}


def identity(pressure, seed):
    return {
        "input_sha256": hashlib.sha256(np.ascontiguousarray(pressure)).hexdigest(),
        "calendar_start": str(E48["START"]),
        "step_seconds": E48["STEP"],
        "settings": SETTINGS | {"seed": seed},
        "river": river.__version__,
        "scipy": scipy.__version__,
    }


def replay(pressure, seed):
    detector = KSWIN(**SETTINGS, seed=seed)
    positions, probabilities = [], []
    started = perf_counter()
    for i in np.flatnonzero(np.isfinite(pressure)):
        detector.update(pressure[i])
        if detector.drift_detected:
            positions.append(i)
            probabilities.append(detector.p_value)
    scores = -np.log10(np.maximum(np.finfo(float).tiny, probabilities))
    return np.array(positions, dtype=int), scores, perf_counter() - started


def smoke():
    rng = np.random.default_rng(75502)
    quiet = rng.integers(0, 6, 100).astype(float)
    data = np.r_[quiet, np.nan, quiet + 7, quiet, quiet + 7]
    for seed in SEEDS:
        indices, scores, _ = replay(data, seed)
        count_again, scores_again, _ = replay(data, seed)
        assert len(scores) > 0
        np.testing.assert_array_equal(indices, count_again)
        np.testing.assert_array_equal(scores, scores_again)
        assert np.isfinite(data[indices]).all() and np.all(scores >= -np.log10(SETTINGS["alpha"]))


def load_or_run(pressure, seed):
    out = HERE / f"results/{seed}"
    out.mkdir(parents=True, exist_ok=True)
    meta, archive = out / "native.json", out / "native.npz"
    expected = identity(pressure, seed)
    if meta.is_file() and archive.is_file():
        metadata = json.loads(meta.read_text(encoding="utf8"))
        if metadata["identity"] == expected:
            with np.load(archive, allow_pickle=False) as source:
                return source["indices"], source["scores"], metadata
    indices, scores, seconds = replay(pressure, seed)
    metadata = {
        "identity": expected,
        "detector_seconds": seconds,
        "native_flags": len(indices),
        "updates": int(np.isfinite(pressure).sum()),
    }
    np.savez_compressed(archive, indices=indices, scores=scores)
    meta.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf8")
    return indices, scores, metadata


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, choices=SEEDS)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    smoke()
    if not args.smoke:
        pressure, _, _ = E48["load"](False)
        for seed in SEEDS if args.seed is None else (args.seed,):
            indices, _, metadata = load_or_run(pressure, seed)
            print(seed, len(indices), metadata["detector_seconds"], flush=True)
