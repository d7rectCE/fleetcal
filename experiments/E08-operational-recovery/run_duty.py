"""Replay fixed-time duty and pressure scores without requiring a compressor start."""

import argparse
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from run import BASE, CAL_START, INCIDENTS, TEST_END, TEST_START, load_telemetry, strict_threshold, week_intervals

from fleetcal.period import empirical_tail


def minute_scores(frame):
    paired = frame["MPG"].isin([0, 1]) & np.isfinite(frame["Reservoirs"])
    oriented = pd.DataFrame({"duty": (frame["MPG"] == 0).astype(float), "low_pressure": -frame["Reservoirs"]})
    windows = oriented.where(paired, axis=0).rolling(180, min_periods=162).mean()
    windows.index += pd.Timedelta(seconds=10)
    minute_end = windows.index.second == 0
    whole_window_inside_day = (windows.index - windows.index.normalize()) >= pd.Timedelta(minutes=30)
    return windows.loc[minute_end & whole_window_inside_day].dropna()


def summarize(score, upper_bound):
    calibration = score.loc[(score.index >= CAL_START) & (score.index < TEST_START)]
    bank = calibration.groupby(calibration.index.normalize()).max()
    test = score.loc[score.index >= TEST_START]
    days = test.index.normalize().unique()
    ordered_bank = sorted(bank)
    threshold = strict_threshold(ordered_bank, 0.05)
    threshold_available = threshold < upper_bound
    exceeds = test.loc[test > threshold].index.to_series()
    first = exceeds.groupby(exceeds.index.normalize()).min()
    outside = np.ones(len(days), dtype=bool)
    incidents = []
    for number, (start, end) in enumerate(INCIDENTS, start=1):
        outside &= (days < start.normalize() - pd.Timedelta(days=1)) | (days > end.normalize() + pd.Timedelta(days=1))
        alarm = first.loc[first.between(start, end)].min()
        incident_data = test.loc[start:end]
        incidents.append(
            {
                "incident": number,
                "eligible_minute_updates": len(incident_data),
                "peak": incident_data.max(),
                "detected": not pd.isna(alarm) if threshold_available else None,
                "alarm": alarm,
                "delay_minutes": (alarm - start).total_seconds() / 60,
            }
        )
    flags = days[outside].isin(first.index)
    low, high = week_intervals(days[outside], flags, "day")
    summary = {
        "bank_size": len(bank),
        "min_rank": empirical_tail(ordered_bank, upper_bound),
        "threshold": threshold,
        "threshold_available": threshold_available,
        "test_days_covered": len(days),
        "outside_incident_days_covered": int(outside.sum()),
        "historical_flags": int(flags.sum()) if threshold_available else None,
        "historical_flag_rate": flags.mean() if threshold_available else None,
        "week_resample_lo": low if threshold_available else None,
        "week_resample_hi": high if threshold_available else None,
        "reported_faults_detected": sum(row["detected"] for row in incidents) if threshold_available else None,
    }
    return summary, incidents, bank, first


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=BASE / "input" / "metropt-3.zip")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    output = BASE / "results" / ("duty-smoke" if args.smoke else "duty-full")
    output.mkdir(parents=True, exist_ok=True)
    start = perf_counter()
    end = pd.Timestamp("2020-04-05") if args.smoke else TEST_END
    frame, csv_sha256 = load_telemetry(args.archive, end, args.smoke)
    load_seconds = perf_counter() - start
    scores = minute_scores(frame)
    summary, incident_rows = [], []
    for name in scores:
        upper_bound = 1.0 if name == "duty" else np.inf
        stats, incidents, bank, alarms = summarize(scores[name], upper_bound)
        summary.append({"score": name, **stats})
        incident_rows.extend({"score": name, **item} for item in incidents)
        bank.to_csv(output / f"{name}_bank.csv", index_label="day", header=["maximum"])
        alarms.to_csv(output / f"{name}_alarms.csv", index_label="day", header=["first_alarm"])
    pd.DataFrame(summary).to_csv(output / "summary.csv", index=False)
    pd.DataFrame(incident_rows).to_csv(output / "incidents.csv", index=False)
    info = {
        "csv_sha256": csv_sha256,
        "eligible_minute_updates": len(scores),
        "load_seconds": load_seconds,
        "total_seconds": perf_counter() - start,
    }
    info_json = json.dumps(info, indent=2)
    (output / "run.json").write_text(info_json + "\n", encoding="utf-8")
    print(info_json)


if __name__ == "__main__":
    main()
