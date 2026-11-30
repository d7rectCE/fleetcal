"""Compare frozen hour, workweek and lagged-setpoint nuisance profiles on E10."""

import argparse
import json
from pathlib import Path
from time import perf_counter

import external_ahu as ahu
import numpy as np
import pandas as pd
from recent_bank import assess_profile

POLICIES = ("frozen_full", "rolling_lag7")
SCALE_FLOORS = np.array([0.2, 1.0])


def spread(values):
    lower, upper = np.quantile(values, [0.25, 0.75], axis=0)
    return np.maximum(upper - lower, SCALE_FLOORS)


def regime_profiles(frame, *, fit_mask=None):
    hour_errors = ahu.normalized_errors(frame, by_hour=True, fit_mask=fit_mask)
    if hour_errors is None:
        return {}, None, 0
    values = frame[ahu.CHANNELS].to_numpy()
    clock = frame.index
    hour = clock.hour.to_numpy()
    calendar = hour + 24 * (clock.day_of_week >= 5).astype(int)
    selected = np.arange(len(frame)) < ahu.FIT_DAYS * ahu.HORIZON if fit_mask is None else fit_mask
    fitting = selected & frame.label.eq(ahu.NORMAL).to_numpy()
    fitting &= np.isfinite(values).all(axis=1)
    centers = np.tile(np.median(values[fitting], axis=0), (24, 1))
    for tick in range(24):
        cells = values[fitting & (hour == tick)]
        if len(cells) >= 10:
            centers[tick] = np.median(cells, axis=0)
    calendar_centers = np.tile(centers, (2, 1))
    for tick in range(48):
        cells = values[fitting & (calendar == tick)]
        if len(cells) >= 10:
            calendar_centers[tick] = np.median(cells, axis=0)
    residual = values - calendar_centers[calendar]
    schedule = residual / spread(residual[fitting])
    setpoint = schedule.copy()
    bins = np.floor(frame.setpoint.shift(1).to_numpy())
    supported = np.zeros(len(frame), dtype=bool)
    n_categories = 0
    for category in np.unique(bins[fitting & np.isfinite(bins)]):
        same = bins == category
        rows = fitting & same
        if rows.sum() < 48 or clock[rows].normalize().nunique() < 7:
            continue
        center = np.median(residual[rows], axis=0)
        setpoint[same] = (residual[same] - center) / spread(residual[rows])
        supported |= same
        n_categories += 1
    guarded = np.where(supported[:, None], setpoint, np.nan)
    return (
        {"hour": hour_errors, "schedule": schedule, "setpoint": setpoint, "setpoint_guard": guarded},
        supported,
        n_categories,
    )


def comparison(blocks):
    summary, paired = [], []
    keys = ["building", "detector", "channel", "q", "policy"]
    for key, data in blocks.groupby(keys, sort=False):
        spec = dict(zip(keys, key))
        by_profile = dict(tuple(data.groupby("profile")))
        baseline = by_profile["hour"].set_index(["unit", "day"])
        for profile, record in by_profile.items():
            fields = {**spec, "profile": profile}
            summary.append({**fields, **ahu.counts(record)})
            if profile == "hour":
                continue
            candidate = record.set_index(["unit", "day"])
            common = baseline.index[baseline.available].intersection(candidate.index[candidate.available])
            prior = ahu.counts(baseline.loc[common].reset_index())
            revised = ahu.counts(candidate.loc[common].reset_index())
            paired.append(
                {
                    **fields,
                    **{f"hour_{k}": v for k, v in prior.items()},
                    **{f"context_{k}": v for k, v in revised.items()},
                }
            )
    return pd.DataFrame(summary), pd.DataFrame(paired)


def admission(summary):
    primary = summary.query("detector == 'cusum' and q == 0.05 and channel == 'cooling_split'")
    initial = primary.query("profile == 'hour' and policy == 'frozen_full'")
    initial = initial.set_index("building")[["covered", "onset_hits"]].add_prefix("initial_")
    rows = primary.join(initial, on="building").copy()
    rows["coverage_ratio"] = rows.covered / rows.initial_covered
    rows["hit_count_ratio"] = rows.onset_hits / rows.initial_onset_hits
    rows["passes_descriptive"] = rows.rate.le(0.05) & rows.coverage_ratio.ge(0.9) & rows.hit_count_ratio.ge(0.7)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ahu.BASE / "input")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    output = ahu.BASE / "results" / ("context-smoke" if args.smoke else "context-full")
    output.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    tables, support = [], []
    checked = {}
    for building, checksum in ahu.CHECKSUMS.items():
        dataset, dates, _ = ahu.load(args.input / f"{building}.csv", building, include_setpoint=True)
        checked[building] = checksum
        grid = pd.date_range(dates[0], dates[-1] + pd.Timedelta(days=1), freq="h", inclusive="left")
        units = sorted(dataset.unit.unique())
        for unit in units[:3] if args.smoke else units:
            frame = dataset.loc[dataset.unit.eq(unit)].set_index("start").reindex(grid)
            profiles, supported, n_categories = regime_profiles(frame)
            for name, scores in profiles.items():
                tables.extend(assess_profile(building, unit, frame, dates, scores, name, POLICIES))
            start = (ahu.FIT_DAYS + ahu.SCALE_DAYS + ahu.BANK_DAYS) * ahu.HORIZON
            has_data = frame.iloc[start:][ahu.CHANNELS].notna().all(axis=1).to_numpy()
            support.append(
                {
                    "building": building,
                    "unit": unit,
                    "categories": n_categories,
                    "hours_sensors_present": int(has_data.sum()),
                    "hours_context_supported": int((has_data & supported[start:]).sum())
                    if supported is not None
                    else None,
                }
            )
        if args.smoke:
            break
    blocks = pd.concat(tables, ignore_index=True)
    summary, paired = comparison(blocks)
    summary.to_csv(output / "summary.csv", index=False)
    paired.to_csv(output / "paired.csv", index=False)
    admission(summary).to_csv(output / "criteria.csv", index=False)
    ahu.fleet_budget(blocks).to_csv(output / "budget.csv", index=False)
    pd.DataFrame(support).to_csv(output / "context_support.csv", index=False)
    blocks.to_csv(output / "blocks.csv.gz", index=False, compression={"method": "gzip", "compresslevel": 1})
    info = json.dumps(
        {"input_md5": checked, "elapsed_seconds": perf_counter() - started, "rows": len(blocks)}, indent=2
    )
    (output / "run.json").write_text(info + "\n", encoding="utf-8")
    print(info)


if __name__ == "__main__":
    main()
