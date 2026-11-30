"""Replay weak hydraulic faults and physically later cycles with frozen banks."""

import argparse
import hashlib
import json
import sys
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.stats import beta, wasserstein_distance

from fleetcal.period import empirical_tail, strict_threshold

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT.parent / name) for name in ("E36-hydraulic-distribution-scores", "E05J-real-score-transfer")]
from benchmark_ks import distances
from hydraulic_cycles import ARCHIVE, EXPECTED, SENSORS, H
from replay_distribution import CHECKPOINTS, cusum_path, first_flag, group_paths, phase_residuals

SEEDS = (371071, 371072)
CASES = {"valve": (1, (100, 90, 80)), "pump": (2, (0, 1, 2)), "accumulator": (3, (130, 115, 100))}
LEVEL = 0.05


def load():
    with ARCHIVE.open("rb") as handle:
        if hashlib.file_digest(handle, "sha256").hexdigest() != EXPECTED:
            raise ValueError("Unexpected UCI hydraulic ZIP checksum")
    with ZipFile(ARCHIVE) as archive:
        labels = np.loadtxt(archive.open("profile.txt"), dtype=np.int64)
        data = {}
        for sensor in SENSORS:
            raw = np.loadtxt(archive.open(f"{sensor}.txt"))
            data[sensor] = raw.reshape(len(labels), H, -1).mean(axis=-1)
    if any(not np.isfinite(values).all() for values in data.values()):
        raise ValueError("Unexpected non-finite telemetry")
    return labels, data


def setting_indices(labels, target, levels):
    settings = sorted({tuple(row[:4]) for row in labels if row[4] == 0 and row[target] == levels[0]})
    others = [j for j in range(4) if j != target]
    contexts = np.array(settings)[:, others]
    rows = np.empty((2, len(levels), len(settings)), dtype=int)
    for j, level in enumerate(levels):
        for i, context in enumerate(contexts):
            mask = (labels[:, others] == context).all(axis=1) & (labels[:, target] == level) & (labels[:, 4] == 0)
            indices = np.flatnonzero(mask)
            if len(indices) < 2:
                raise ValueError("Missing first and last physical cycle at a target setting")
            rows[:, j, i] = indices[[0, -1]]
    if not np.all(rows[0] < rows[1]) or len(np.unique(rows)) != rows.size:
        raise ValueError("Physical cycles must be distinct within a case")
    return contexts, rows


def w1(reference, windows):
    flat = windows.reshape(-1, windows.shape[-1])
    scale = max(float(reference.std()), 1e-12)
    return np.array([wasserstein_distance(reference, row) / scale for row in flat]).reshape(windows.shape[:-1])


def score_paths(values, fit, times):
    started = perf_counter()
    residual = phase_residuals(values, fit)
    training = residual[0, fit]
    flat = training.ravel()
    windows = np.lib.stride_tricks.sliding_window_view(residual, 10, axis=-1)[..., CHECKPOINTS - 10, :]
    times["preparation"] += perf_counter() - started

    started = perf_counter()
    cusum = cusum_path(residual, flat)[..., CHECKPOINTS - 1]
    times["cusum"] += perf_counter() - started
    started = perf_counter()
    means = windows.mean(axis=-1)
    times["mean"] += perf_counter() - started
    started = perf_counter()
    ks = distances(flat, windows)
    times["ks"] += perf_counter() - started
    started = perf_counter()
    pooled_w1 = w1(flat, windows)
    times["w1"] += perf_counter() - started

    started = perf_counter()
    refs = np.stack([training[:, stop - 10 : stop].ravel() for stop in CHECKPOINTS])
    phase_w1 = np.stack([w1(ref, windows[..., i, :]) for i, ref in enumerate(refs)], axis=-1)
    times["phase_w1"] += perf_counter() - started
    started = perf_counter()
    phase_mean = np.abs(means - refs.mean(axis=-1)) / np.maximum(refs.std(axis=-1), 1e-12)
    times["phase_mean"] += perf_counter() - started
    return {"cusum": cusum, "mean": means, "ks": ks, "w1": pooled_w1, "phase_w1": phase_w1, "phase_mean": phase_mean}


def rank(paths, rows, fit, targets, evaluated, seed, case, detector):
    scopes = [("group", "installation", group_paths(paths, fit), (LEVEL, 0.10, 0.20))]
    scopes.extend(("local", name, paths[..., i], (LEVEL, LEVEL / len(SENSORS))) for i, name in enumerate(SENSORS))
    for scope, unit, series, levels in scopes:
        first_norm = series[0].max(axis=1)
        for target in evaluated:
            comparison = targets[targets != target]
            bank = sorted(first_norm[comparison].tolist())
            for i, path in enumerate(series[:, target]):
                state = i % rows.shape[1]
                repetition = i // rows.shape[1]
                p = empirical_tail(bank, float(path.max()))
                for level in levels:
                    cutoff = strict_threshold(bank, level)
                    alarm_at = first_flag(path > cutoff, CHECKPOINTS)
                    assert (alarm_at is not None) == (p <= level)
                    yield {
                        "seed": seed,
                        "case": case,
                        "detector": detector,
                        "scope": scope,
                        "unit": unit,
                        "level": level,
                        "state": state,
                        "sample": ("first", "last")[repetition],
                        "setting": target,
                        "row": int(rows[repetition, state, target]),
                        "bank": len(bank),
                        "tail": p,
                        "available": bool(np.isfinite(cutoff)),
                        "alarm_at": alarm_at,
                    }


def run(labels, data, output, smoke):
    timing, partitions, records = [], [], []
    for case, (column, states) in CASES.items():
        contexts, rows = setting_indices(labels, column, states)
        n = len(contexts)
        for seed in SEEDS[:1] if smoke else SEEDS:
            permutation = np.random.default_rng(seed).permutation(n)
            fit, targets = permutation[:8], permutation[8:]
            evaluated = targets[:3] if smoke else targets
            times = dict.fromkeys(("preparation", "cusum", "mean", "ks", "w1", "phase_w1", "phase_mean"), 0.0)
            paths = [score_paths(data[sensor][rows].reshape(-1, n, H), fit, times) for sensor in SENSORS]
            started = perf_counter()
            for key in paths[0]:
                joint = np.stack([path[key] for path in paths], axis=-1)
                records.extend(rank(joint, rows, fit, targets, evaluated, seed, case, key))
            times["rank"] = perf_counter() - started
            timing.append({"case": case, "seed": seed, **times})
            partitions.append({"case": case, "seed": seed, "fit": fit.tolist(), "test": targets.tolist()})
            print(f"{case} {seed}: {n} settings, {len(evaluated)} evaluated", flush=True)
        np.savez_compressed(output / f"roles-{case}.npz", rows=rows, contexts=contexts, states=states)
    return pd.DataFrame(records), pd.DataFrame(timing), partitions


def summaries(result):
    group = result.loc[result.scope.eq("group")]
    summary = (
        group.assign(flag=group.alarm_at.notna(), capped_s=group.alarm_at.fillna(H))
        .groupby(["case", "seed", "detector", "sample", "level", "state"], as_index=False)
        .agg(
            cycles=("flag", "size"),
            available=("available", "sum"),
            flags=("flag", "sum"),
            median_flag_s=("alarm_at", "median"),
            mean_capped_s=("capped_s", "mean"),
        )
    )
    flagged, cycles = summary["flags"], summary["cycles"]
    summary["idealized_iid_upper_95"] = np.where(flagged.eq(cycles), 1, beta.ppf(0.95, flagged + 1, cycles - flagged))
    first = summary.loc[summary["sample"].eq("first") & summary.state.eq(0)]
    assert (first["flags"] <= np.floor(first.level * first.cycles)).all() or first.cycles.max() <= 3
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    output = ROOT / "results" / ("smoke" if args.smoke else "full")
    output.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    labels, data = load()
    loading = perf_counter() - started
    cusum_path(np.ones((3, 2, H)), np.ones(2 * H))
    ranks, timing, partitions = run(labels, data, output, args.smoke)
    ranks.to_csv(output / "ranks.csv.gz", index=False)
    timing.to_csv(output / "timing.csv", index=False)
    summaries(ranks).to_csv(output / "summary.csv", index=False)
    manifest = {"loading_seconds": loading, "partitions": partitions, "archive_sha256": EXPECTED}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
