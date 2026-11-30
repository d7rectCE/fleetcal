"""Chronological MetroPT v1 replay with matched calendar and mode profiles."""

import argparse
import gzip
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from scipy.stats import beta
from telemetry import (
    BANK_END,
    EVENTS,
    FIT_END,
    JANUARY_PREFIX_BYTES,
    JANUARY_PREFIX_SHA256,
    RESULTS,
    SIGNALS,
    START,
    STEP,
    TEST_START,
    offset,
)

PARENT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PARENT / "E28-repeated-evidence"), str(PARENT / "E27-segmented-month")]
from repeat_rule import replay
from segmented_replay import detector_paths

PROFILES = ("fixed", "clock", "mode", "mode_clock")
MIN_PROFILE_BINS = 120
FLOORS = np.array([0.02, 0.5, 0.05])
SEEDS = (73100, 73101)
REPEATS = 4000


@dataclass(frozen=True)
class Calendar:
    fit_end: pd.Timestamp = FIT_END
    bank_end: pd.Timestamp = BANK_END
    test_start: pd.Timestamp = TEST_START
    test_end: pd.Timestamp | None = None


JANUARY = Calendar(*map(pd.Timestamp, ("2022-01-08", "2022-01-15", "2022-01-16", "2022-01-25")))


def profile_keys(mode):
    grid = pd.date_range(START, periods=len(mode), freq=f"{STEP}s")
    clock = ((grid.day_of_week.to_numpy() >= 5) * 4 + grid.hour.to_numpy() // 6).astype(np.int16)
    indices = np.arange(len(mode))
    transition = np.r_[True, mode[1:] != mode[:-1]]
    age = indices - np.maximum.accumulate(np.where(transition, indices, 0)) + 1
    phase = np.searchsorted([3, 12], age, side="left")
    state = np.where(mode >= 0, mode * 3 + phase, -1)
    lag = np.r_[-1, state[:-1]]
    return {
        "fixed": np.zeros(len(mode), dtype=np.int8),
        "clock": clock,
        "mode": lag,
        "mode_clock": np.where(lag >= 0, lag * 8 + clock, -1),
    }


def profile(values, keys, fit_end):
    split = offset(fit_end) // STEP
    fit_key, fit = keys[:split], values[:split]
    centers = np.full((int(keys.max()) + 1, len(SIGNALS)), np.nan)
    scales = np.full_like(centers, np.nan)
    groups = []
    for key in np.unique(fit_key[fit_key >= 0]):
        sample = fit[fit_key == key]
        sizes = np.isfinite(sample).sum(axis=0)
        for k in np.flatnonzero(sizes >= MIN_PROFILE_BINS):
            first, median, third = np.nanquantile(sample[:, k], [0.25, 0.5, 0.75])
            centers[key, k] = median
            scales[key, k] = max(third - first, FLOORS[k])
        groups.extend(
            (int(key), signal, int(sizes[k]), centers[key, k], scales[key, k]) for k, signal in enumerate(SIGNALS)
        )
    result = np.full_like(values, np.nan)
    eligible = keys >= 0
    matched = keys[eligible]
    result[eligible] = (values[eligible] - centers[matched]) / scales[matched]
    return result, groups


def aligned(series, minutes, smoke, calendar):
    horizon = minutes * 60 // STEP
    bank_start, bank_end, test_start = (
        offset(d) // STEP for d in (calendar.fit_end, calendar.bank_end, calendar.test_start)
    )
    last = len(series) if calendar.test_end is None else offset(calendar.test_end) // STEP
    if not 0 < bank_start < bank_end < test_start < last <= len(series):
        raise ValueError("unavailable span or chronologically invalid fit, bank and test partitions")
    if smoke:
        last = min(last, test_start + 5 * 86400 // STEP)
    bank = series[bank_start:bank_end].reshape(-1, horizon, len(SIGNALS))
    test = series[test_start:last].reshape(-1, horizon, len(SIGNALS))
    start_seconds = offset(calendar.test_start) + np.arange(len(test)) * minutes * 60
    return np.concatenate((bank, test)), len(bank), start_seconds


def event_roles(start, minutes, incidents):
    horizon = minutes * 60
    end = start + horizon
    clean = np.ones(len(start), dtype=bool)
    event = []
    for first, last, _ in incidents:
        a, b = offset(first), offset(last)
        clean &= (end <= a - 86400) | (start >= b + 86400)
        event.append((a, min(b, a + horizon)))
    return clean, event


def cluster_interval(starts, eligible, flagged, *, daily):
    # 2022-01-01 was Saturday. Boundaries of whole-group resampling are Mondays.
    days = starts // 86400
    blocks = days if daily else (days + 5) // 7
    groups = (
        pd.DataFrame({"block": blocks, "n": eligible, "k": flagged & eligible})
        .groupby("block")[["n", "k"]]
        .sum()
        .to_numpy()
    )
    if len(groups) < 4 or not groups[:, 0].sum():
        return None
    intervals = []
    for seed in SEEDS:
        indices = np.random.default_rng(seed).integers(len(groups), size=(REPEATS, len(groups)))
        sums = groups[indices].sum(axis=1)
        sums = sums[sums[:, 0] > 0]
        intervals.append(np.quantile(sums[:, 1] / sums[:, 0], [0.025, 0.975]).tolist())
    return json.dumps(intervals)


def summarize(decision, starts, *, daily):
    actual_clean = decision["proxy_null"].to_numpy() & decision["available"].to_numpy()
    alarm = decision["flag_second"].notna().to_numpy()
    n, k = int(actual_clean.sum()), int((alarm & actual_clean).sum())
    return {
        "windows": len(starts),
        "available": int(decision.available.sum()),
        "proxy_null_total": int(decision.proxy_null.sum()),
        "proxy_null_available": n,
        "proxy_null_flags": k,
        "proxy_rate": k / n if n else None,
        "interval_unit": "day" if daily else "week",
        "cluster_interval": cluster_interval(starts, actual_clean, alarm, daily=daily),
        "iid_upper_idealized": float(beta.ppf(0.95, k + 1, n - k)) if k < n else (1.0 if n else None),
        "telemetry_covered": int(decision.telemetry_covered.sum()),
    }


def event_results(decision, test_path, starts, event):
    alarms = decision.flag_second.to_numpy()
    available = decision.available.to_numpy()
    ticks = starts[:, None] + STEP * np.arange(1, test_path.shape[1] + 1)[None, :]
    observed = np.isfinite(test_path).any(axis=2)
    for index, (begin, end) in enumerate(event, start=1):
        target = (ticks > begin) & (ticks < end)
        window = target.any(axis=1)
        has_path = (target & observed & available[:, None]).any()
        candidate = alarms[(alarms > begin) & (alarms < end)]
        first = int(candidate.min()) if len(candidate) else None
        prefault = int(np.sum(window & (alarms <= begin)))
        release5 = (first + 299) // 300 * 300 if first is not None else None
        yield {
            "event": index,
            "onset_second": begin,
            "event_deadline_second": end,
            "opportunity": bool(has_path),
            "event_windows": int(window.sum()),
            "prefault_event_window_alarms": prefault,
            "timely": first is not None,
            "first_alarm_timely": first is not None and prefault == 0,
            "delay_second": first - begin if first is not None else None,
            "delay_5min_scenario_second": release5 - begin if release5 is not None else None,
            "timely_5min_scenario": release5 is not None and release5 < end,
        }


def decisions(paths, split, coverage, starts, minutes, *, january=False):
    bank_path = paths[:split]
    test = paths[split:]
    peaks = bank_path.max(axis=1)
    ref = coverage[:split] & np.isfinite(peaks)
    clean, event = event_roles(starts, minutes, () if january else EVENTS)
    scopes = [("group", "park", slice(None), (0.05, 0.10, 0.20))]
    scopes.extend(("local", signal, slice(i, i + 1), (0.05,)) for i, signal in enumerate(SIGNALS))
    scopes.extend(("bonferroni", signal, slice(i, i + 1), (0.05 / len(SIGNALS),)) for i, signal in enumerate(SIGNALS))
    for scope, unit, select, levels in scopes:
        eligible = ref[:, select].all(axis=1)
        bank = np.sort(peaks[eligible, select].max(axis=1))[None, :]
        size = bank.shape[1]
        path = test[:, :, select]
        covered = coverage[split:, select].all(axis=1)
        for level in levels:
            outcome = replay(path[:, None], bank, 1, level, address=True)
            first = np.where(outcome.hour > 0, starts + STEP * outcome.hour, np.nan)
            frame = pd.DataFrame(
                {
                    "start_second": starts,
                    "available": outcome.available,
                    "telemetry_covered": covered,
                    "tail": outcome.tail,
                    "flag_second": first,
                    "proxy_null": clean,
                }
            )
            meta = {
                "scope": scope,
                "unit": unit,
                "level": level,
                "bank": size,
                "minimum_p": 1 / (size + 1),
                "cutoff": outcome.thresholds[0],
            }
            yield (
                meta,
                frame,
                summarize(frame, starts, daily=january),
                list(event_results(frame, path, starts, event)),
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--smoke", action="store_true")
    modes.add_argument("--january-pilot", action="store_true")
    args = parser.parse_args()
    data = RESULTS / "prefix" if args.january_pilot else RESULTS
    metadata = json.loads((data / "telemetry.json").read_text(encoding="utf-8"))
    if args.january_pilot and (metadata.get("prefix_bytes"), metadata.get("prefix_sha256")) != (
        JANUARY_PREFIX_BYTES,
        JANUARY_PREFIX_SHA256,
    ):
        raise ValueError("January audit does not match the frozen byte prefix")
    if metadata["inversions"]:
        raise ValueError("nonmonotone timestamps require a documented audit before scoring")
    tag = "january-pilot" if args.january_pilot else ("smoke" if args.smoke else "full")
    calendar = JANUARY if args.january_pilot else Calendar()
    output = RESULTS / tag
    output.mkdir(parents=True, exist_ok=True)
    with np.load(data / "telemetry-10s.npz") as telemetry:
        values, mode = telemetry["means"], telemetry["mode"]
    keys = profile_keys(mode)
    summaries, events, estimates, common, timing = [], [], [], [], []
    with gzip.open(output / "windows.csv.gz", "wt", encoding="utf-8", newline="") as raw:
        header = True
        for name in PROFILES:
            started = perf_counter()
            normalized, fitted = profile(values, keys[name], calendar.fit_end)
            estimates.extend((name, *row) for row in fitted)
            profile_s = perf_counter() - started
            for minutes in (10, 60):
                started = perf_counter()
                blocks, split, starts = aligned(normalized, minutes, args.smoke, calendar)
                coverage = np.isfinite(blocks).mean(axis=1) >= 0.75
                by_detector = detector_paths(blocks, blocks.shape[1], require_consecutive=False)
                clock = perf_counter()
                for detector, paths in by_detector.items():
                    detector = "mean_60s" if detector == "mean_6h" else detector
                    for meta, rows, stats, incidents in decisions(
                        paths, split, coverage, starts, minutes, january=args.january_pilot
                    ):
                        identifier = dict(profile=name, detector=detector, minutes=minutes, **meta)
                        rows = rows.assign(**identifier)
                        rows.to_csv(raw, index=False, header=header)
                        header = False
                        summaries.append(
                            {
                                **identifier,
                                **stats,
                                "timely_events": sum(e["timely"] for e in incidents) if incidents else None,
                            }
                        )
                        events.extend({**identifier, **incident} for incident in incidents)
                        if meta["scope"] == "group" and meta["level"] == 0.05:
                            common.append(
                                rows[
                                    [
                                        "start_second",
                                        "profile",
                                        "detector",
                                        "minutes",
                                        "available",
                                        "proxy_null",
                                        "flag_second",
                                    ]
                                ]
                            )
                timing.append(
                    {
                        "profile": name,
                        "minutes": minutes,
                        "profile_s": profile_s,
                        "paths_s": clock - started,
                        "rank_summary_io_s": perf_counter() - clock,
                    }
                )
    for filename, table in (("summary", summaries), ("events", events), ("timing", timing)):
        pd.DataFrame(table).to_csv(output / f"{filename}.csv", index=False)
    pd.DataFrame(estimates, columns=("profile", "class", "signal", "fit_bins", "center", "iqr_floor")).to_csv(
        output / "profiles.csv", index=False
    )
    group_decisions = pd.concat(common)
    pair_summary(group_decisions).to_csv(output / "paired.csv", index=False)
    if args.january_pilot:
        group_decisions.assign(
            date=(START + pd.to_timedelta(group_decisions.start_second, unit="s")).dt.strftime("%Y-%m-%d"),
            proxy_available=group_decisions.proxy_null & group_decisions.available,
            proxy_flags=group_decisions.proxy_null & group_decisions.available & group_decisions.flag_second.notna(),
        ).groupby(["profile", "detector", "minutes", "date"])[["proxy_available", "proxy_flags"]].sum().to_csv(
            output / "day_counts.csv"
        )
        plot_january(pd.DataFrame(summaries), output / "cusum.png")
    print(f"{len(summaries)} decisions summaries · {len(events)} incident replays", flush=True)


def pair_summary(frame):
    keys = ["detector", "minutes", "start_second"]
    fixed = frame[frame.profile.eq("fixed")]
    other = frame[~frame.profile.eq("fixed")]
    pair = other.merge(fixed, on=keys, suffixes=("", "_fixed"), validate="many_to_one")
    common = pair.proxy_null & pair.available & pair.available_fixed
    pair = pair.assign(
        common_proxy=common,
        fixed_flags=common & pair.flag_second_fixed.notna(),
        candidate_flags=common & pair.flag_second.notna(),
    )
    return pair.groupby(["profile", "detector", "minutes"], as_index=False)[
        ["common_proxy", "fixed_flags", "candidate_flags", "available_fixed", "available"]
    ].sum()


def plot_january(summary, output):
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    plotting = summary[(summary.scope == "group") & (summary.level == 0.05) & (summary.detector == "cusum")]
    table = plotting.pivot(index="profile", columns="minutes", values="proxy_rate").loc[list(PROFILES)]
    fig, ax = plt.subplots(figsize=(8.2, 3.7), layout="constrained")
    position = np.arange(len(PROFILES))
    ax.bar(position - 0.18, 100 * table[10], width=0.33, label="10 минут", color="#7892b1")
    ax.bar(position + 0.18, 100 * table[60], width=0.33, label="60 минут", color="#276b64")
    ax.axhline(5, color=".4", linestyle="--", linewidth=1, label="Номинал 5%")
    ax.set_xticks(position, ("Постоянный", "По календарю", "По режиму", "Режим и календарь"))
    ax.set_ylabel("Флаги вне журнала, %")
    ax.set_ylim(0, 8)
    ax.legend(frameon=False, ncols=3, loc="upper left")
    fig.savefig(output, dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    main()
