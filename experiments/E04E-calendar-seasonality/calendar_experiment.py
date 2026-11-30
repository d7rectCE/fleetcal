"""Test a common calendar-conditioned score across several seasonal mechanisms."""

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta
from seasonal_profile import fit_profile

ROOT = Path(__file__).resolve().parent
E04 = ROOT.parent / "E04-dependent-calibration"
E04C = ROOT.parent / "E04C-fitted-portfolio"
sys.path[:0] = [str(E04C), str(E04)]

from portfolio import TAU, H, observed_paths
from scenarios import synthetic_series

REFERENCE = 4000
P = 168
SEED = 202611212001
LEVELS = np.array([0.01, 0.025])
SCENARIOS = ("none", "daily_location", "weekly_scale", "daily_and_weekly", "slow")
MODES = ("null", "shape_stress", "location", "scale")


def geometry(case):
    return {
        "df": 5,
        "phi": 0.15,
        "garch_alpha": 0.15,
        "garch_beta": 0.75,
        "slow_share": 0.50 if case == "slow" else 0.0,
        "slow_phi": 0.985,
    }


def calendar(case, axis, mode):
    factors = {"daily_location": (0.9, 0), "weekly_scale": (0, 0.65), "daily_and_weekly": (0.9, 0.65)}
    daily, weekly = factors.get(case, (0, 0))
    stress = mode == "shape_stress"
    factor = 1.2 if stress else 1.0
    mu = daily * factor * np.sin((axis + (2 if stress else 0)) * np.pi / 12)
    sigma = np.exp(weekly * factor * np.cos((axis + (12 if stress else 0)) * 2 * np.pi / P))
    return mu, sigma


def availability(rng, n):
    mask = rng.random(n) >= 0.12
    blocks = rng.random((n + 5) // 6) < 0.085
    return mask & ~np.repeat(blocks, 6)[:n]


def reference_fit(case, seed):
    rng = np.random.default_rng(np.random.SeedSequence([SEED, case, seed, 0]))
    kind = SCENARIOS[case]
    hours = np.arange(REFERENCE, dtype=np.int64)
    _, stationary = synthetic_series(rng, geometry(kind), 0, REFERENCE, 0, {"kind": "null"})
    mu, sigma = calendar(kind, hours, "null")
    reference = np.where(availability(rng, REFERENCE), mu + sigma * stationary, np.nan)
    profiles = (
        fit_profile(hours, reference, allowed_periods=()),
        fit_profile(hours, reference),
    )
    distributions = tuple(np.sort(np.abs(p.apply(hours, reference)[np.isfinite(reference)])) for p in profiles)
    return profiles, distributions


def future(case, rng, kind):
    phase = int(rng.integers(P))
    _, deviations = synthetic_series(rng, geometry(case), 0, H, phase, {"kind": "null"})
    if kind == "scale":
        deviations[TAU:] *= 1.5
    if kind == "location":
        deviations[TAU:] += 0.8
    axis = (phase + np.arange(H)) % P
    return axis, deviations, availability(rng, H)


def scored(day, mode, rng, profiles, distributions, parameter_grid):
    indices, errors, mask = future(day, rng, mode)
    location, scale = parameter_grid[mode][:, indices]
    path = np.where(mask, location + scale * errors, np.nan)
    arrays = []
    for (center, spread), available in zip(profiles, distributions, strict=True):
        transformed = (path - center[indices]) / spread[indices]
        arrays.append(observed_paths(available, transformed)[:, 0])
    return np.column_stack(arrays)


def run_job(task):
    physics, seed, training, testing, shifting, alternatives = task
    case = SCENARIOS[physics]
    estimators, distributions = reference_fit(physics, seed)
    hours = np.arange(P, dtype=np.int64)
    phases = tuple(p.parameters(hours) for p in estimators)
    parameters = {mode: np.asarray(calendar(case, hours, mode)) for mode in MODES}
    training_rng = np.random.default_rng(np.random.SeedSequence([SEED, physics, seed, 1]))
    collect = np.array(
        [scored(case, "null", training_rng, phases, distributions, parameters).max(axis=0) for _ in range(training)]
    )
    rank = np.floor(LEVELS * (training + 1)).astype(int)
    thresholds = np.sort(collect, axis=0)[-rank]
    rows = []
    for idx, (mode, trials) in enumerate(zip(MODES, (testing, shifting, alternatives, alternatives), strict=True)):
        rng = np.random.default_rng(np.random.SeedSequence([SEED, physics, seed, idx + 2]))
        hits = np.full((trials, len(LEVELS), 2), H, dtype=np.int16)
        for rep in range(trials):
            statistic = scored(case, mode, rng, phases, distributions, parameters)
            crossing = statistic[:, None, :] > thresholds[None, :, :]
            hits[rep] = np.where(crossing.any(axis=0), crossing.argmax(axis=0), H)
        tau = TAU if mode in {"location", "scale"} else 0
        for target, q in enumerate(LEVELS):
            for classifier, label in enumerate(("constant", "adaptive_calendar")):
                first = hits[:, target, classifier]
                on_time = (tau <= first) & (first < H)
                n = int(on_time.sum())
                rows.append(
                    {
                        "case": case,
                        "reference": seed,
                        "mode": mode,
                        "method": label,
                        "q": q,
                        "trials": trials,
                        "found": n,
                        "fraction": n / trials,
                        "lo": beta.ppf(0.025, n, trials - n + 1) if n else 0.0,
                        "hi": beta.ppf(0.975, n + 1, trials - n) if n < trials else 1.0,
                        "premature": int((first < tau).sum()),
                        "delay": np.median(first[on_time] - tau) if tau and n else None,
                    }
                )
    chosen = estimators[1]
    profiles = {
        "case": case,
        "reference": seed,
        "location_periods": list(chosen.location_periods),
        "scale_periods": list(chosen.scale_periods),
    }
    print(case, seed, "completed", flush=True)
    return rows, profiles


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()
    counts = (1000, 100, 60, 30) if args.smoke else (16000, 24000, 8000, 1200)
    output = ROOT / "results"
    output.mkdir(exist_ok=True)
    jobs = [(case, seed, *counts) for case in range(len(SCENARIOS)) for seed in range(1 if args.smoke else 4)]
    records, profiles = [], []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for data, profile in pool.map(run_job, jobs):
            records.extend(data)
            profiles.append(profile)
    file = "smoke" if args.smoke else "calendar"
    pd.DataFrame(records).to_csv(output / f"{file}.csv", index=False)
    (output / f"{file}-profiles.json").write_text(json.dumps(profiles, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
