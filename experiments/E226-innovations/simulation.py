"""Reproduce the registered null and power scenarios for E226."""

import argparse
import hashlib
import importlib.util
import io
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
OUT = HERE / "results" / "simulation"
GENERATOR = HERE.parent / "E225-local" / "nulls.py"
SOURCES = (
    GENERATOR,
    CODE / "fleetcal/local.py",
    CODE / "fleetcal/innovations.py",
    HERE / "protocol.json",
    HERE / "simulation.py",
)
NULL_SEEDS = (22601, 22602)
POWER_SEEDS = (22611, 22612)
POWER_SCENARIOS = ("iid_level", "iid_scale", "ar_level", "ar_scale")
POWER_PATHS = 2000
PAIR_TARGET = 0.8
FIRST = (257, 449)
SECOND = (513, 705)


def generator():
    spec = importlib.util.spec_from_file_location("e225_nulls", GENERATOR)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load the frozen generator at {GENERATOR}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def hashes():
    return {path.relative_to(CODE).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for path in SOURCES}


def binomial(hits, n, tail):
    return {
        "hits": hits,
        "estimate": hits / n,
        "lower": float(beta.ppf(tail, hits, n - hits + 1)) if hits else 0.0,
        "upper": float(beta.isf(tail, hits + 1, n - hits)) if hits < n else 1.0,
    }


def power_sample(base, rng, scenario, size):
    if scenario.startswith("ar_"):
        data = base.sample(rng, "gaussian_ar09", size)
    else:
        data = rng.standard_normal((size, base.HORIZON))
    if scenario.endswith("_level"):
        data[:, 256:512] += 8
    else:
        data[:, 256:512] *= 8
    return data


def decisions(times, data, base, robust):
    output = np.asarray(times(data, base.K, robust))
    if (
        output.shape != (len(data), base.MAX_RELEASES)
        or output.dtype != np.int64
        or np.any((output < 0) | (output > base.HORIZON))
        or np.any((output[:, 1:] > 0) & ((output[:, :-1] == 0) | (np.diff(output, axis=1) < 32)))
        or np.any((output[:, 0] > 0) & (output[:, 0] < 32))
        or np.any(output % 4)
    ):
        raise ValueError(f"Unexpected issuance array for robust={robust}")
    return output


def batches(base, times, seed, index, scenario, n, power):
    rng = np.random.default_rng(np.random.SeedSequence([seed, index]))
    inputs = hashlib.sha256()
    policies = {"e226": True, "e225": False} if power else {"e226": True}
    out = {name: np.empty((n, base.MAX_RELEASES), dtype="<i8") for name in policies}
    for start in range(0, n, base.BATCH):
        size = min(base.BATCH, n - start)
        data = power_sample(base, rng, scenario, size) if power else base.sample(rng, scenario, size)
        inputs.update(memoryview(data.astype("<f8", copy=False)).cast("B"))
        for name, robust in policies.items():
            out[name][start : start + size] = decisions(times, data, base, robust)
    return out, inputs.hexdigest()


def array_artifact(name, array):
    buffer = io.BytesIO()
    np.save(buffer, array, allow_pickle=False)
    data = buffer.getvalue()
    return (name, data), {"file": name, "sha256": hashlib.sha256(data).hexdigest()}


def null_cell(base, times, seed, index, scenario, n):
    arrays, input_hash = batches(base, times, seed, index, scenario, n, power=False)
    counts = np.count_nonzero(arrays["e226"], axis=1).astype("<i4")
    one = binomial(int(np.count_nonzero(counts >= 1)), n, base.TAIL)
    two = binomial(int(np.count_nonzero(counts >= 2)), n, base.TAIL)
    lower = base.K * one["lower"]
    conditional = base.K * one["upper"] / (1 - base.ALPHA / base.K)
    artifact, note = array_artifact(f"null-{seed}-{scenario}.npy", counts)
    row = {
        "seed": seed,
        "scenario_index": index,
        "scenario": scenario,
        "paths": n,
        "input_sha256": input_hash,
        "counts": note,
        "at_least_one": one,
        "at_least_two": two,
        "fleet_expected_releases_bounds": {
            "lower": lower,
            "upper": base.K * (one["upper"] + (base.MAX_RELEASES - 1) * two["upper"]),
            "conditional_restart_upper": conditional,
        },
        "fleet_expected_releases_empirical": base.K * float(counts.mean()),
        "releases": int(counts.sum()),
        "max_observed_releases": int(counts.max()),
        "level_screen": "pass" if conditional <= base.ALPHA else "fail" if lower > base.ALPHA else "inconclusive",
    }
    return row, [artifact]


def power_metrics(releases, tail=None):
    first = np.count_nonzero((FIRST[0] <= releases) & (releases < FIRST[1]), axis=1)
    second = np.count_nonzero((SECOND[0] <= releases) & (releases < SECOND[1]), axis=1)
    before = np.count_nonzero((0 < releases) & (releases < FIRST[0]), axis=1)
    total = np.count_nonzero(releases, axis=1)
    duplicates = np.maximum(0, first - 1) + np.maximum(0, second - 1)
    other = total - first - second
    extra = duplicates + other
    both = int(np.count_nonzero((first > 0) & (second > 0)))
    row = {
        "at_least_one_first": int(np.count_nonzero(first)),
        "at_least_one_second": int(np.count_nonzero(second)),
        "timely_pairs": both,
        "timely_pair_fraction": both / len(releases),
        "any_before": int(np.count_nonzero(before)),
        "before_releases": int(before.sum()),
        "any_extra": int(np.count_nonzero(extra)),
        "extra_releases": int(extra.sum()),
        "duplicates_inside_releases": int(duplicates.sum()),
        "outside_windows_releases": int(other.sum()),
        "total_releases": int(total.sum()),
    }
    if tail is not None:
        bounds = binomial(both, len(releases), tail)
        row["timely_pair_cp"] = bounds
        row["power_screen"] = (
            "pass" if bounds["lower"] >= PAIR_TARGET else "fail" if bounds["upper"] < PAIR_TARGET else "inconclusive"
        )
    return row


def power_cell(base, times, seed, index, scenario, n):
    arrays, input_hash = batches(base, times, seed, index, scenario, n, power=True)
    results = {}
    artifacts = []
    for name, releases in arrays.items():
        artifact, note = array_artifact(f"power-{seed}-{scenario}-{name}.npy", releases)
        artifacts.append(artifact)
        results[name] = {
            "release_times": note,
            **power_metrics(releases, base.ALPHA / 8 if name == "e226" else None),
        }
    return {
        "seed": seed,
        "scenario_index": index,
        "scenario": scenario,
        "paths": n,
        "input_sha256": input_hash,
        "policies": results,
    }, artifacts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pilot", action="store_true", help="calculate three paths per cell without writing")
    mode.add_argument("--verify", action="store_true", help="recompute and compare existing files without writing")
    args = parser.parse_args()
    sources = hashes()
    summary = OUT / "summary.json"
    if args.verify:
        if json.loads(summary.read_bytes())["sources"] != sources:
            raise ValueError("Frozen experiment sources changed")
    elif not args.pilot and OUT.exists():
        raise FileExistsError(f"Results already exist at {OUT}")

    base = generator()
    sys.path.insert(0, str(CODE))
    from fleetcal.innovations import _times

    nulls = [
        null_cell(base, _times, seed, i, name, 3 if args.pilot else base.PATHS)
        for seed in NULL_SEEDS
        for i, name in enumerate(base.SCENARIOS)
    ]
    power = [
        power_cell(base, _times, seed, i, name, 3 if args.pilot else POWER_PATHS)
        for seed in POWER_SEEDS
        for i, name in enumerate(POWER_SCENARIOS)
    ]
    if hashes() != sources:
        raise ValueError("Frozen experiment sources changed during calculation")

    null_rows = [row for row, _ in nulls]
    power_rows = [row for row, _ in power]
    result = {
        "pilot": args.pilot,
        "sources": sources,
        "horizon": base.HORIZON,
        "fleet_size": base.K,
        "batch_size": base.BATCH,
        "maximum_releases_per_path": base.MAX_RELEASES,
        "nominal_fleet_expected_releases": base.ALPHA,
        "power_target": PAIR_TARGET,
        "power_windows_one_based_end_exclusive": [FIRST, SECOND],
        "extra_release_definition": "Every release beyond the first in each timely window, including all outside them.",
        "null_cp_tail_per_bound": base.TAIL,
        "power_e226_cp_tail_per_bound": base.ALPHA / 8,
        "confidence_scope": "Simultaneous one-sided bounds, separately for each direction and screen.",
        "input_hash_encoding": "concatenated C-order little-endian float64 paths, no header",
        "level_screen": (
            "fail"
            if any(row["level_screen"] == "fail" for row in null_rows)
            else "pass"
            if all(row["level_screen"] == "pass" for row in null_rows)
            else "inconclusive"
        ),
        "nulls": null_rows,
        "power": power_rows,
    }
    raw_summary = (json.dumps(result, indent=2, allow_nan=False) + "\n").encode()
    if args.pilot:
        print(raw_summary.decode(), end="")
        return
    outputs = [item for _, artifacts in (*nulls, *power) for item in artifacts]
    outputs.append((summary.name, raw_summary))
    if args.verify:
        for name, raw in outputs:
            if (OUT / name).read_bytes() != raw:
                raise ValueError(f"Saved artifact changed: {name}")
    else:
        OUT.mkdir(parents=True, exist_ok=False)
        for name, raw in outputs:
            with (OUT / name).open("xb") as file:
                file.write(raw)
    print(json.dumps({"verified": args.verify, "level_screen": result["level_screen"], "summary": str(summary)}))


if __name__ == "__main__":
    main()
