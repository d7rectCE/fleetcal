"""Check measured forecast deterioration on the CARE C chronological holdout."""

import argparse
import json
import runpy
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from fleetcal import LossPathPolicy

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "E13-care-field-horizons"
DAY = 24
HOUR = pd.Timedelta(hours=1)
LEVEL = 0.025
MINIMUM = 18
ADDRESSES = ("power", "gearbox_oil")
SEEDS = (77501, 77502)


def load_existing():
    previous = sys.path.copy()
    sys.path.insert(0, str(SOURCE))
    try:
        return runpy.run_path(str(SOURCE / "run.py"))
    finally:
        sys.path[:] = previous


def normal_hours(file, grid):
    status = pd.read_csv(file, usecols=["time_stamp", "status_type_id"], parse_dates=["time_stamp"])
    return historical_status_hours(status.set_index("time_stamp").status_type_id, grid)


def historical_status_hours(status, grid):
    status = status.loc[status.index < grid["split"]]
    grouped = (
        pd.DataFrame(
            {
                "clean": status.eq(0),
                "other": status.notna() & status.ne(0),
                "missing": status.isna(),
            }
        )
        .resample("h", origin=grid["split"])
        .sum()
        .reindex(grid["timestamps"], fill_value=0)
    )
    return (grouped.clean.ge(3) & grouped.other.eq(0) & grouped.missing.eq(0)).to_numpy(), grouped.other.gt(
        0
    ).to_numpy()


def loss_values(values):
    return (float(value) if np.isfinite(value) else None for value in values)


def alert(calibration, values):
    monitor = calibration.start_period()
    for value in loss_values(values):
        monitor.observe(value)
    return monitor.result().alarm_at


def episode(source, meta, *, hourly=None, status_hours=None, score_losses=None, policies=None, replay_alert=alert):
    frame, split, onset, end = source["load_hourly"](meta) if hourly is None else hourly
    fit_end = source["FIT_HOURS"]
    residuals, fit_pairs = source["residuals"](frame, fit_end) if split >= fit_end else (None, 0)
    identity = {"episode": int(meta.event_id), "asset": int(meta.asset_id), "label": meta.event_label}
    metadata = {
        **identity,
        "fit_pairs": fit_pairs,
        "bank": 0,
        "available": False,
        "onset": onset.isoformat(),
        "end": end.isoformat(),
        "test_calendar_days": (len(frame) - split) // DAY,
        "test_covered_days": 0,
        "effect_status": "unavailable_reference",
        "targets": [None, None],
        "timely": [None, None],
        "endpoint_timely": [None, None],
        "delay": [None, None],
        "endpoint_delay": [None, None],
        "baseline_mae": [None, None],
        "effect_mae": [None, None],
        "effect_floor": [None, None],
    }
    if residuals is None:
        return metadata, [], []
    values = np.abs(residuals["context"][:, :2])
    if status_hours is None:
        status_hours = normal_hours(
            source["INPUT"] / f"{meta.event_id}.csv.gz", {"timestamps": frame.index, "split": frame.index[split]}
        )
    clean, other = status_hours
    finite = np.isfinite(values).all(axis=1)
    block_start = np.arange(split - DAY, max(fit_end, split - 270 * DAY) - 1, -DAY)[::-1]
    reference_rows = block_start[:, None] + np.arange(DAY)
    admitted = (
        (clean[reference_rows].sum(axis=1) >= MINIMUM)
        & (~other[reference_rows].any(axis=1))
        & (finite[reference_rows].sum(axis=1) >= MINIMUM)
    )
    reference_rows = reference_rows[admitted]
    bank = values[reference_rows]
    base = np.median(np.nanmean(bank, axis=1), axis=0) if len(bank) else np.full(2, np.nan)
    spread = np.diff(np.nanquantile(values[:fit_end], (0.25, 0.75), axis=0), axis=0).ravel()
    delta = 0.5 * np.maximum(spread, 1e-6)
    threshold = np.maximum(1.5 * base, base + delta)
    metadata.update(
        {
            "bank": len(bank),
            "test_covered_days": int(
                sum(finite[i : i + DAY].sum() >= MINIMUM for i in range(split, len(frame) - DAY + 1, DAY))
            ),
            "baseline_mae": base.tolist() if len(bank) else [None, None],
            "effect_floor": threshold.tolist() if len(bank) else [None, None],
        }
    )
    bank_rows = [
        {
            **identity,
            "start": frame.index[row[0]],
            "end_exclusive": frame.index[row[-1]] + HOUR,
            "status_hours": int(clean[row].sum()),
            "paired_hours": int(finite[row].sum()),
        }
        for row in reference_rows
    ]
    if len(bank) < 39:
        return metadata, [], bank_rows
    metadata["available"] = True
    monitored = values if score_losses is None else score_losses(frame, values, fit_end)
    if monitored.shape != values.shape or not np.array_equal(np.isfinite(monitored), np.isfinite(values)):
        raise ValueError("The loss transform changed the observation mask")
    monitor_bank = monitored[reference_rows]
    if policies is None:
        policies = (
            LossPathPolicy(DAY, range(1, DAY + 1), minimum_targets=6),
            LossPathPolicy(DAY, (DAY,), minimum_targets=MINIMUM),
        )
    main, terminal = policies
    live = [main.calibrate((loss_values(day[:, i]) for day in monitor_bank), level=LEVEL) for i in range(2)]
    final = [terminal.calibrate((loss_values(day[:, i]) for day in monitor_bank), level=LEVEL) for i in range(2)]
    test_rows = []
    monitor_times = [[], []]
    endpoint_times = [[], []]
    for index in range(split, len(frame), DAY):
        day = monitored[index : index + DAY]
        start = frame.index[index]
        days = []
        for i in range(2):
            progressive, closed = replay_alert(live[i], day[:, i]), replay_alert(final[i], day[:, i])
            if progressive is not None:
                monitor_times[i].append(start + progressive * HOUR)
            if closed is not None:
                endpoint_times[i].append(start + closed * HOUR)
            days.extend((progressive, closed))
        test_rows.append(
            {
                **identity,
                "start": start,
                "calendar_hours": len(day),
                "paired_hours": int(finite[index : index + DAY].sum()),
                "power_alert": days[0],
                "power_end": days[1],
                "gearbox_oil_alert": days[2],
                "gearbox_oil_end": days[3],
                "power_cutoff": live[0].period.threshold,
                "power_end_cutoff": final[0].period.threshold,
                "gearbox_oil_cutoff": live[1].period.threshold,
                "gearbox_oil_end_cutoff": final[1].period.threshold,
            }
        )
    if meta.event_label != "anomaly":
        metadata["effect_status"] = "normal_episode"
        return metadata, test_rows, bank_rows
    deadline = onset + DAY * HOUR
    interval = (frame.index >= onset) & ((frame.index + HOUR) <= deadline)
    interval_complete = onset >= frame.index[split] and deadline <= min(frame.index[-1] + HOUR, end)
    available = interval & finite
    metadata["effect_pairs"] = int(available.sum())
    if not interval_complete or available.sum() < MINIMUM:
        metadata["effect_status"] = "unavailable_event_window"
        return metadata, test_rows, bank_rows

    actual = values[available].mean(axis=0)
    targets = actual >= threshold
    metadata.update({"effect_status": "measured", "effect_mae": actual.tolist(), "targets": targets.tolist()})
    for name, key, collection in (
        ("timely", "delay", monitor_times),
        ("endpoint_timely", "endpoint_delay", endpoint_times),
    ):
        bits = [
            next((float((time - onset) / HOUR) for time in times if onset < time <= deadline), None)
            for times in collection
        ]
        metadata[name] = [ok and delay is not None for ok, delay in zip(targets.tolist(), bits, strict=True)]
        metadata[key] = bits
        prefix = "endpoint" if name == "endpoint_timely" else "live"
        metadata[f"{prefix}_pattern"] = [
            {
                "early": any(time <= onset for time in times),
                "late": any(time > deadline for time in times),
                "no_alert": not times,
            }
            for times in collection
        ]
    return metadata, test_rows, bank_rows


def clustered_interval(counts, denominators):
    counts = np.asarray(counts)
    denominators = np.asarray(denominators)
    if len(counts) < 4 or not denominators.sum() or not counts.sum():
        return [None for _ in SEEDS]
    intervals = []
    for seed in SEEDS:
        sampled = np.random.default_rng(seed).integers(0, len(counts), size=(4000, len(counts)))
        sides = counts[sampled].sum(axis=1) / denominators[sampled].sum(axis=1)
        intervals.append(np.quantile(sides, (0.025, 0.975)).tolist())
    return intervals


def summary(episodes, decision):
    normal = [e for e in episodes if e["label"] == "normal"]
    anomalous = [e for e in episodes if e["label"] == "anomaly"]
    confidence = {mode: {} for mode in ("live", "terminal")}
    if decision.empty:
        test = decision
        totals = {key: 0 for key in ("power_alert", "gearbox_oil_alert", "power_end", "gearbox_oil_end")}
    else:
        test = decision.loc[
            decision.label.eq("normal") & decision.calendar_hours.eq(DAY) & decision.paired_hours.ge(MINIMUM)
        ]
        totals = {
            key: int(test[key].notna().sum())
            for key in ("power_alert", "gearbox_oil_alert", "power_end", "gearbox_oil_end")
        }
        by_asset = test.groupby("asset")
        sizes = by_asset.size()
        for mode, suffix in (("live", "alert"), ("terminal", "end")):
            counts = by_asset[[f"{model}_{suffix}" for model in ADDRESSES]].count()
            for model in ADDRESSES:
                confidence[mode][model] = clustered_interval(counts[f"{model}_{suffix}"], sizes)
            confidence[mode]["total"] = clustered_interval(counts.sum(axis=1), sizes)

    partial = {}
    for label in ("all", "normal"):
        rows = decision
        if not rows.empty:
            rows = rows.loc[rows.calendar_hours.ne(DAY)]
            if label == "normal":
                rows = rows.loc[rows.label.eq("normal")]
        partial[label] = {
            "days": len(rows),
            "with_6_pairs": int(rows.paired_hours.ge(6).sum()) if len(rows) else 0,
            "with_18_pairs": int(rows.paired_hours.ge(18).sum()) if len(rows) else 0,
            "live_alerts": [int(rows[f"{model}_alert"].notna().sum()) if len(rows) else 0 for model in ADDRESSES],
        }
    models = []
    for i, name in enumerate(ADDRESSES):
        targets = [e for e in anomalous if e["targets"][i] is True]
        hits = [e for e in targets if e["timely"][i]]
        endpoint = [e for e in targets if e["endpoint_timely"][i]]
        paired = [e["endpoint_delay"][i] - e["delay"][i] for e in hits if e["endpoint_timely"][i]]
        models.append(
            {
                "model": name,
                "target": len(targets),
                "target_assets": len({e["asset"] for e in targets}),
                "hits": len(hits),
                "end_hits": len(endpoint),
                "median_delay": float(np.median([e["delay"][i] for e in hits])) if hits else None,
                "paired": len(paired),
                "paired_median_advantage": float(np.median(paired)) if paired else None,
                "false": totals[f"{name}_alert"],
                "end_false": totals[f"{name}_end"],
            }
        )
        for mode, key in (("live", "timely"), ("endpoint", "endpoint_timely")):
            alerts = [case[f"{mode}_pattern"][i] for case in targets]
            models[-1][f"{mode}_timing_counts"] = {
                "early": sum(pattern["early"] for pattern in alerts),
                "late": sum(pattern["late"] for pattern in alerts),
                "only_late_among_misses": sum(
                    pattern["late"] and not case[key][i] for pattern, case in zip(alerts, targets, strict=True)
                ),
                "no_alert": sum(pattern["no_alert"] for pattern in alerts),
            }
    output = {
        "partial_days": partial,
        "normal_episodes": len(normal),
        "normal_with_rank": sum(e["available"] for e in normal),
        "normal_listed_days": sum(e["test_calendar_days"] for e in normal),
        "normal_covered_days": sum(e["test_covered_days"] for e in normal),
        "normal_scored_days": len(test),
        "normal_scored_assets": int(test.asset.nunique()) if len(test) else 0,
        "anomalous_episodes": len(anomalous),
        "anomalous_measured": sum(e["effect_status"] == "measured" for e in anomalous),
        "descriptive_intervals": confidence,
        "models": models,
    }
    output["pass"] = (
        output["normal_with_rank"] >= 20
        and output["normal_scored_days"] >= 200
        and output["normal_scored_assets"] >= 12
        and 20 * sum(model["false"] for model in models) <= len(test)
        and all(
            40 * m["false"] <= len(test)
            and m["target"] >= 10
            and m["target_assets"] >= 8
            and 5 * m["hits"] >= 3 * m["target"]
            for m in models
        )
    )
    return output


def chart(result, output):
    fig, axes = plt.subplots(1, 2, figsize=(8.8, 3.4), layout="constrained")
    for index, row in enumerate(result["models"]):
        if row["target"]:
            axes[0].scatter(index, row["hits"] / row["target"], color="#2a785f")
            axes[0].scatter(index + 0.10, row["end_hits"] / row["target"], color="#316b9b")
        if result["normal_scored_days"]:
            axes[1].scatter(index, row["false"] / result["normal_scored_days"], color="#2a785f")
            axes[1].scatter(index + 0.10, row["end_false"] / result["normal_scored_days"], color="#316b9b")
    axes[0].axhline(0.60, color="0.4", linestyle="--")
    axes[0].set(ylabel="Целевые ухудшения в срок", ylim=(-0.04, 1.07))
    axes[1].axhline(0.025, color="0.4", linestyle="--")
    axes[1].set(ylabel="Ложные адреса за сутки", title="Зелёный · поточно, синий · на закрытии")
    for axis in axes:
        axis.set_xticks([0.05, 1.05], ["Мощность", "Масло редуктора"])
        axis.set_xlim(-0.3, 1.4)
        axis.grid(axis="y", alpha=0.25)
    fig.savefig(output, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    source = load_existing()
    index = source["event_index"]()
    if args.smoke:
        index = index.iloc[:3]
    episodes, decisions, banks = [], [], []
    for meta in index.itertuples(index=False):
        outcome, alerts, bank = episode(source, meta)
        episodes.append(outcome)
        decisions.extend(alerts)
        banks.extend(bank)
    decisions = pd.DataFrame(decisions)
    result = summary(episodes, decisions)
    if not args.smoke:
        output = HERE / "results"
        output.mkdir(exist_ok=True)
        (output / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        (output / "episodes.json").write_text(json.dumps(episodes, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        decisions.to_csv(output / "decisions.csv", index=False)
        pd.DataFrame(banks).to_csv(output / "reference.csv", index=False)
        chart(result, output / "comparison.png")
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()
