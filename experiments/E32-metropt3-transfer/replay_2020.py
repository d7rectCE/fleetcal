"""Replay MetroPT-3 with the frozen E31 scores and phase-matched reference banks."""

import argparse
import gzip
import hashlib
import json
import sys
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
EXPERIMENTS = ROOT.parent
sys.path.insert(0, str(EXPERIMENTS / "E31-metropt-field"))
import replay_metropt as base

ARCHIVE = EXPERIMENTS / "E08-operational-recovery" / "input" / "metropt-3.zip"
SHA256 = "db30ccb4ea402e3c8bf2c99db06e288d4f2a772f6928f9dbe26a920d69793e24"
START, FIT_END, BANK_START, TEST_START, END = map(
    pd.Timestamp, ("2020-02-01", "2020-02-21", "2020-03-01", "2020-04-01", "2020-09-01")
)
EVENTS = tuple(
    (pd.Timestamp(a), pd.Timestamp(b))
    for a, b in (
        ("2020-04-18 00:00", "2020-04-18 23:59"),
        ("2020-05-29 23:30", "2020-05-30 06:00"),
        ("2020-06-05 10:00", "2020-06-07 14:30"),
        ("2020-07-15 14:30", "2020-07-15 19:00"),
    )
)
COMMANDS = ("COMP", "DV_eletric")
SIGNALS = base.SIGNALS
STEP = base.STEP
POLICIES = ("fixed", "clock", "mode", "mode_clock", "fixed_phase", "mode_phase")


def seconds(date):
    return int((date - START) // pd.Timedelta(seconds=1))


def load():
    with ZipFile(ARCHIVE) as archive:
        (member,) = [n for n in archive.namelist() if n.endswith(".csv")]
        with archive.open(member) as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != SHA256:
                raise ValueError("MetroPT-3 member differs from the registered UCI CSV")
        with archive.open(member) as stream:
            frame = pd.read_csv(stream, usecols=["timestamp", *SIGNALS, *COMMANDS])
    timestamp = pd.DatetimeIndex(pd.to_datetime(frame.pop("timestamp"), format="%Y-%m-%d %H:%M:%S"))
    if timestamp.tz is not None or timestamp.hasnans:
        raise ValueError("invalid timestamp in the verified archive")
    frame.index = timestamp
    frame = frame.sort_index(kind="stable")
    frame.index = frame.index.floor(f"{STEP}s")
    collision = frame.index.duplicated(keep="last")
    grid = pd.date_range(START, END, freq=f"{STEP}s", inclusive="left")
    frame = frame.loc[~collision].reindex(grid)
    command = frame[list(COMMANDS)].to_numpy()
    valid = np.isin(command, (0, 1)).all(axis=1)
    mode = np.full(len(command), -1, dtype=np.int8)
    mode[valid] = command[valid] @ np.array([2, 1])
    signal = frame[list(SIGNALS)].to_numpy()
    metadata = {
        "sha256": SHA256,
        "rows": len(timestamp),
        "chronological_inversions": int((np.diff(timestamp.as_unit("ns").asi8) < 0).sum()),
        "raw_duplicates": int(timestamp.duplicated().sum()),
        "bin_collisions": int(collision.sum()),
        "first": timestamp.min().isoformat(),
        "last": timestamp.max().isoformat(),
        "outside_calendar_rows": int(((timestamp < START) | (timestamp >= END)).sum()),
        "grid_bins": len(grid),
        "finite_signal_bins": dict(zip(SIGNALS, np.isfinite(signal).sum(axis=0).tolist(), strict=True)),
        "valid_command_bins": int(valid.sum()),
    }
    return signal, mode, grid, metadata


def split_windows(normalized, minutes, *, smoke):
    horizon = minutes * 60 // STEP
    test_end = pd.Timestamp("2020-04-21") if smoke else END
    bank = normalized[seconds(BANK_START) // STEP : seconds(TEST_START) // STEP].reshape(-1, horizon, len(SIGNALS))
    test = normalized[seconds(TEST_START) // STEP : seconds(test_end) // STEP].reshape(-1, horizon, len(SIGNALS))
    bank_starts = seconds(BANK_START) + np.arange(len(bank)) * minutes * 60
    test_starts = seconds(TEST_START) + np.arange(len(test)) * minutes * 60
    return np.concatenate((bank, test)), bank_starts, test_starts


def event_metrics(frame, test, starts, minutes):
    horizon = minutes * 60
    ends = starts + horizon
    for i, (start, end) in enumerate(EVENTS, start=1):
        a, b = seconds(start), seconds(end)
        for span, deadline in (("early", min(b, a + horizon)), ("documented", b)):
            relevant = (ends > a) & (starts < deadline)
            if not relevant.any():
                continue
            (stats,) = base.event_results(frame[relevant], test[relevant], starts[relevant], [(a, deadline)])
            stats.pop("delay_5min_scenario_second")
            stats.pop("timely_5min_scenario")
            yield {**stats, "event": i, "span": span, "start": start.isoformat(), "end": end.isoformat()}


def rank(path, coverage, bank_starts, starts, minutes, *, phased, pool_guard=False, proxy_null=None, daily=False):
    split = len(bank_starts)
    peaks = path[:split].max(axis=1)
    ref = coverage[:split] & np.isfinite(peaks)
    test = path[split:]
    clean = proxy_null
    if clean is None:
        ends = starts + minutes * 60
        clean = np.ones(len(starts), dtype=bool)
        for begin, end in EVENTS:
            clean &= (ends <= seconds(begin) - 86400) | (starts >= seconds(end) + 86400)
    bank_phase = (bank_starts % 86400) // 21600 if phased else np.zeros(split, dtype=int)
    test_phase = (starts % 86400) // 21600 if phased else np.zeros(len(starts), dtype=int)
    phases = np.unique(test_phase)
    scopes = [("group", "park", slice(None), (0.05, 0.10, 0.20))]
    scopes.extend(("local", signal, slice(i, i + 1), (0.05,)) for i, signal in enumerate(SIGNALS))
    scopes.extend(("bonferroni", signal, slice(i, i + 1), (0.05 / len(SIGNALS),)) for i, signal in enumerate(SIGNALS))
    for scope, unit, select, levels in scopes:
        observed = test[:, :, select]
        ready = ref[:, select].all(axis=1)
        full = coverage[split:, select].all(axis=1)
        banks = {phase: np.sort(peaks[ready & (bank_phase == phase), select].max(axis=1))[None, :] for phase in phases}
        pooled = np.sort(peaks[ready, select].max(axis=1))[None, :] if pool_guard else None
        for level in levels:
            bank_size = np.zeros(len(starts), dtype=int)
            available = np.zeros(len(starts), dtype=bool)
            tail = np.full(len(starts), np.nan)
            first = tail.copy()
            for phase, bank in banks.items():
                mask = test_phase == phase
                result = base.replay(observed[mask, None], bank, 1, level, address=True)
                bank_size[mask] = bank.shape[1]
                active, tails, hour = result.available, result.tail, result.hour
                if pooled is not None:
                    guard = base.replay(observed[mask, None], pooled, 1, level, address=True)
                    active = active & guard.available
                    tails = np.maximum(tails, guard.tail)
                    hour = np.where((hour > 0) & (guard.hour > 0), np.maximum(hour, guard.hour), 0)
                available[mask] = active
                tail[mask] = tails
                first[mask] = np.where(hour > 0, starts[mask] + STEP * hour, np.nan)
            frame = pd.DataFrame(
                {
                    "start_second": starts,
                    "phase": test_phase,
                    "bank": bank_size,
                    "minimum_p": 1 / (bank_size + 1),
                    "available": available,
                    "telemetry_covered": full,
                    "tail": tail,
                    "flag_second": first,
                    "proxy_null": clean,
                }
            )
            meta = {"scope": scope, "unit": unit, "level": level}
            summary = base.summarize(frame, starts, daily=daily)
            summary.update(bank_min=int(bank_size.min()), bank_max=int(bank_size.max()))
            incidents = list(event_metrics(frame, observed, starts, minutes)) if proxy_null is None else []
            yield meta, frame, summary, incidents


def calibration_span(values):
    result = []
    for minutes in (10, 60, 43200):
        ticks = minutes * 60 // STEP
        start, end = seconds(BANK_START) // STEP, seconds(TEST_START) // STEP
        count = (end - start) // ticks
        eligible = (
            np.isfinite(values[start : start + count * ticks]).reshape(count, ticks, len(SIGNALS)).mean(axis=1) >= 0.75
        )
        result.append({"minutes": minutes, "calendar_windows": count, "joint_covered": int(eligible.all(axis=1).sum())})
    return result


def burden(frame):
    daily = frame.assign(
        day=frame.start_second // 86400,
        flag=frame.proxy_null & frame.available & frame.flag_second.notna(),
        supported=frame.proxy_null & frame.available,
    )
    summary = daily.groupby(["profile", "detector", "minutes", "day"], as_index=False)[["flag", "supported"]].sum()
    summary["date"] = START + pd.to_timedelta(summary.pop("day"), unit="D")
    return summary


def matched_bonferroni(frame):
    keys = ["profile", "detector", "minutes", "start_second"]
    activity = frame.assign(is_flag=frame.flag_second.notna())
    per_window = (
        activity.groupby(keys)
        .agg(
            channels=("unit", "nunique"),
            available=("available", "all"),
            proxy=("proxy_null", "all"),
            flags=("is_flag", "sum"),
        )
        .reset_index()
    )
    selected = per_window[per_window.available & per_window.proxy & (per_window.channels == len(SIGNALS))]
    return (
        selected.groupby(keys[:3])
        .agg(common_proxy_windows=("flags", "size"), address_flags=("flags", "sum"))
        .reset_index()
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    output = ROOT / "results" / ("smoke" if args.smoke else "full")
    output.mkdir(parents=True, exist_ok=True)
    begin = perf_counter()
    values, mode, grid, metadata = load()
    metadata["load_seconds"] = perf_counter() - begin
    (output / "source.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    pd.DataFrame(calibration_span(values)).to_csv(output / "calibration_coverage.csv", index=False)
    keys = base.profile_keys(mode)
    # Use the source calendar. Fitting reuses E31's index-based split with the same positional offset.
    keys["clock"] = (grid.day_of_week.to_numpy() >= 5) * 4 + grid.hour.to_numpy() // 6
    keys["mode_clock"] = np.where(keys["mode"] >= 0, keys["mode"] * 8 + keys["clock"], -1)
    fit_position = base.START + (FIT_END - START)
    summaries, events, group, bonferroni, timing = [], [], [], [], []
    with gzip.open(output / "windows.csv.gz", "wt", encoding="utf-8", newline="") as raw:
        header = True
        for profile in base.PROFILES:
            mark = perf_counter()
            normalized, _ = base.profile(values, keys[profile], fit_position)
            fit_s = perf_counter() - mark
            for minutes in (10, 60):
                mark = perf_counter()
                blocks, bank_starts, starts = split_windows(normalized, minutes, smoke=args.smoke)
                paths = base.detector_paths(blocks, blocks.shape[1], require_consecutive=False)
                coverage = np.isfinite(blocks).mean(axis=1) >= 0.75
                paths_s = perf_counter() - mark
                for policy in (profile, f"{profile}_phase") if profile in ("fixed", "mode") else (profile,):
                    mark = perf_counter()
                    for detector, path in paths.items():
                        name = "mean_60s" if detector == "mean_6h" else detector
                        for meta, frame, stats, incidents in rank(
                            path, coverage, bank_starts, starts, minutes, phased=policy.endswith("_phase")
                        ):
                            tags = dict(profile=policy, detector=name, minutes=minutes, **meta)
                            frame.assign(**tags).to_csv(raw, index=False, header=header)
                            header = False
                            summaries.append({**tags, **stats})
                            events.extend({**tags, **incident} for incident in incidents)
                            if meta["scope"] == "group" and meta["level"] == 0.05:
                                group.append(frame.assign(profile=policy, detector=name, minutes=minutes))
                            if meta["scope"] == "bonferroni":
                                bonferroni.append(
                                    frame.assign(profile=policy, detector=name, minutes=minutes, unit=meta["unit"])
                                )
                    timing.append(
                        {
                            "profile": policy,
                            "minutes": minutes,
                            "profile_s": fit_s,
                            "paths_s": paths_s,
                            "rank_summary_io_s": perf_counter() - mark,
                        }
                    )
    for name, rows in (("summary", summaries), ("events", events), ("timing", timing)):
        pd.DataFrame(rows).to_csv(output / f"{name}.csv", index=False)
    group_frame = pd.concat(group, ignore_index=True)
    base.pair_summary(group_frame).to_csv(output / "paired.csv", index=False)
    burden(group_frame).to_csv(output / "day_counts.csv", index=False)
    matched_bonferroni(pd.concat(bonferroni, ignore_index=True)).to_csv(output / "address_burden.csv", index=False)
    print(f"{len(summaries)} summaries · {len(events)} event comparisons", flush=True)


if __name__ == "__main__":
    main()
