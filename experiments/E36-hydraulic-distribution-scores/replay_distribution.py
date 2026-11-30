"""Compare calibrated detector scores on coupled physical cycles at the same error budget."""

import argparse
import json
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
import scipy
from scipy.stats import ks_2samp, wasserstein_distance

from fleetcal.period import empirical_tail, strict_threshold

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E05J-real-score-transfer"))
from hydraulic_cycles import COOLING, SENSORS, H, detector_paths, load

SEEDS = (361071, 361072)
CHECKPOINTS = np.arange(10, H + 1, 5)
EVERY_TICK = np.arange(1, H + 1)
LEVEL = 0.05


def phase_residuals(values, fit):
    sample = values[0, fit]
    median = np.median(sample, axis=0)
    residual = sample - median
    low, high = np.quantile(residual, [0.25, 0.75], axis=0)
    pooled = np.quantile(residual, [0.25, 0.75])
    iqr = np.maximum(high - low, max(1e-10, 0.10 * (pooled[1] - pooled[0])))
    return np.abs((values - median) / iqr)


def cusum_path(residuals, reference):
    table = np.quantile(reference, np.arange(1, 256) / 256)
    ranks = np.searchsorted(table, reference) / 256
    center, spread = float(ranks.mean()), max(float(ranks.std()), 1e-12)
    return np.array([[detector_paths(trace, table, center, spread)[0] for trace in state] for state in residuals])


def distribution_paths(residuals, reference, timings):
    windows = np.lib.stride_tricks.sliding_window_view(residuals, 10, axis=-1)[..., CHECKPOINTS - 10, :]
    started = perf_counter()
    mean = windows.mean(axis=-1)
    timings["mean_s"] += perf_counter() - started
    started = perf_counter()
    flat = windows.reshape(-1, windows.shape[-1])
    ks_values = np.array([ks_2samp(reference, window, method="exact")[:2] for window in flat])
    timings["ks_s"] += perf_counter() - started
    started = perf_counter()
    ref_sd = max(float(reference.std()), 1e-12)
    w1 = np.array([wasserstein_distance(reference, window) for window in flat]) / ref_sd
    timings["w1_s"] += perf_counter() - started
    shape = windows.shape[:-1]
    return {
        "mean": mean,
        "ks": ks_values[:, 0].reshape(shape),
        "w1": w1.reshape(shape),
        "ks_p": ks_values[:, 1].reshape(shape),
    }


def group_paths(paths, fit):
    fit_peaks = paths[0, fit].max(axis=1)
    med = np.median(fit_peaks, axis=0)
    upper = np.quantile(fit_peaks, 0.90, axis=0)
    scale = np.maximum(upper - med, np.maximum(np.abs(med) * 0.1, 1e-12))
    return ((paths - med) / scale).max(axis=-1)


def first_flag(mask, scheduled):
    if mask.any():
        return int(scheduled[np.flatnonzero(mask)[0]])
    return None


def rank_decisions(paths, fit, candidates, evaluated, scheduled, sensor, seed, detector):
    scopes = [("group", "installation", group_paths(paths, fit), (LEVEL, 0.10, 0.20))]
    scopes.extend(("local", name, paths[..., j], (LEVEL, LEVEL / len(sensor))) for j, name in enumerate(sensor))
    for scope, unit, series, levels in scopes:
        for item in evaluated:
            members = candidates[candidates != item]
            bank = sorted(series[0, members].max(axis=1).tolist())
            for state, efficiency in enumerate(COOLING):
                path = series[state, item]
                tail = empirical_tail(bank, float(path.max()))
                for level in levels:
                    cutoff = strict_threshold(bank, level)
                    alarm_at = first_flag(path > cutoff, scheduled)
                    assert (alarm_at is not None) == (tail <= level)
                    yield {
                        "seed": seed,
                        "detector": detector,
                        "scope": scope,
                        "unit": unit,
                        "level": level,
                        "cooler": efficiency,
                        "setting": item,
                        "bank": len(bank),
                        "tail": tail,
                        "available": bool(np.isfinite(cutoff)),
                        "alarm_at": alarm_at,
                    }


def native_decisions(scores, evaluated, seed):
    p = scores["ks_p"].min(axis=-1)
    w1 = scores["w1"].max(axis=-1)
    for item in evaluated:
        for state, efficiency in enumerate(COOLING):
            cases = (
                ("ks_feature_bonf", p[state, item] <= LEVEL / len(SENSORS)),
                ("ks_feature_time_bonf", p[state, item] <= LEVEL / (len(SENSORS) * len(CHECKPOINTS))),
                ("w1_fixed_010", w1[state, item] > 0.10),
            )
            for name, flag in cases:
                yield {
                    "seed": seed,
                    "detector": name,
                    "cooler": efficiency,
                    "setting": item,
                    "alarm_at": first_flag(flag, CHECKPOINTS),
                }


def run_split(data, seed, smoke):
    order = np.random.default_rng(seed).permutation(48)
    fit, targets = order[:8], order[8:]
    evaluated = targets[:3] if smoke else targets
    timings = {key: 0.0 for key in ("phase_s", "cusum_s", "mean_s", "ks_s", "w1_s")}
    channels = []
    for values in data.values():
        started = perf_counter()
        residual = phase_residuals(values, fit)
        ref = residual[0, fit].ravel()
        timings["phase_s"] += perf_counter() - started
        started = perf_counter()
        cusum = cusum_path(residual, ref)
        timings["cusum_s"] += perf_counter() - started
        paths = distribution_paths(residual, ref, timings)
        channels.append(dict(cusum=cusum, cusum_grid=cusum[..., CHECKPOINTS - 1], **paths))
    scores = {kind: np.stack([channel[kind] for channel in channels], axis=-1) for kind in channels[0]}
    started = perf_counter()
    ranked = []
    for detector in ("cusum", "cusum_grid", "mean", "ks", "w1"):
        scheduled = EVERY_TICK if detector == "cusum" else CHECKPOINTS
        ranked.extend(rank_decisions(scores[detector], fit, targets, evaluated, scheduled, SENSORS, seed, detector))
    timings["calibration_and_rank_s"] = perf_counter() - started
    return ranked, list(native_decisions(scores, evaluated, seed)), timings, fit, targets, scores


def summarize(frame):
    keys = ["seed", "detector", "cooler"]
    return (
        frame.assign(flag=frame.alarm_at.notna(), time_to_flag_or_end=frame.alarm_at.fillna(H))
        .groupby(keys, as_index=False)
        .agg(
            cycles=("flag", "count"),
            flags=("flag", "sum"),
            median_flag_s=("alarm_at", "median"),
            mean_capped_s=("time_to_flag_or_end", "mean"),
        )
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    out = ROOT / "results" / ("smoke" if args.smoke else "full")
    out.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    data = load()
    load_seconds = perf_counter() - started
    assert tuple(data) == SENSORS and all(np.isfinite(a).all() for a in data.values())
    started = perf_counter()
    detector_paths(np.ones(10), np.arange(255) / 256, 0.5, 0.25)
    warmup = perf_counter() - started
    records, native, timings, splits = [], [], [], []
    for seed in SEEDS[:1] if args.smoke else SEEDS:
        ranked, conventions, cost, fit, test, scores = run_split(data, seed, args.smoke)
        records.extend(ranked)
        native.extend(conventions)
        timings.append({"seed": seed, **cost})
        splits.append({"seed": seed, "fit": fit.tolist(), "loo": test.tolist()})
        np.savez_compressed(out / f"scores-{seed}.npz", **scores)
        print(f"{seed}: {len(ranked):,} ranks, {len(conventions)} diagnostic decisions", flush=True)
    ranked = pd.DataFrame(records)
    conventional = pd.DataFrame(native)
    ranked.to_csv(out / "ranks.csv.gz", index=False)
    conventional.to_csv(out / "conventions.csv", index=False)
    group = ranked.loc[ranked.scope.eq("group") & ranked.level.eq(LEVEL)]
    summary = summarize(pd.concat((group, conventional), ignore_index=True))
    if not args.smoke:
        assert (
            summary.loc[
                summary.detector.isin(("cusum", "cusum_grid", "mean", "ks", "w1")) & summary.cooler.eq(100), "flags"
            ]
            <= 2
        ).all()
    summary.to_csv(out / "summary.csv", index=False)
    pd.DataFrame(timings).to_csv(out / "timing.csv", index=False)
    metadata = {
        "splits": splits,
        "load_seconds": load_seconds,
        "warmup_seconds": warmup,
        "numpy": np.__version__,
        "scipy": scipy.__version__,
    }
    (out / "manifest.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
