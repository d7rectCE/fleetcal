"""Compare raw and wind-conditioned evidence at the same CARE C KSWIN flags."""

import argparse
import hashlib
import json
import runpy
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from scipy.stats import wasserstein_distance

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
NATIVE = runpy.run_path(str(EXPERIMENTS / "E55-kswin-candidate-transfer/native_replay.py"))
RANK = runpy.run_path(str(EXPERIMENTS / "E49-native-score-significance/replay.py"))["bank_and_tails"]
DATA = EXPERIMENTS / "E13-care-field-horizons/input"
INDEX = EXPERIMENTS / "E05J-real-score-transfer/input/care/Wind Farm C/event_info.csv"
INPUTS = ["power_6_avg", "wind_speed_236_avg"]
HOUR = pd.Timedelta(hours=1)
DAY = 24
FIT = 90 * DAY
LEVELS = (0.01, 0.05, 0.10)
METHODS = ("native_rank", "corridor", "raw", "wind")
SEED = 75600
RESAMPLE = (75601, 75602)


def load_hourly(meta):
    path = DATA / f"{int(meta.event_id)}.csv.gz"
    saved = json.loads(path.with_suffix(".json").read_text(encoding="utf8"))
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != saved["sha256"]:
            raise ValueError(f"Episode {meta.event_id}: checksum mismatch")
    columns = ["time_stamp", "asset_id", "id", "train_test", "status_type_id", *INPUTS]
    data = pd.read_csv(path, usecols=columns, parse_dates=["time_stamp"]).set_index("time_stamp")
    if len(data) != saved["rows"] or not data.index.is_unique or not data.index.is_monotonic_increasing:
        raise ValueError(f"Episode {meta.event_id}: invalid grid or length")
    if data.asset_id.nunique() != 1 or int(data.asset_id.iloc[0]) != meta.asset_id:
        raise ValueError(f"Episode {meta.event_id}: inconsistent asset")
    onset, end = pd.Timestamp(meta.event_start), pd.Timestamp(meta.event_end)
    for instant, row_id in ((onset, meta.event_start_id), (end, meta.event_end_id)):
        if instant not in data.index or data.loc[instant, "id"] != row_id:
            raise ValueError(f"Episode {meta.event_id}: label time disagrees with row ID")
    start = data.index[data.train_test.eq("prediction")][0]
    tick = pd.Timedelta(minutes=10)
    if ((data.index - start) % tick != pd.Timedelta(0)).any():
        raise ValueError(f"Episode {meta.event_id}: off-grid measurements")
    if not data.loc[data.index < start, "train_test"].eq("train").all():
        raise ValueError(f"Episode {meta.event_id}: nontrain history")
    if not data.loc[start:, "train_test"].eq("prediction").all():
        raise ValueError(f"Episode {meta.event_id}: prediction roles overlap")
    measurements = data[INPUTS].where(np.isfinite(data[INPUTS]))
    hourly = measurements.resample("h", origin=start)
    values = hourly.mean().where(hourly.count() >= 3)
    status = data.status_type_id.where(data.index < start)
    counts = (
        pd.DataFrame(
            {
                "clean": status.eq(0),
                "bad": np.isfinite(status) & status.ne(0),
                "unreported": ~np.isfinite(status),
            }
        )
        .resample("h", origin=start)
        .sum()
    )
    first = start - HOUR * ((start - data.index[0]) // HOUR)
    future_hours = (data.index[-1] + tick - start) // HOUR
    grid = pd.date_range(first, start + future_hours * HOUR, freq="h", inclusive="left")
    values = values.reindex(grid)
    counts = counts.reindex(grid, fill_value=0)
    clean = counts.clean.ge(3) & counts.bad.eq(0) & counts.unreported.eq(0)
    split = (start - first) // HOUR
    return grid, *values.to_numpy().T, clean.to_numpy(), counts.bad.gt(0).to_numpy(), split, onset, end


def day_layout(power, wind, clean, bad, split):
    offset = (-split) % DAY
    slots = (np.arange(len(power)) + offset) // DAY
    fit_start = (-offset) % DAY
    fit_stop = fit_start + FIT
    sizes = np.bincount(slots)
    pair = np.isfinite(power) & np.isfinite(wind)
    valid_pair = np.bincount(slots, weights=pair)
    clean_hours = np.bincount(slots, weights=clean)
    nonzero_status = np.bincount(slots, weights=bad)
    starts = np.arange(len(sizes)) * DAY - offset
    history = (sizes == DAY) & (starts >= max(fit_stop, split - 270 * DAY)) & (starts < split)
    allowed = np.r_[False, (sizes[:-1] == DAY) & (valid_pair[:-1] >= 18)]
    certified = history & (clean_hours >= 18) & (nonzero_status == 0)
    future = starts >= split
    test_covered = future & (sizes == DAY) & (valid_pair >= 18)
    fit = pair & clean & (np.arange(len(power)) >= fit_start) & (np.arange(len(power)) < min(fit_stop, split))
    return slots, allowed, certified, test_covered, fit


def power_curve(power, wind, fit):
    residual = np.full(len(power), np.nan)
    if fit.sum() < 0.60 * FIT:
        return residual, np.nan, (np.nan, np.nan)
    center = np.median(power[fit])
    bins = np.searchsorted([4, 7, 10, 13], wind, side="right")
    for k in range(5):
        members = fit & (bins == k)
        n = int(members.sum())
        if n >= 24:
            selected = np.isfinite(wind) & np.isfinite(power) & (bins == k)
            expected = center + n / (n + 150) * (np.median(power[members]) - center)
            residual[selected] = power[selected] - expected
    return residual, center, np.quantile(power[fit], [0.05, 0.95])


def evidence(power, residual, indices, bounds):
    statistics = np.full((3, len(indices)), np.nan)
    for j, stop in enumerate(indices + 1):
        middle, begin = stop - DAY, stop - 4 * DAY
        if begin < 0:
            continue
        prior = np.isfinite(residual[begin:middle])
        recent = np.isfinite(residual[middle:stop])
        if prior.sum() < 54 or recent.sum() < 18:
            continue
        before, after = power[begin:middle][prior], power[middle:stop][recent]
        statistics[:, j] = (
            (np.maximum(bounds[0] - after, 0) + np.maximum(after - bounds[1], 0)).mean(),
            wasserstein_distance(before, after),
            wasserstein_distance(residual[begin:middle][prior], residual[middle:stop][recent]),
        )
    return statistics


def smoke():
    power = np.r_[np.ones(72), np.full(24, 2.0), 100.0]
    np.testing.assert_array_equal(evidence(power, power, np.array([95]), (0, 1.5))[:, 0], [0.5, 1.0, 1.0])
    slots, allowed, certified, covered, _ = day_layout(
        np.ones(199), np.ones(199), np.ones(199, bool), np.zeros(199, bool), 125
    )
    assert slots[124] + 1 == slots[125] and not certified.any() and covered.sum() == 3 and not allowed[0]
    _, allowed, _, _, _ = day_layout(np.ones(50), np.ones(50), np.ones(50, bool), np.zeros(50, bool), 20)
    np.testing.assert_array_equal(allowed, [False, False, True])
    _, tails = RANK(
        np.array([4, 4, 5, 0]),
        np.array([1, 2, 2, 3]),
        np.array([False, True, True, True]),
        np.array([False, True, False, False]),
    )
    np.testing.assert_array_equal(tails, [1, 1, 0.5, 1])


def episode(meta):
    start = perf_counter()
    grid, power, wind, clean, bad, split, onset, end = load_hourly(meta)
    read_seconds = perf_counter() - start
    indices, input_score, native_seconds = NATIVE["replay"](power, SEED)
    start = perf_counter()
    slots, allowed, certified, covered, fit = day_layout(power, wind, clean, bad, split)
    residual, center, bounds = power_curve(power, wind, fit)
    features = evidence(power, residual, indices, bounds)
    pre_rank_seconds = perf_counter() - start
    common = np.isfinite(features).all(axis=0)
    inputs = (np.where(common, input_score, np.nan), *features)
    slots_at_flags = slots[indices]
    times = grid[indices] + HOUR
    late = indices >= split
    early = late & (times > onset) & (times <= min(end, onset + 168 * HOUR))
    event = late & (times > onset) & (times <= end)
    meta_keys = {"episode": int(meta.event_id), "asset": int(meta.asset_id), "label": meta.event_label}
    candidates = pd.DataFrame(
        {
            **meta_keys,
            "hour": indices,
            "time": times,
            "day": slots_at_flags,
            "native_score": input_score,
            "prediction": late,
            "covered_day": covered[slots_at_flags],
            "early": early,
            "within_label_interval": event,
        }
    )
    notes = []
    estimates = {}
    reference_days = {}
    start = perf_counter()
    for name, statistic in zip(METHODS, inputs, strict=True):
        bank, ranks = RANK(statistic, slots_at_flags, allowed, certified)
        candidates[f"statistic_{name}"] = statistic
        candidates[f"rank_{name}"] = ranks
        reference_days[name] = len(bank)
        estimates[name] = ranks
        notes.append(
            {
                **meta_keys,
                "method": name,
                "bank_days": len(bank),
                "nonempty_days": int(np.isfinite(bank).sum()),
                "rank_floor": 1 / (len(bank) + 1) if len(bank) else np.nan,
                "possible_0_05_by_size": len(bank) >= 19,
                "possible_0_0005_by_size": len(bank) >= 1999,
            }
        )
    rank_seconds = perf_counter() - start
    size = reference_days["wind"]
    candidates["status_at_0_05"] = np.select(
        [~allowed[slots_at_flags], ~common, size == 0, size < 19],
        ["previous_day_uncovered", "unsupported_window", "empty_bank", "bank_too_small"],
        default="estimated",
    )
    measures = []
    native_on_covered = late & covered[slots_at_flags]
    for name, ranks in (("native", np.zeros(len(indices))), *estimates.items()):
        for level in (None,) if name == "native" else LEVELS:
            accepted = late if level is None else late & (ranks <= level)
            available = late if level is None else late & np.isfinite(ranks) & (reference_days[name] + 1 >= 1 / level)
            early_flags = times[early & accepted]
            measures.append(
                {
                    **meta_keys,
                    "method": name,
                    "level": level,
                    "covered_days": int(covered.sum()),
                    "flagged_covered_days": len(np.unique(slots_at_flags[accepted & covered[slots_at_flags]])),
                    "native_covered_candidates": int(native_on_covered.sum()),
                    "estimable_covered_candidates": int((available & native_on_covered).sum()),
                    "late_flags": int(accepted.sum()),
                    "early_flags": len(early_flags),
                    "full_interval_flags": int((accepted & event).sum()),
                    "delay_hours": (early_flags[0] - onset) / HOUR if len(early_flags) else np.nan,
                    "early_observed_hours": int(
                        (
                            np.isfinite(power) & (grid + HOUR > onset) & (grid + HOUR <= min(end, onset + 168 * HOUR))
                        ).sum()
                    ),
                }
            )
    diagnosed = certified[slots] & clean & np.isfinite(power) & np.isfinite(wind)
    paired = diagnosed & np.isfinite(residual)
    diagnostics = {
        **meta_keys,
        "fit_observations": int(fit.sum()),
        "diagnostic_pairs": int(paired.sum()),
        "diagnostic_available": int(diagnosed.sum()),
        "raw_error_sum": float(np.abs(power[paired] - center).sum()),
        "wind_error_sum": float(np.abs(residual[paired]).sum()),
        "train_hours": split,
        "prediction_hours": len(power) - split,
        "prediction_observed_power": int(np.isfinite(power[split:]).sum()),
        "native_update_count": int(np.isfinite(power).sum()),
        "load_seconds": read_seconds,
        "native_seconds": native_seconds,
        "context_and_evidence_seconds": pre_rank_seconds,
        "rank_seconds": rank_seconds,
    }
    return candidates, notes, measures, diagnostics


def aggregates(measures):
    rows = []
    for (method, level), frame in measures.groupby(["method", "level"], dropna=False, sort=False):
        normal = frame[frame.label.eq("normal")]
        anomaly = frame[frame.label.eq("anomaly")]
        by_asset = normal.groupby("asset")[["flagged_covered_days", "covered_days"]].sum().to_numpy()
        hit = frame.early_flags.gt(0)
        reference = measures[measures.method.eq("native")].set_index("episode").early_flags.gt(0)
        for seed in RESAMPLE:
            generator = np.random.default_rng(seed)
            samples = generator.integers(0, len(by_asset), size=(4000, len(by_asset)))
            count, total = by_asset[samples].sum(axis=1).T
            low, high = np.quantile(count[total > 0] / total[total > 0], [0.025, 0.975])
            rows.append(
                {
                    "method": method,
                    "level": level,
                    **{
                        name: int(normal[name].sum())
                        for name in (
                            "covered_days",
                            "flagged_covered_days",
                            "native_covered_candidates",
                            "estimable_covered_candidates",
                        )
                    },
                    "normal_episodes": len(normal),
                    "normal_episodes_with_flag": int(normal.late_flags.gt(0).sum()),
                    "test_flags": int(frame.late_flags.sum()),
                    "anomaly_episodes": len(anomaly),
                    "early_hits": int((frame.label.eq("anomaly") & hit).sum()),
                    "native_early_hits": int(reference.reindex(anomaly.episode).sum()),
                    "full_hits": int(anomaly.full_interval_flags.gt(0).sum()),
                    "median_delay_hours": anomaly.delay_hours.median(),
                    "seed": seed,
                    "asset_low": low,
                    "asset_high": high,
                }
            )
    return pd.DataFrame(rows)


def plot(summary, output):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = summary[summary.seed.eq(RESAMPLE[0]) & (summary.level.eq(0.05) | summary.method.eq("native"))]
    labels = ["Штатный KSWIN", "Ранг скора", "Простой коридор", "Изменение мощности", "Изменение остатка по ветру"]
    _, axes = plt.subplots(1, 2, figsize=(11, 4.1), layout="constrained")
    rates = 100 * rows.flagged_covered_days / rows.covered_days
    for ax, values, title, fmt in (
        (axes[0], rates, "Штатные сутки с флагом, %", ".1f"),
        (axes[1], rows.early_hits, "Ранние совпадения из 27", "d"),
    ):
        bars = ax.barh(labels, values, color=["#5e738b"] * 4 + ["#347969"])
        ax.set(xlabel=title, xlim=(0, max(1, max(values) * 1.18)))
        ax.bar_label(bars, labels=[format(v, fmt).replace(".", ",") for v in values], padding=4)
        ax.invert_yaxis()
        ax.grid(axis="x", alpha=0.18)
    axes[0].figure.savefig(output / "care-c-comparison.png", dpi=160, facecolor="white")
    plt.close(axes[0].figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    smoke()
    labels = pd.read_csv(INDEX, sep=";").dropna(subset=["event_id"]).sort_values("event_id")
    if (
        labels.event_label.value_counts().to_dict() != {"normal": 31, "anomaly": 27}
        or labels.event_id.duplicated().any()
    ):
        raise ValueError("unexpected episode index")
    if args.smoke:
        labels = labels.head(3)
    results = [episode(meta) for meta in labels.itertuples(index=False)]
    if args.smoke:
        print(f"Validated {len(results)} episodes", flush=True)
        return
    candidates, banks, measures, diagnostics = zip(*results, strict=True)
    output = HERE / "results"
    output.mkdir(exist_ok=True)
    episodes = pd.DataFrame([measure for rows in measures for measure in rows])
    summary = aggregates(episodes)
    pd.concat(candidates, ignore_index=True).to_csv(output / "candidates.csv", index=False)
    pd.DataFrame([bank for rows in banks for bank in rows]).to_csv(output / "banks.csv", index=False)
    episodes.to_csv(output / "episodes.csv", index=False)
    pd.DataFrame(diagnostics).to_csv(output / "diagnostics.csv", index=False)
    summary.to_csv(output / "summary.csv", index=False)
    plot(summary, output)


if __name__ == "__main__":
    main()
