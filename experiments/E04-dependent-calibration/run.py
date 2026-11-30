"""Run a frozen null/power design using independent outer simulations."""

import argparse
import hashlib
import json
import platform
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from calibrate import first_alerts, observed_paths, simulate_maxima
from scenarios import sample_mask, synthetic_series
from scipy.stats import beta

ROOT = Path(__file__).resolve().parent
SOURCES = ("model.py", "scenarios.py", "calibrate.py", "run.py")
DETECTORS = ("CUSUM-0.25", "Mean-168")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


@lru_cache(maxsize=12)
def read_bank(relative_path):
    if relative_path is None:
        return None
    path = ROOT / relative_path
    values = pd.read_csv(path, usecols=["target_year", "healthy_soft"])
    design = values.loc[values["target_year"].eq(2021), "healthy_soft"].to_numpy(dtype=bool)
    if len(design) != 365 * 24:
        raise ValueError(f"{path}: missing calendar positions in the 2021 mask")
    return design.reshape(-1, 24)


def task_plan(design):
    outcomes = [{"kind": "null"}, *design["alternatives"]]
    batch_size = design.get("batch_size", 50)
    for i, scenario in enumerate(design["scenarios"]):
        for j, arm in enumerate(design["calibrators"]):
            for k, change in enumerate(outcomes):
                for ci, seed in enumerate(design["seeds"]):
                    reps = design["null_repeats"] if k == 0 else design["power_repeats"]
                    count = reps // len(design["seeds"])
                    if reps % len(design["seeds"]):
                        raise ValueError("Repetitions must be divisible across all cohorts")
                    for start in range(0, count, batch_size):
                        key = f"s{i:02}-a{j:02}-k{k:02}-c{ci}-b{start:06}"
                        yield (key, i, scenario, arm, k, change, seed, start, min(start + batch_size, count))


def run_part(design, task, directory, design_digest):
    key, case_index, case, arm, kind_index, change, seed, start, stop = task
    n, h, b = arm["n"], design["h"], design["b"]
    bank = read_bank(case.get("mask_bank"))
    settings = [(q, margin) for q in design["levels"] for margin in arm["margins"]]
    levels, margins = np.array(settings).T
    alarms = np.full((stop - start, len(settings), len(DETECTORS)), h, dtype=np.int16)
    paths = np.zeros(stop - start, dtype=np.int32)
    availability = np.zeros((stop - start, 2), dtype=np.int16)
    operable = np.zeros((stop - start, len(DETECTORS)), dtype=bool)
    elapsed = np.zeros(stop - start)
    for row, rep in enumerate(range(start, stop)):
        # Arms with the same reference length see the same path and mask.
        sequence = np.random.SeedSequence([seed, case_index, kind_index, rep, 79421])
        rng = np.random.default_rng(sequence)
        phase = int(rng.integers(24))
        reference, monitor = synthetic_series(rng, case, n, h, phase, change)
        mask = sample_mask(rng, bank, n + h, phase)
        if case.get("informative_dropout", 0):
            high_error = np.abs(np.r_[reference, monitor]) > 1.5 * case.get("unit_sd", 1.0)
            mask &= ~(high_error & (rng.random(n + h) < case["informative_dropout"]))
        reference = np.where(mask[:n], reference, np.nan)
        monitor = np.where(mask[n:], monitor, np.nan)
        availability[row] = (mask[:n].sum(), mask[n:].sum())
        bootstrap_seed = int(rng.integers(2**32))
        begin = time.perf_counter()
        score_path = observed_paths(reference, monitor)
        operable[row] = np.isfinite(score_path).any(axis=0)
        batches = simulate_maxima(
            reference,
            h,
            phase,
            (phase + n) % 24,
            b,
            bootstrap_seed,
            profile=arm["profile"],
            calibration=arm["method"],
        )
        alarms[row], paths[row], _ = first_alerts(score_path, batches, b, levels, margins)
        elapsed[row] = time.perf_counter() - begin
    target = directory / (key + ".npz")
    temporary = target.with_suffix(".tmp.npz")
    np.savez_compressed(
        temporary,
        key=key,
        design=design_digest,
        alarms=alarms,
        paths=paths,
        availability=availability,
        operable=operable,
        elapsed=elapsed,
    )
    temporary.replace(target)
    return key


def is_ready(directory, key, design_digest, expected_shape):
    path = directory / (key + ".npz")
    if not path.exists():
        return False
    with np.load(path, allow_pickle=False) as data:
        if data["design"].item() != design_digest or data["key"].item() != key:
            raise RuntimeError(f"Output from a different design: {path}")
        if data["alarms"].shape != expected_shape:
            raise RuntimeError(f"Unexpected result size: {path}")
    return True


def bounds(successes, total, probability):
    lower = beta.ppf(probability, successes, total - successes + 1) if successes else 0.0
    upper = beta.ppf(1 - probability, successes + 1, total - successes) if successes < total else 1.0
    return lower, upper


def summarize(design, tasks, directory):
    h, b = design["h"], design["b"]
    groups = {}
    for key, case, _, arm, _, change, _, _, _ in tasks:
        cell = (case, arm["name"], change["kind"], change.get("id", change["kind"]))
        with np.load(directory / (key + ".npz"), allow_pickle=False) as data:
            groups.setdefault(cell, []).append((data["alarms"], data["paths"], data["operable"], data["elapsed"]))
    arms = {point["name"]: point for point in design["calibrators"]}
    alternatives = {point.get("id", point["kind"]): point for point in design["alternatives"]}
    records = []
    for (case_index, arm_name, kind, change_id), chunks in groups.items():
        case = design["scenarios"][case_index]["name"]
        configurations = [(q, m) for q in design["levels"] for m in arms[arm_name]["margins"]]
        alarms, paths, operable, elapsed = (np.concatenate(values) for values in zip(*chunks, strict=True))
        total = len(alarms)
        tau = alternatives[change_id]["tau"] if kind != "null" else 0
        for row, (q, margin) in enumerate(configurations):
            for detector, name in enumerate(DETECTORS):
                hits = alarms[:, row, detector]
                valid = (hits >= tau) & (hits < h)
                success = int(valid.sum())
                probability = design.get("tail_probability", 0.025)
                lower, upper = bounds(success, total, probability)
                records.append(
                    {
                        "case": case,
                        "calibration": arm_name,
                        "alternative": change_id,
                        "detector": name,
                        "q": q,
                        "margin": margin,
                        "successes": success,
                        "repeats": total,
                        "fraction": success / total,
                        "lower": lower,
                        "upper": upper,
                        "earlier": int((hits < tau).sum()),
                        "misses": int((hits == h).sum()),
                        "operable_fraction": operable[:, detector].mean(),
                        "median_delay": np.median(hits[valid] - tau) if valid.any() and kind != "null" else np.nan,
                        "internal_paths_mean": paths.mean(),
                        "internal_budget": b,
                        "seconds_mean": elapsed.mean(),
                    }
                )
    path = directory / "metrics.csv"
    pd.DataFrame(records).to_csv(path, index=False, float_format="%.9g")
    print(f"Numerical results at {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("design", type=Path)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    design = json.loads(args.design.read_text(encoding="utf-8"))
    revision = {
        "design": digest(args.design),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "files": {file: digest(ROOT / file) for file in SOURCES},
        "masks": {
            scenario["mask_bank"]: digest(ROOT / scenario["mask_bank"])
            for scenario in design["scenarios"]
            if scenario.get("mask_bank")
        },
    }
    snapshot = json.dumps(revision, sort_keys=True, indent=2)
    design_digest = hashlib.sha256(snapshot.encode()).hexdigest()
    destination = ROOT / "results" / args.design.stem
    destination.mkdir(parents=True, exist_ok=True)
    manifest = destination / "manifest.json"
    if manifest.exists() and manifest.read_text(encoding="utf-8") != snapshot:
        raise RuntimeError("Choose a different design name for different inputs or sources")
    manifest.write_text(snapshot, encoding="utf-8")
    tasks = list(task_plan(design))
    todo = []
    for task in tasks:
        _, _, _, arm, _, _, _, first, last = task
        expected_shape = (last - first, len(design["levels"]) * len(arm["margins"]), len(DETECTORS))
        if not is_ready(destination, task[0], design_digest, expected_shape):
            todo.append(task)
    print(f"{len(tasks) - len(todo)}/{len(tasks)} parts cached", flush=True)
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        futures = [executor.submit(run_part, design, task, destination, design_digest) for task in todo]
        for idx, future in enumerate(as_completed(futures), start=len(tasks) - len(todo) + 1):
            part = future.result()
            if idx % 10 == 0 or idx == len(tasks):
                print(f"{idx}/{len(tasks)} {part}", flush=True)
    summarize(design, tasks, destination)


if __name__ == "__main__":
    main()
