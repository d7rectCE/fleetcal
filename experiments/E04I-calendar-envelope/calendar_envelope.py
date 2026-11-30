"""Test a precomputed level after learning and combining multiple calendar phases."""

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E04E-calendar-seasonality"))

from calendar_experiment import P, availability, calendar, geometry, observed_paths, synthetic_series
from seasonal_profile import fit_profile

N, H, TAU = 2160, 720, 72
Q, TRAIN_Q, TAIL = 0.01, 0.006, 0.05 / 18
SEED = 202611213101
CASES = ("none", "daily_location", "weekly_scale", "daily_and_weekly", "changing_shape")
METHODS = ("constant", "calendar")


def physics(case):
    return "daily_and_weekly" if case == "changing_shape" else case


def future_phase(case, ticks):
    return calendar(physics(case), ticks, "shape_stress" if case == "changing_shape" else "null")


def prepare(case, phase, past, mask):
    axis = np.arange(phase, phase + N)
    mu, sigma = calendar(physics(case), axis, "null")
    measured = np.where(mask, mu + sigma * past, np.nan)
    charts = []
    for periods in ((), (24, 168)):
        normalized = fit_profile(axis, measured, allowed_periods=periods, cycle_aligned=True)
        ranks = np.sort(np.abs(normalized.apply(axis, measured)[mask]))
        loc, scale = normalized.parameters(np.arange(P))
        charts.append((ranks, loc, scale))
    return charts


def paths(charts, case, from_hour, values, mask, mode):
    clock = (from_hour + np.arange(H)) % P
    if mode == "scale":
        values[TAU:] *= 1.5
    if mode == "shift":
        values[TAU:] += 0.8
    mu, sigma = future_phase(case, clock)
    measured = np.where(mask, mu + sigma * values, np.nan)
    return np.column_stack(
        [observed_paths(ranks, (measured - center[clock]) / scale[clock])[:, 0] for ranks, center, scale in charts]
    )


def training_worker(task):
    case_id, first, count, reps = task
    case = CASES[case_id]
    config = geometry(physics(case))
    rng = np.random.default_rng(np.random.SeedSequence([SEED, case_id, 0, first]))
    out = np.empty((count * reps, len(METHODS)))
    for fit in range(count):
        phase = int(rng.integers(P))
        _, history = synthetic_series(rng, config, 0, N, phase, {"kind": "null"})
        charts = prepare(case, phase, history, availability(rng, N))
        for rep in range(reps):
            _, future = synthetic_series(rng, config, 0, H, phase + N, {"kind": "null"})
            out[fit * reps + rep] = paths(charts, case, phase + N, future, availability(rng, H), "null").max(axis=0)
    return case_id, out


def evaluation_worker(task):
    case_id, mode, first, count, thresholds = task
    case = CASES[case_id]
    config = geometry(physics(case))
    family = ("null", "scale", "shift").index(mode) + 1
    rng = np.random.default_rng(np.random.SeedSequence([SEED, case_id, family, first]))
    hits = np.full((count, len(thresholds), len(METHODS)), H, dtype=np.int16)
    for i in range(count):
        phase = int(rng.integers(P))
        past, future = synthetic_series(rng, config, N, H, phase, {"kind": "null"})
        mask = availability(rng, N + H)
        charts = prepare(case, phase, past, mask[:N])
        values = paths(charts, case, phase + N, future, mask[N:], mode)
        crossed = values[:, None, :] > thresholds[None, :, :]
        hits[i] = np.where(crossed.any(axis=0), crossed.argmax(axis=0), H)
    return case_id, mode, hits


def summarize(hits, case, mode):
    n = len(hits)
    tau = 0 if mode == "null" else TAU
    for i, family in enumerate(("stable", "variable")):
        for j, method in enumerate(METHODS):
            first = hits[:, i, j]
            correct = (tau <= first) & (first < H)
            successes = int(correct.sum())
            yield {
                "case": CASES[case],
                "mode": mode,
                "family": family,
                "profile": method,
                "trials": n,
                "success": successes,
                "fraction": successes / n,
                "lower": beta.ppf(TAIL, successes, n - successes + 1) if successes else 0.0,
                "upper": beta.ppf(1 - TAIL, successes + 1, n - successes) if successes < n else 1.0,
                "median_detection_delay": np.median(first[correct] - tau) if successes and tau else None,
            }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    ref_ct, per_ref, test_ct, power_ct = (4, 45, 20, 5) if args.smoke else (256, 160, 14000, 1800)
    training = [
        (case, group, min(16, ref_ct - group), per_ref) for case in range(len(CASES)) for group in range(0, ref_ct, 16)
    ]
    output = ROOT / "results"
    output.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=args.workers) as workers:
        maxima = {case: [] for case in range(len(CASES))}
        for case, array in workers.map(training_worker, training):
            maxima[case].append(array)
        rank = max(1, int(np.floor((ref_ct * per_ref + 1) * TRAIN_Q)))
        limits = np.array([np.sort(np.concatenate(maxima[i]), axis=0)[-rank] for i in range(len(CASES))])
        threshold = np.vstack((limits[:-1].max(axis=0), limits.max(axis=0)))
        print("Both calendar families frozen", flush=True)
        rows = []
        for mode, reps in (("null", test_ct), ("scale", power_ct), ("shift", power_ct)):
            plan = [
                (case, mode, first, min(250, reps - first), threshold)
                for case in range(len(CASES))
                for first in range(0, reps, 250)
            ]
            collected = {case: [] for case in range(len(CASES))}
            for case, _, hits in workers.map(evaluation_worker, plan):
                collected[case].append(hits)
            for case, data in collected.items():
                rows.extend(summarize(np.concatenate(data), case, mode))
            print(mode, "independent runs complete", flush=True)
    tag = "smoke" if args.smoke else "calendar-envelope"
    pd.DataFrame(rows).to_csv(output / f"{tag}.csv", index=False)
    (output / f"{tag}-thresholds.json").write_text(
        json.dumps({"stable": threshold[0].tolist(), "variable": threshold[1].tolist(), "profiles": METHODS}, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
