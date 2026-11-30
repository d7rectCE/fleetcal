"""Chronologically replay horizon ranks on the independently published AHU books."""

import argparse
import hashlib
import json
import platform
import sys
from itertools import combinations
from pathlib import Path
from time import perf_counter

import numba
import numpy as np
import pandas as pd
from source import CHECKSUMS, load

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E20-calibrated-early-release"))
from schedule import NO_SCORE, evaluate, prefix

HORIZONS = (512, 2048, 8192)
TARGETS = ("humidity", "fan_dps")
DETECTORS = ("cusum", "ewma", "mean32")
REPEATS = 4000
SEEDS = (72100, 72101)
WARMUP = 31


def split_counts(size):
    anchor = HORIZONS[-1]
    fit, scale, bank, test = (int(fraction * size) // anchor * anchor for fraction in (0.25, 0.30, 0.70, 0.72))
    return fit, scale, bank, max(test, bank + anchor)


def center_scale(values, train):
    block = values[train]
    lower, upper = np.quantile(block, [0.25, 0.75], axis=0)
    return (values - np.median(block, axis=0)) / np.maximum(0.05, upper - lower)


def residuals(data, fit, channels):
    targets = np.column_stack([data[name] for name in channels])
    context = np.column_stack([data["fresh_temperature"], data["fresh_humidity"]])
    lag = np.concatenate((np.full((1, 2), np.nan), context[:-1]))
    common = np.isfinite(targets).all(axis=1) & np.isfinite(lag).all(axis=1)
    train = common & (data["label"] == 0) & (np.arange(len(common)) < fit)
    if train.sum() < 512:
        return {}, int(train.sum())
    standardized = (lag - lag[train].mean(axis=0)) / np.maximum(1e-6, lag[train].std(axis=0))
    x, y = standardized.T
    design = np.column_stack((np.ones(len(x)), x, y, x * x, x * y, y * y))
    model = design[train]
    penalty = np.diag([0, 10, 10, 10, 10, 10])
    beta = np.linalg.solve(model.T @ model + penalty, model.T @ targets[train])
    modeled = targets - design @ beta
    return {
        name: np.where(common[:, None], center_scale(values, train), np.nan)
        for name, values in (("median", targets), ("lag_ridge", modeled))
    }, int(train.sum())


@numba.njit(cache=True)
def score_paths(blocks):
    out = np.full((len(blocks), 3, blocks.shape[1], blocks.shape[2]), np.nan)
    for row in range(len(blocks)):
        for channel in range(blocks.shape[2]):
            positive = negative = ewma = rolling = 0.0
            consecutive = 0
            for tick in range(blocks.shape[1]):
                value = blocks[row, tick, channel]
                if not np.isfinite(value):
                    rolling = 0.0
                    consecutive = 0
                    continue
                positive = max(0.0, positive + value - 0.5)
                negative = max(0.0, negative - value - 0.5)
                ewma = 0.8 * ewma + 0.2 * value
                consecutive += 1
                rolling += value
                if consecutive > 32:
                    rolling -= blocks[row, tick - 32, channel]
                if tick >= 31:
                    out[row, 0, tick, channel] = max(positive, negative)
                    out[row, 1, tick, channel] = abs(ewma)
                if consecutive >= 32:
                    out[row, 2, tick, channel] = abs(rolling / 32)
    return out


def groups(raw, local, is_scale, normal):
    maxima = np.where(np.isfinite(local), local, NO_SCORE).max(axis=1)
    learning = is_scale & normal & (maxima > NO_SCORE).all(axis=1)
    if learning.sum() < 2:
        return np.full(raw.shape[:2], np.nan)
    center, upper = np.quantile(maxima[learning], [0.5, 0.9], axis=0)
    scale = np.maximum(upper - center, np.maximum(0.1 * np.abs(center), 1e-12))
    observed = np.isfinite(raw).all(axis=2)
    accumulated = np.maximum.accumulate(np.where(observed[:, :, None], raw, -np.inf), axis=1)
    joint = ((accumulated - center) / scale).max(axis=2)
    return prefix(np.where(observed, joint, np.nan), WARMUP, 0.8)


def outcomes(series, starts, horizon):
    actual = series[starts[:, None] + np.arange(horizon)]
    complete = np.isin(actual, (0, 1)).all(axis=1)
    normal = (actual == 0).all(axis=1)
    faulty = actual == 1
    previous = np.column_stack((series[starts - 1], actual[:, :-1]))
    transition = faulty & (previous == 0)
    # A block that starts with an already active fault has no clean onset for replay.
    has_onset = complete & transition.any(axis=1) & ((actual[:, 0] == 0) | (previous[:, 0] == 0))
    onset = np.where(has_onset, transition.argmax(axis=1), -1)
    ticks = np.arange(horizon)
    first_episode = np.logical_and.accumulate(np.where(ticks < onset[:, None], True, faulty), axis=1)
    active = first_episode & has_onset[:, None] & (ticks >= onset[:, None])
    truth = np.select([normal, has_onset], ["normal", "onset"], default="other")
    return truth, onset, active


def decision_rows(path, calendar, key, levels):
    is_bank, is_test, truth, onset, active, starts = calendar
    references = path[is_bank & (truth == "normal")]
    testing = path[is_test]
    testing_onset = onset[is_test]
    testing_truth = truth[is_test]
    values = np.where(np.isfinite(references), references, NO_SCORE).max(axis=1)
    ordered = np.sort(values)
    largest = np.where(np.isfinite(testing), testing, NO_SCORE).max(axis=1)
    tails = (len(ordered) - np.searchsorted(ordered, largest, side="left") + 1) / (len(ordered) + 1)
    for q in levels:
        available, hour, cutoff, usable = evaluate(references, testing, q)
        flag = hour > 0
        timely = flag & active[is_test][np.arange(len(hour)), np.maximum(0, hour - 1)]
        yield pd.DataFrame(
            {
                **key,
                "q": q,
                "start_row": starts[is_test],
                "test_block": np.arange(len(hour)),
                "truth": testing_truth,
                "available": available,
                "flag": flag,
                "first_tick": np.where(flag, hour - 1, -1),
                "timely": timely,
                "early": flag & (testing_truth == "onset") & (hour - 1 < testing_onset),
                "delay": np.where(timely, hour - 1 - testing_onset, np.nan),
                "rank_tail": np.where(available, tails, np.nan),
                "cutoff": cutoff,
                "bank": len(values),
                "distinct": len(np.unique(values)),
                "bank_with_path": usable,
            }
        )


def replay(unit, data, horizons, channels, measurement_mask):
    size = len(data["label"])
    fit, scale_end, bank_end, test = split_counts(size)
    began = perf_counter()
    signals, n_fit = residuals(data, fit, channels)
    fitting = perf_counter() - began
    began = perf_counter()
    rows = []
    for horizon in horizons:
        history = np.arange(fit, bank_end, horizon)
        validation = np.arange(test, size - horizon + 1, horizon)
        if not len(history) or not len(validation):
            continue
        starts = np.concatenate((history, validation))
        is_scale = starts < scale_end
        is_bank = (starts >= scale_end) & (starts < bank_end)
        is_test = starts >= test
        truth, onset, active = outcomes(data["label"], starts, horizon)
        calendar = is_bank, is_test, truth, onset, active, starts
        for profile, series in signals.items():
            scores = score_paths(series[starts[:, None] + np.arange(horizon)])
            for d, detector in enumerate(DETECTORS):
                raw = scores[:, d]
                local = np.stack([prefix(raw[:, :, i], WARMUP, 0.8) for i in range(len(channels))], axis=2)
                paths = {channel: local[:, :, i] for i, channel in enumerate(channels)}
                if len(channels) > 1:
                    paths["group"] = groups(raw, local, is_scale, truth == "normal")
                for channel, path in paths.items():
                    key = {
                        "unit": unit,
                        "horizon": horizon,
                        "profile": profile,
                        "detector": detector,
                        "channel": channel,
                        "measurement_mask": measurement_mask,
                    }
                    levels = (0.05,) if channel == "group" else (0.025, 0.05)
                    rows.extend(decision_rows(path, calendar, key, levels))
    fields = {"fit": fit, "scale_end": scale_end, "bank_end": bank_end, "test": test, "fit_observed": n_fit}
    return rows, fields, fitting, perf_counter() - began


def intervals(eligible, select, label="flag"):
    clusters = (
        eligible.assign(
            cluster=eligible.test_block // 8,
            selected=select.astype(int),
            counted=(select & eligible[label]).astype(int),
        )
        .groupby("cluster")[["selected", "counted"]]
        .sum()
    )
    count = len(clusters)
    if count < 4:
        return [[None, None], [None, None]]
    columns = clusters.to_numpy()
    ranges = []
    for seed in SEEDS:
        draws = np.random.default_rng(seed).integers(count, size=(REPEATS, count))
        totals = columns[draws].sum(axis=1)
        keep = totals[:, 0] > 0
        ranges.append(
            np.quantile(totals[keep, 1] / totals[keep, 0], [0.025, 0.975]).tolist() if keep.any() else [None, None]
        )
    return ranges


def summarize(decisions):
    pairs, budget = [], []
    keys = ["unit", "horizon", "detector", "channel", "q", "measurement_mask"]
    for key, histories in decisions.groupby(keys):
        candidate = histories[histories.profile.eq("lag_ridge")].set_index("test_block", drop=False)
        baseline = histories[histories.profile.eq("median")].set_index("test_block")
        common = candidate.available & baseline.available
        normal = candidate.truth.eq("normal")
        faults = candidate.truth.eq("onset")
        covered_normal = common & normal
        covered_faults = common & faults
        preserved = covered_faults & candidate.timely & baseline.timely
        pairs.append(
            {
                **dict(zip(keys, key, strict=True)),
                "normal_total": int(normal.sum()),
                "normal_baseline": int((normal & baseline.available).sum()),
                "normal_candidate": int((normal & candidate.available).sum()),
                "common_normal": int(covered_normal.sum()),
                "false_baseline": int((covered_normal & baseline.flag).sum()),
                "false_candidate": int((covered_normal & candidate.flag).sum()),
                "faults_total": int(faults.sum()),
                "faults_common": int(covered_faults.sum()),
                "hits_baseline": int((covered_faults & baseline.timely).sum()),
                "hits_candidate": int((covered_faults & candidate.timely).sum()),
                "retained": int(preserved.sum()),
                "median_delta": (candidate.delay - baseline.delay)[preserved].median(),
                "early_baseline": int((covered_faults & baseline.early).sum()),
                "early_candidate": int((covered_faults & candidate.early).sum()),
                "baseline_intervals": json.dumps(intervals(baseline.assign(test_block=baseline.index), covered_normal)),
                "candidate_intervals": json.dumps(intervals(candidate, covered_normal)),
            }
        )
    selected = decisions[
        decisions.q.eq(0.025)
        & decisions.channel.isin(TARGETS)
        & decisions.truth.eq("normal")
        & decisions.measurement_mask.eq("joint")
    ]
    keys = ["unit", "horizon", "detector", "profile"]
    for key, values in selected.groupby(keys):
        periods = values.groupby("test_block").agg(available=("available", "all"), false=("flag", "sum"))
        budget.append(
            {
                **dict(zip(keys, key, strict=True)),
                "total": len(periods),
                "available": int(periods.available.sum()),
                "flags": int(periods.false.sum()),
                "flags_available": int(periods.loc[periods.available, "false"].sum()),
            }
        )
    return pd.DataFrame(pairs), pd.DataFrame(budget)


def fingerprints(data):
    return {f"sha256_{key}": hashlib.sha256(value.tobytes()).hexdigest() for key, value in data.items()}


def aligned_overlap(projections):
    for (left_id, left), (right_id, right) in combinations(projections, 2):
        first, second = left.get("sample"), right.get("sample")
        if first is None or second is None or not np.array_equal(first, second):
            continue
        for field in sorted(left.keys() & right.keys() - {"sample"}):
            x, y = left[field], right[field]
            matches = (x == y) | (np.isnan(x) & np.isnan(y))
            differs = np.flatnonzero(~matches)
            yield {
                "left": left_id,
                "right": right_id,
                "field": field,
                "rows": len(first),
                "equal_including_both_missing": int(matches.sum()),
                "both_finite": int((np.isfinite(x) & np.isfinite(y)).sum()),
                "first_mismatch_sample": first[differs[0]] if len(differs) else np.nan,
                "last_mismatch_sample": first[differs[-1]] if len(differs) else np.nan,
            }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    units = ("03",) if args.smoke else CHECKSUMS
    rows, passport, projections = [], [], []
    read = fitting = runtime = 0.0
    for unit in units:
        began = perf_counter()
        try:
            data = load(unit)
        except (OSError, ValueError) as error:
            passport.append({"unit": unit, "state": "ineligible", "reason": str(error)})
            continue
        read += perf_counter() - began
        projections.append((unit, data))
        details, split, time_fit, time_paths = replay(unit, data, HORIZONS, TARGETS, "joint")
        rows.extend(details)
        fitting += time_fit
        runtime += time_paths
        local, local_fit, time_fit, time_paths = replay(unit, data, HORIZONS, ("humidity",), "local_humidity")
        rows.extend(local)
        fitting += time_fit
        runtime += time_paths
        labels = data["label"]
        fan = data["fan_dps"]
        passport.append(
            {
                "unit": unit,
                "state": "replayed" if details else "no_fit_or_windows",
                "order": "Sample" if "sample" in data else "sheet",
                "records": len(labels),
                "normal_labels": int((labels == 0).sum()),
                "fault_labels": int((labels == 1).sum()),
                "fit_observed_humidity": local_fit["fit_observed"],
                "fan_finite": int(np.isfinite(fan).sum()),
                "fan_distinct": len(np.unique(fan[np.isfinite(fan)])),
                **split,
                **fingerprints(data),
            }
        )
    if not rows:
        raise RuntimeError(f"No eligible workbooks: {passport}")
    decisions = pd.concat(rows, ignore_index=True)
    pairs, budget = summarize(decisions)
    timings = {
        "rows": len(decisions),
        "read": read,
        "fit": fitting,
        "score_and_replay": runtime,
        "python": platform.python_version(),
    }
    if not args.smoke:
        out = ROOT / "results"
        out.mkdir(parents=True, exist_ok=True)
        for name, table in {
            "decisions.csv.gz": decisions,
            "paired.csv": pairs,
            "budget.csv": budget,
            "passport.csv": pd.DataFrame(passport),
            "overlap.csv": pd.DataFrame(aligned_overlap(projections)),
        }.items():
            table.to_csv(out / name, index=False)
        (out / "runtime.json").write_text(json.dumps(timings, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(timings))
    print([(item["unit"], item["state"]) for item in passport])


if __name__ == "__main__":
    main()
