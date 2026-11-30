"""Replay the predeclared MetroPT-3 recovery experiment."""

import argparse
import hashlib
import json
import sys
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from fleetcal.joint import JointScore
from fleetcal.period import empirical_tail, strict_threshold

BASE = Path(__file__).resolve().parent
CSV_SHA256 = "db30ccb4ea402e3c8bf2c99db06e288d4f2a772f6928f9dbe26a920d69793e24"
SIGNALS = ["Reservoirs", "Motor_current"]
HORIZON = 18
FIT_END = pd.Timestamp("2020-02-21")
CAL_START = pd.Timestamp("2020-03-01")
TEST_START = pd.Timestamp("2020-04-01")
TEST_END = pd.Timestamp("2020-09-01")
INCIDENTS = tuple(
    (pd.Timestamp(start), pd.Timestamp(end))
    for start, end in [
        ("2020-04-18 00:00", "2020-04-18 23:59"),
        ("2020-05-29 23:30", "2020-05-30 06:00"),
        ("2020-06-05 10:00", "2020-06-07 14:30"),
        ("2020-07-15 14:30", "2020-07-15 19:00"),
    ]
)


def load_telemetry(archive, test_end, smoke):
    with ZipFile(archive) as source:
        (member,) = [name for name in source.namelist() if name.lower().endswith(".csv")]
        with source.open(member) as data:
            csv_sha256 = hashlib.file_digest(data, "sha256").hexdigest()
        if not smoke and csv_sha256 != CSV_SHA256:
            raise ValueError("MetroPT-3 CSV does not match the frozen source checksum")
        with source.open(member) as data:
            frame = pd.read_csv(data, usecols=["timestamp", "MPG", *SIGNALS])
    frame.index = pd.DatetimeIndex(pd.to_datetime(frame.pop("timestamp")))
    frame = frame.sort_index(kind="stable")
    frame.index = frame.index.floor("10s")
    index = pd.date_range("2020-02-01", test_end, freq="10s", inclusive="left")
    frame = frame.loc[~frame.index.duplicated(keep="last")].reindex(index)
    return frame, csv_sha256


def load_cycles(archive, test_end, smoke):
    frame, csv_sha256 = load_telemetry(archive, test_end, smoke)
    index = frame.index
    valve = frame["MPG"].to_numpy()
    # In the published telemetry, zero corresponds to operation under load.
    possible = np.flatnonzero((valve[3:] == 0) & (valve[2:-1] == 1) & (valve[1:-2] == 1) & (valve[:-3] == 1)) + 3
    selected = []
    next_start = 0
    for start in possible:
        end = start + HORIZON
        if start >= next_start and end < len(index) and index[start].date() == index[end].date():
            selected.append(start)
            next_start = end
    starts = np.asarray(selected, dtype=int)
    analog = frame[SIGNALS].to_numpy(dtype=float)
    observed = analog[starts[:, None] + np.arange(HORIZON)]
    valid = np.isfinite(observed).all(axis=2)
    eligible = valid.sum(axis=1) >= 15
    times = index[starts]
    catalog = pd.DataFrame({"trigger": times, "usable": eligible, "paired_samples": valid.sum(axis=1)})
    catalog["partition"] = np.select(
        [times < FIT_END, times < CAL_START, times < TEST_START], ["profile", "group_scale", "calibration"], "test"
    )
    return catalog, times[eligible], observed[eligible], valid[eligible], analog[starts[eligible] - 1, 0], csv_sha256


def residuals(values, valid, pre_pressure, fit, profile):
    paired = np.where(valid[:, :, None], values, np.nan)
    fitting = paired[fit]
    if profile == "constant":
        baseline = np.nanmedian(fitting, axis=(0, 1))
    elif profile == "phase":
        baseline = np.nanmedian(fitting, axis=0)
    else:
        common = np.nanmedian(fitting, axis=0)
        cuts = np.nanquantile(pre_pressure[fit], [1 / 3, 2 / 3])
        groups = np.searchsorted(cuts, pre_pressure)
        by_event = np.broadcast_to(common, paired.shape).copy()
        for cell in range(3):
            members = (groups == cell) & np.isfinite(pre_pressure)
            training = paired[fit & members]
            if len(training) >= 20:
                cell_profile = np.nanmedian(training, axis=0)
                by_event[members] = np.where(np.isfinite(cell_profile), cell_profile, common)
        baseline = by_event
    errors = paired - baseline
    errors[:, :, 0] *= -1
    errors[:, :, 1] = np.abs(errors[:, :, 1])
    quartiles = np.nanquantile(errors[fit], [0.25, 0.75], axis=(0, 1))
    scale = np.maximum(quartiles[1] - quartiles[0], [0.05, 0.1])
    return errors / scale


def scoring_paths(errors, valid):
    ewma = np.zeros((len(errors), 2))
    cusum = ewma.copy()
    ewma_path = np.full_like(errors, np.nan)
    cusum_path = ewma_path.copy()
    for offset in range(HORIZON):
        selected = valid[:, offset]
        score = errors[selected, offset]
        ewma[selected] = 0.75 * ewma[selected] + 0.25 * score
        cusum[selected] = np.maximum(0, cusum[selected] + score - 0.5)
        ewma_path[selected, offset] = ewma[selected]
        cusum_path[selected, offset] = cusum[selected]
    tail = np.full_like(errors, np.nan)
    usable = valid[:, -6:].sum(axis=1) >= 5
    tail[usable, -1] = np.nanmean(errors[usable, -6:], axis=1)
    return {"ewma": ewma_path, "cusum": cusum_path, "tail_mean": tail}


def joint_path(local, scale_samples):
    scorer = JointScore(np.nanmax(local[scale_samples], axis=1), aggregation="mean_positive")
    joint = np.full(local.shape[:2], np.nan)
    for row, path in enumerate(local):
        scorer.reset()
        for tick in np.flatnonzero(np.isfinite(path).all(axis=1)):
            joint[row, tick] = scorer.observe(path[tick])
    return joint


def week_intervals(outside, flags, unit):
    if len(outside) == 0:
        return np.nan, np.nan
    weeks = ((outside - TEST_START).days // 7).to_numpy()
    counts = np.bincount(weeks)
    totals = np.bincount(weeks, weights=flags)
    represented = np.flatnonzero(counts)
    seed = 551021 if unit == "cycle" else 551022
    draws = np.random.default_rng(seed).choice(represented, size=(4000, len(represented)))
    return np.quantile(totals[draws].sum(axis=1) / counts[draws].sum(axis=1), [0.025, 0.975])


def evaluate(label, path, ready, times, unit, level, summary, incident_rows, banks, fixed_threshold=None):
    start = perf_counter()
    running_maxima = np.maximum.accumulate(np.where(np.isfinite(path), path, -np.inf), axis=1)
    supported = np.where(ready, running_maxima, -np.inf)
    maxima = supported.max(axis=1)
    usable = np.isfinite(maxima)
    days = times.normalize()
    calibration = usable & (times >= CAL_START) & (times < TEST_START)
    reference = pd.Series(maxima[calibration], index=days[calibration])
    if unit == "day":
        reference = reference.groupby(level=0).max()
    bank = sorted(reference)
    threshold = strict_threshold(bank, level) if fixed_threshold is None else fixed_threshold
    has_threshold = np.isfinite(threshold)
    test = usable & (times >= TEST_START)
    sample_days = days[test]
    test_times = times[test]
    over = supported[test] > threshold
    crossings = over.any(axis=1)
    # The last sample within a bin is available only when the bin closes.
    available = test_times[crossings] + pd.to_timedelta((over.argmax(axis=1)[crossings] + 1) * 10, unit="s")
    if unit == "day":
        alarms = pd.Series(available, index=sample_days[crossings]).groupby(level=0).min()
        covered = sample_days.unique().sort_values()
    else:
        alarms = pd.Series(available, index=test_times[crossings])
        covered = test_times
    outside = np.ones(len(covered), dtype=bool)
    for number, (left, right) in enumerate(INCIDENTS, 1):
        if unit == "day":
            outside &= (covered < left.normalize() - pd.Timedelta(days=1)) | (
                covered > right.normalize() + pd.Timedelta(days=1)
            )
        else:
            outside &= (covered < left - pd.Timedelta(days=1)) | (covered > right + pd.Timedelta(days=1))
        matches = alarms[(alarms >= left) & (alarms <= right)]
        first = matches.min()
        incident_rows.append(
            {
                "procedure": label,
                "unit": unit,
                "q": level if fixed_threshold is None else None,
                "incident": number,
                "start": left,
                "end": right,
                "test_cycles_starting_in_incident": int(((test_times >= left) & (test_times <= right)).sum()),
                "detected": not pd.isna(first) if has_threshold else None,
                "first_alarm": first,
                "delay_minutes": (first - left).total_seconds() / 60,
            }
        )
    outside_times = covered[outside]
    flags = outside_times.isin(alarms.index)
    lo, hi = week_intervals(outside_times, flags, unit)
    banks.extend(
        {"procedure": label, "unit": unit, "date": date, "maximum": maximum}
        for date, maximum in reference.items()
        if level != 0.025 and fixed_threshold is None
    )
    summary.append(
        {
            "procedure": label,
            "unit": unit,
            "q": level if fixed_threshold is None else None,
            "bank_size": len(bank) if fixed_threshold is None else None,
            "min_rank": empirical_tail(bank, np.inf) if fixed_threshold is None else None,
            "threshold": threshold,
            "threshold_available": has_threshold,
            "supported_test_units": len(covered),
            "outside_incident_units": len(outside_times),
            "historical_flags": int(flags.sum()) if has_threshold else None,
            "historical_flag_rate": flags.mean() if len(flags) and has_threshold else np.nan,
            "week_resample_lo": lo if has_threshold else None,
            "week_resample_hi": hi if has_threshold else None,
            "reported_faults_detected": (
                sum(row["detected"] for row in incident_rows[-len(INCIDENTS) :]) if has_threshold else None
            ),
        }
    )
    return perf_counter() - start


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=BASE / "input" / "metropt-3.zip")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    output = BASE / "results" / ("smoke" if args.smoke else "full")
    output.mkdir(parents=True, exist_ok=True)
    began = perf_counter()
    test_end = pd.Timestamp("2020-04-05") if args.smoke else TEST_END
    catalog, times, observed, valid, pressure, csv_sha256 = load_cycles(args.archive, test_end, args.smoke)
    input_seconds = perf_counter() - began
    fit = times < FIT_END
    scale_samples = (times >= FIT_END) & (times < CAL_START)
    coverage_met = valid.cumsum(axis=1) >= 15
    ready = coverage_met & valid
    summary, incidents, banks = [], [], []
    score_seconds, evaluation_seconds = {}, 0.0
    for profile in ("constant", "phase", "conditional"):
        start = perf_counter()
        paths = scoring_paths(residuals(observed, valid, pressure, fit, profile), valid)
        group = joint_path(paths["ewma"], scale_samples)
        score_seconds[profile] = perf_counter() - start
        for detector, paths_by_channel in paths.items():
            for channel, signal in enumerate(SIGNALS):
                for unit, levels in (("cycle", (0.05,)), ("day", (0.05, 0.025))):
                    for level in levels:
                        evaluation_seconds += evaluate(
                            f"{profile}/{detector}/{signal}",
                            paths_by_channel[:, :, channel],
                            coverage_met if detector == "tail_mean" else ready,
                            times,
                            unit,
                            level,
                            summary,
                            incidents,
                            banks,
                        )
        evaluation_seconds += evaluate(
            f"{profile}/ewma/group", group, ready, times, "day", 0.05, summary, incidents, banks
        )
    heuristic = np.full(valid.shape, np.nan)
    measured = valid[:, -6:].all(axis=1)
    heuristic[measured, -1] = (observed[measured, -6:, 0] < 7).all(axis=1)
    for unit in ("cycle", "day"):
        evaluate("physical_threshold/Reservoirs", heuristic, ready, times, unit, 0.05, summary, incidents, banks, 0.5)
    catalog.to_csv(output / "cycles.csv", index=False)
    pd.DataFrame(summary).to_csv(output / "summary.csv", index=False)
    pd.DataFrame(incidents).to_csv(output / "incidents.csv", index=False)
    pd.DataFrame(banks).to_csv(output / "banks.csv", index=False)
    with args.archive.open("rb") as data:
        archive_sha256 = hashlib.file_digest(data, "sha256").hexdigest()
    info = {
        "archive_sha256": archive_sha256,
        "csv_sha256": csv_sha256,
        "observed_cycles": len(catalog),
        "usable_cycles": len(times),
        "calibration_calendar_days": (TEST_START - CAL_START).days,
        "calibration_max_complete_720h_units": (TEST_START - CAL_START).days // 30,
        "test_calendar_days": (test_end - TEST_START).days,
        "input_seconds": input_seconds,
        "score_and_fit_seconds": score_seconds,
        "evaluation_seconds": evaluation_seconds,
        "total_seconds": perf_counter() - began,
    }
    info_json = json.dumps(info, indent=2)
    (output / "run.json").write_text(info_json + "\n", encoding="utf-8")
    print(info_json)


if __name__ == "__main__":
    main()
