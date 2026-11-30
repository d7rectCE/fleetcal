"""Test the portable loss monitor on three measured AHU collections."""

import argparse
import json
import runpy
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from fleetcal import LossPathPolicy

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "E10-ahu-external"
E10 = runpy.run_path(str(PREVIOUS / "external_ahu.py"))
BUILDINGS = ("auditorium", "hospital", "office")
CHANNELS = E10["CHANNELS"]
NORMAL = E10["NORMAL"]
DELTA = np.array([0.5, 5])
DAY = 24
FIT = 60
BANK_START = 75
TEST_START = 215


def forecast(values, labels):
    hours = values[:FIT].reshape(-1, len(CHANNELS))
    normal = labels[:FIT].ravel() == NORMAL
    observed = normal & np.isfinite(hours).all(axis=1)
    if observed.sum() < 48:
        return None
    common = np.median(hours[observed], axis=0)
    phase = np.tile(common, (DAY, 1))
    for index in range(DAY):
        selected = np.flatnonzero(observed[index::DAY])
        if len(selected) >= 10:
            phase[index] = np.median(values[selected, index], axis=0)
    return phase


def onset_rows(labels):
    last = np.r_[None, labels.ravel()[:-1]].reshape(labels.shape)
    entirely_labeled = pd.notna(labels).all(axis=1)
    days = np.flatnonzero(entirely_labeled & (labels != NORMAL).any(axis=1))
    first = (labels[days] != NORMAL).argmax(axis=1)
    accepted = (first <= 18) & (last[days, first] == NORMAL)
    days, first = days[accepted], first[accepted]
    block = labels[days[:, None], first[:, None] + np.arange(6)]
    same = (block == block[:, :1]).all(axis=1)
    return days[same], first[same]


def replay(calibration, losses):
    monitor = calibration.start_period()
    for loss in losses:
        monitor.observe(loss)
    return monitor.result().alarm_at or 0


def unit_results(group, calendar, unit):
    indexed = group.set_index("start").reindex(calendar)
    labels = indexed.label.fillna("").to_numpy(dtype=object).reshape(-1, DAY)
    values = indexed[CHANNELS].to_numpy(dtype=float).reshape(-1, DAY, len(CHANNELS))
    phase = forecast(values, labels)
    complete = np.isfinite(values).all(axis=(1, 2))
    dates = pd.DatetimeIndex(calendar[::DAY])
    healthy = (labels == NORMAL).all(axis=1)
    candidate = (np.arange(len(values)) >= BANK_START) & (np.arange(len(values)) < TEST_START)
    reference = np.flatnonzero(healthy & complete & candidate)
    test = np.arange(TEST_START, len(values))
    event_labels = labels.copy()
    event_labels[event_labels == ""] = None
    event_days, starts = onset_rows(event_labels)
    test_events = event_days >= TEST_START
    event_days, starts = event_days[test_events], starts[test_events]
    event_clock = np.full(len(values), -1, dtype=int)
    event_clock[event_days] = starts
    common = {
        "unit": unit,
        "bank": len(reference),
        "fitted": phase is not None,
        "available": False,
        "healthy_labeled": int(healthy[test].sum()),
        "complete_healthy": int((healthy[test] & complete[test]).sum()),
        "events_labeled": len(event_days),
        "complete_events": int(complete[event_days].sum()),
        "healthy_scored": 0,
        "false": [0, 0],
        "terminal_false": [0, 0],
        "eligible": [0, 0],
        "timely": [0, 0],
        "timings": [[], []],
        "terminal_timely": [0, 0],
    }
    if phase is None or len(reference) < 39:
        return common, []
    common["available"] = True
    losses = np.abs(values - phase[None, :, :])
    local = LossPathPolicy(DAY, range(6, DAY + 1), minimum_targets=6)
    terminal = LossPathPolicy(DAY, (DAY,), minimum_targets=DAY)
    calibrations = [local.calibrate(losses[reference, :, i], level=0.025) for i in range(2)]
    endpoints = [terminal.calibrate(losses[reference, :, i], level=0.025) for i in range(2)]
    bank_windows = np.lib.stride_tricks.sliding_window_view(losses[reference], 6, axis=1).mean(axis=-1)
    expected = np.median(bank_windows, axis=0)
    records = []
    for day in test[complete[test] & (healthy[test] | (event_clock[test] >= 0))]:
        for model in range(2):
            alarm = replay(calibrations[model], losses[day, :, model])
            at_end = replay(endpoints[model], losses[day, :, model])
            beginning = event_clock[day]
            actual = base = np.nan
            eligible = timely = end_timely = False
            if healthy[day]:
                common["false"][model] += int(alarm > 0)
                common["terminal_false"][model] += int(at_end > 0)
            else:
                actual = losses[day, beginning : beginning + 6, model].mean()
                base = expected[beginning, model]
                eligible = actual >= max(1.5 * base, base + DELTA[model])
                timely = eligible and beginning < alarm <= beginning + 6
                end_timely = eligible and beginning < at_end <= beginning + 6
                common["eligible"][model] += int(eligible)
                common["timely"][model] += int(timely)
                common["terminal_timely"][model] += int(end_timely)
                if timely:
                    common["timings"][model].append(int(alarm - beginning))
            records.append(
                {
                    "unit": unit,
                    "date": dates[day],
                    "model": CHANNELS[model],
                    "normal": healthy[day],
                    "onset_zero_based": beginning,
                    "event_mae": actual,
                    "bank_mae": base,
                    "eligible": eligible,
                    "timely": timely,
                    "end_timely": end_timely,
                    "alarm_hour": alarm,
                    "endpoint_alarm_hour": at_end,
                    "threshold": calibrations[model].period.threshold,
                    "end_threshold": endpoints[model].period.threshold,
                }
            )
        common["healthy_scored"] += int(healthy[day])
    return common, records


def summarize(units):
    count = {
        key: sum(unit[key] for unit in units)
        for key in ("healthy_labeled", "complete_healthy", "events_labeled", "complete_events", "healthy_scored")
    }
    for key in ("false", "terminal_false", "eligible", "timely", "terminal_timely"):
        count[key] = np.sum([unit[key] for unit in units], axis=0).tolist()
    for model in range(2):
        times = [value for unit in units for value in unit["timings"][model]]
        count[f"median_delay_{model}"] = float(np.median(times)) if times else None
    active = [unit for unit in units if unit["available"]]
    count.update(
        {
            "units": len(units),
            "fitted": sum(unit["fitted"] for unit in units),
            "available": len(active),
            "bank_sizes": [unit["bank"] for unit in units],
            "go": (
                count["healthy_scored"] >= 100
                and all(40 * n <= count["healthy_scored"] for n in count["false"])
                and 20 * sum(count["false"]) <= count["healthy_scored"]
                and all(n >= 20 and 5 * k >= 3 * n for n, k in zip(count["eligible"], count["timely"], strict=True))
            ),
        }
    )
    return count


def chart(summary, target):
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.4), layout="constrained")
    for position, (building, counts) in enumerate(summary.items()):
        for index, (found, eligible) in enumerate(zip(counts["timely"], counts["eligible"], strict=True)):
            if eligible:
                axes[0].scatter(
                    position + (index - 0.5) * 0.2,
                    found / eligible,
                    color=f"C{index}",
                    label=CHANNELS[index] if position == 0 else None,
                )
        if counts["healthy_scored"]:
            axes[1].scatter(position, sum(counts["false"]) / counts["healthy_scored"], color="C2")
    axes[0].axhline(0.60, color="0.4", linestyle="--")
    axes[0].set(ylabel="Тревоги за шесть часов", ylim=(0, 1.05))
    handles, _ = axes[0].get_legend_handles_labels()
    if handles:
        axes[0].legend()
    axes[1].axhline(0.05, color="0.4", linestyle="--")
    axes[1].set(ylabel="Ложные адреса за сутки")
    for axis in axes:
        axis.set_xticks(range(len(summary)), list(summary))
        axis.set_xlim(-0.4, len(summary) - 0.6)
        axis.grid(axis="y", alpha=0.2)
    fig.savefig(target, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    records, units, summary = [], [], {}
    for building in BUILDINGS[:1] if args.smoke else BUILDINGS:
        source, days, duplicates = E10["load"](PREVIOUS / "input" / f"{building}.csv", building)
        calendar = pd.date_range(days[0], days[-1] + pd.Timedelta(hours=23), freq="h")
        groups = list(source.groupby("unit", sort=True))
        rows = []
        for unit, group in groups[:3] if args.smoke else groups:
            row, detailed = unit_results(group, calendar, unit)
            rows.append(row)
            records.extend({"building": building, **item} for item in detailed)
        units.extend({"building": building, **row} for row in rows)
        summary[building] = {"duplicate_rows": duplicates, **summarize(rows)}
    if not args.smoke:
        output = HERE / "results"
        output.mkdir(exist_ok=True)
        (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        (output / "units.json").write_text(json.dumps(units, indent=2) + "\n", encoding="utf-8")
        pd.DataFrame(records).to_csv(output / "decisions.csv", index=False)
        chart(summary, output / "comparison.png")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
