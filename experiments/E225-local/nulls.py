"""Audit all primary releases of the frozen local-change rule on fixed nulls."""

import argparse
import hashlib
import io
import json
import sys
from pathlib import Path

import numpy as np
from scipy.signal import lfilter
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
OUT = HERE / "results" / "nulls"
SOURCE_PATHS = (HERE / "protocol.json", CODE / "fleetcal" / "local.py", HERE / "nulls.py")
SEEDS = (22501, 22502)
SCENARIOS = ("iid_discrete", "gaussian_ar09", "gaussian_walk", "student3_ar09")
PATHS = 40000
BATCH = 500
HORIZON = 720
K = 100
ALPHA = 0.05
RHO = 0.9
BURN_IN = 512
TAIL = ALPHA / 16
MAX_RELEASES = HORIZON // 32


def source_hashes():
    return {path.relative_to(CODE).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for path in SOURCE_PATHS}


def sample(rng, scenario, n):
    shape = n, HORIZON
    if scenario == "iid_discrete":
        paths = rng.integers(0, 4, size=shape).astype(np.float64)
    elif scenario == "gaussian_ar09":
        errors = rng.standard_normal(size=shape)
        errors[:, 0] /= np.sqrt(1 - RHO**2)
        paths = lfilter([1.0], [1.0, -RHO], errors, axis=1)
    elif scenario == "gaussian_walk":
        paths = rng.standard_normal(size=shape).cumsum(axis=1)
    elif scenario == "student3_ar09":
        errors = rng.standard_t(3, size=(n, BURN_IN + HORIZON))
        paths = lfilter([1.0], [1.0, -RHO], errors, axis=1)[:, BURN_IN:]
    else:
        raise ValueError(f"Unknown scenario: {scenario}")
    return np.ascontiguousarray(paths, dtype=np.float64)


def bernoulli(hits, n):
    lower = float(beta.ppf(TAIL, hits, n - hits + 1)) if hits else 0.0
    upper = float(beta.isf(TAIL, hits + 1, n - hits)) if hits < n else 1.0
    return {"hits": hits, "estimate": hits / n, "lower": lower, "upper": upper}


def cell(count_batch, seed, scenario_index, n):
    scenario = SCENARIOS[scenario_index]
    rng = np.random.default_rng(np.random.SeedSequence([seed, scenario_index]))
    inputs = hashlib.sha256()
    counts = np.empty(n, dtype="<i4")
    for start in range(0, n, BATCH):
        size = min(BATCH, n - start)
        data = sample(rng, scenario, size)
        inputs.update(memoryview(data.astype("<f8", copy=False)).cast("B"))
        batch_counts = np.asarray(count_batch(data, K))
        if (
            batch_counts.shape != (size,)
            or not np.issubdtype(batch_counts.dtype, np.integer)
            or np.any((batch_counts < 0) | (batch_counts > MAX_RELEASES))
        ):
            raise ValueError(f"Invalid release counts in {scenario}, seed {seed}, batch {start // BATCH}")
        counts[start : start + size] = batch_counts

    once = bernoulli(int(np.count_nonzero(counts >= 1)), n)
    twice = bernoulli(int(np.count_nonzero(counts >= 2)), n)
    # Each release consumes its two disjoint windows of 16 observations each.
    # V <= 1{V >= 1} + (MAX_RELEASES - 1) * 1{V >= 2} on each address.
    bounds = {
        "lower": K * once["lower"],
        "upper": K * (once["upper"] + (MAX_RELEASES - 1) * twice["upper"]),
    }
    if scenario_index < 3:
        # Under these nulls the remaining predetermined starts, after a stopping
        # time, still have conditional crossing probability at most ALPHA / K.
        bounds["conditional_restart_upper"] = K * once["upper"] / (1 - ALPHA / K)
    payload = io.BytesIO()
    np.save(payload, counts, allow_pickle=False)
    raw = payload.getvalue()
    filename = f"{seed}-{scenario}.npy"
    result = {
        "seed": seed,
        "scenario_index": scenario_index,
        "scenario": scenario,
        "inside_guarantee": scenario_index < 3,
        "paths": n,
        "at_least_one": once,
        "at_least_two": twice,
        "fleet_expected_releases_bounds": bounds,
        "fleet_expected_releases_empirical": K * float(counts.mean()),
        "releases": int(counts.sum()),
        "max_observed_releases": int(counts.max()),
        "input_sha256": inputs.hexdigest(),
        "output_file": filename,
        "output_sha256": hashlib.sha256(raw).hexdigest(),
    }
    return result, filename, raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pilot", action="store_true", help="check 3 paths per cell without writing")
    mode.add_argument("--verify", action="store_true", help="recompute and compare saved bytes without writing")
    args = parser.parse_args()
    sources = source_hashes()
    summary = OUT / "summary.json"
    if args.verify:
        previous = json.loads(summary.read_bytes())
        if previous["sources"] != sources:
            raise ValueError("Frozen experiment sources changed")
    elif not args.pilot and OUT.exists():
        raise FileExistsError(f"Results already exist at {OUT}")

    sys.path.insert(0, str(CODE))
    from fleetcal.local import _count_batch

    n = 3 if args.pilot else PATHS
    cells = [cell(_count_batch, seed, index, n) for seed in SEEDS for index in range(len(SCENARIOS))]
    result = {
        "horizon": HORIZON,
        "fleet_size": K,
        "nominal_fleet_expected_releases": ALPHA,
        "single_address_level": ALPHA / K,
        "batch_size": BATCH,
        "cp_tail_per_bound": TAIL,
        "cp_scope": "16 probability bounds per side, simultaneous at least .95 for each side separately",
        "maximum_releases_per_path": MAX_RELEASES,
        "pilot": args.pilot,
        "input_hash_encoding": "concatenated C-order little-endian float64 paths, no header",
        "output_hash_encoding": "complete NPY file, little-endian int32",
        "sources": sources,
        "cells": [item[0] for item in cells],
    }
    if source_hashes() != sources:
        raise ValueError("Frozen experiment sources changed during calculation")
    raw_summary = (json.dumps(result, indent=2, allow_nan=False) + "\n").encode()
    if args.pilot:
        print(raw_summary.decode(), end="")
        return
    if args.verify:
        for _, name, raw in cells:
            if (OUT / name).read_bytes() != raw:
                raise ValueError(f"Saved array changed: {name}")
        if summary.read_bytes() != raw_summary:
            raise ValueError("Saved summary changed")
    else:
        OUT.mkdir(parents=True, exist_ok=False)
        for _, name, raw in cells:
            with (OUT / name).open("xb") as file:
                file.write(raw)
        with summary.open("xb") as file:
            file.write(raw_summary)
    print(json.dumps({"verified": args.verify, "paths": len(cells) * n, "summary": str(summary)}))


if __name__ == "__main__":
    main()
