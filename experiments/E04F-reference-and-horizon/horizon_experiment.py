"""Estimate fixed-reference risk across four reference supports and five horizons."""

import argparse
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd
from scipy.stats import beta

ROOT = Path(__file__).resolve().parent
E04 = ROOT.parent / "E04-dependent-calibration"
E04C = ROOT.parent / "E04C-fitted-portfolio"
E04E = ROOT.parent / "E04E-calendar-seasonality"
sys.path[:0] = [str(E04E), str(E04C), str(E04)]

from calendar_experiment import availability, calendar, geometry
from calibrate import daily_mask_blocks
from model import fit_null
from portfolio import TAU, loss_scales, observed_paths
from scenarios import synthetic_series
from seasonal_profile import fit_profile

NS = (720, 1440, 2160, 2208)
EXTENDED_NS = (*NS, 2880, 4320)
HORIZONS = np.array([720, 1440, 2160, 2184, 2208], dtype=np.int64)
H_MAX = int(HORIZONS[-1])
BASE_Q = 0.01
B = 8191
SEED = 202611212201
CASES = ("none", "daily_and_weekly")


@nb.njit(cache=True)
def maxima(model, ordered, mask_days, phase, horizons, repetitions, seed):
    location, scale, ar, df, innovation_scale, volatility = model
    omega, alpha, beta = volatility
    unconditional = omega / (1 - alpha - beta)
    _, _, rank_mean, rank_std = loss_scales(ordered)
    horizon = horizons[-1]
    h = np.zeros(len(ar))
    out = np.zeros((repetitions, len(horizons)))
    np.random.seed(seed)
    for rep in range(repetitions):
        h[:] = 0
        variance = unconditional
        state, record = 0.0, 0.0
        day_block, cut = 0, 0
        for tick in range(-200, horizon):
            shock = np.sqrt(variance) * innovation_scale * np.random.standard_t(df)
            variance = omega + alpha * shock**2 + beta * variance
            value = shock
            for lag in range(len(ar)):
                value += ar[lag] * h[lag]
            for lag in range(len(ar) - 1, 0, -1):
                h[lag] = h[lag - 1]
            if len(ar):
                h[0] = value
            if tick < 0:
                continue
            hour = (phase + tick) % 24
            if tick == 0 or hour == 0:
                day_block = np.random.randint(len(mask_days))
            if mask_days[day_block, hour]:
                r = abs(location[hour] + scale[hour] * value)
                u = np.searchsorted(ordered, r, side="right") / len(ordered)
                state = max(0.0, state + (u - rank_mean) / rank_std - 0.10)
                record = max(record, state)
            if tick + 1 == horizons[cut]:
                out[rep, cut] = record
                cut += 1
    return out


def parameters(model):
    return model.location, model.scale, model.ar, model.innovation_df, model.innovation_scale, model.volatility


def run_job(task, *, extended=False):
    scenario, seed, n, resamples, trials_null, trials_scale, cycle_aligned = task
    family_seed = SEED + 433 if extended else SEED
    case = CASES[scenario]
    initial_rng = np.random.default_rng(np.random.SeedSequence([family_seed, scenario, seed, 0]))
    phase = int(initial_rng.integers(168))
    length = max(EXTENDED_NS if extended else NS)
    axis = np.arange(phase - length, phase, dtype=np.int64)
    _, past = synthetic_series(initial_rng, geometry(case), 0, length, phase - length, {"kind": "null"})
    location, scale = calendar(case, axis, "null")
    reference = np.where(availability(initial_rng, length), location + scale * past, np.nan)[-n:]
    axis = axis[-n:]
    result = []
    start = time.perf_counter()
    try:
        profile = fit_profile(axis, reference, cycle_aligned=cycle_aligned)
        clean = profile.apply(axis, reference)
        estimated = fit_null(clean, int(axis[0] % 24), garch=True)
    except ValueError as failure:
        return [
            {
                "case": case,
                "reference": seed,
                "n": n,
                "status": str(failure),
                "split": "aligned" if cycle_aligned else "fractional",
            }
        ]
    present = np.isfinite(clean)
    ranks = np.sort(np.abs(clean[present]))
    days = daily_mask_blocks(present, int(axis[0] % 24))
    rng = np.random.default_rng(np.random.SeedSequence([family_seed, scenario, seed, n, 1]))
    previous = maxima(parameters(estimated), ranks, days, phase, HORIZONS, resamples, rng.integers(2**32))
    runtime = time.perf_counter() - start
    desired = np.vstack((np.full(len(HORIZONS), BASE_Q), BASE_Q * HORIZONS / 720.0))
    extreme_ranks = np.floor(desired * (resamples + 1)).astype(int)
    if (extreme_ranks < 1).any():
        raise ValueError("Bootstrap budget does not resolve this local level")
    limits = np.sort(previous, axis=0)[-extreme_ranks, np.arange(len(HORIZONS))]
    future_axis = phase + np.arange(H_MAX)
    center, spread = profile.parameters(future_axis)
    future_loc, future_scale = calendar(case, future_axis, "null")
    calendar_hours = np.arange(H_MAX)[:, None, None]
    for mode, trials, family in (("null", trials_null, 2), ("scale", trials_scale, 3)):
        rng = np.random.default_rng(np.random.SeedSequence([family_seed, scenario, seed, family]))
        hit = np.full((trials, *limits.shape), H_MAX, dtype=np.int16)
        for trial in range(trials):
            _, errors = synthetic_series(rng, geometry(case), 0, H_MAX, phase, {"kind": "null"})
            if mode == "scale":
                errors[TAU:] *= 1.5
            found = availability(rng, H_MAX)
            future = np.where(found, (future_loc + future_scale * errors - center) / spread, np.nan)
            score = observed_paths(ranks, future)[:, 0]
            cross = (score[:, None, None] > limits) & (calendar_hours < HORIZONS)
            hit[trial] = np.where(cross.any(axis=0), cross.argmax(axis=0), H_MAX)
        tau = TAU if mode == "scale" else 0
        for budget, name in enumerate(("per_period", "per_30_days")):
            for index, h in enumerate(HORIZONS):
                first = hit[:, budget, index]
                timely = (tau <= first) & (first < h)
                alarm = int(timely.sum())
                upper = float(beta.ppf(0.95, alarm + 1, trials - alarm)) if alarm < trials else 1
                result.append(
                    {
                        "case": case,
                        "reference": seed,
                        "n": n,
                        "h": int(h),
                        "phase": phase,
                        "status": "ok",
                        "split": "aligned" if cycle_aligned else "fractional",
                        "usable_ref": int(present.sum()),
                        "mode": mode,
                        "budget": name,
                        "q": desired[budget, index],
                        "location_periods": "+".join(map(str, profile.location_periods)),
                        "scale_periods": "+".join(map(str, profile.scale_periods)),
                        "threshold": limits[budget, index],
                        "trials": trials,
                        "alarm": alarm,
                        "actual": alarm / trials,
                        "upper": upper,
                        "detected_by_720": float((timely & (first < 720)).mean()),
                        "delay": np.median(first[timely] - tau) if alarm and tau else None,
                        "calibration_seconds": runtime,
                    }
                )
    print(case, seed, n, "complete", flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--extend", action="store_true")
    args = parser.parse_args()
    settings = (399, 100, 30) if args.smoke else (B, 12000, 1000)
    sizes = EXTENDED_NS if args.extend else NS
    cases = (1,) if args.extend else tuple(range(len(CASES)))
    tasks = [
        (case, seed, n, *settings, aligned)
        for case in cases
        for seed in range(1 if args.smoke else 6)
        for n in sizes
        for aligned in ((False, True) if args.extend else (False,))
    ]
    output = ROOT / "results"
    output.mkdir(exist_ok=True)
    fn = partial(run_job, extended=args.extend)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        data = pd.DataFrame(row for records in pool.map(fn, tasks) for row in records)
    label = "calendar-extended" if args.extend else "reference-horizon"
    stem = f"{label}-smoke" if args.smoke else label
    data.to_csv(output / f"{stem}.csv", index=False)


if __name__ == "__main__":
    main()
