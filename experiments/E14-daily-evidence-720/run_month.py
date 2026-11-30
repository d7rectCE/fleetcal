"""Replay 720-hour decisions based on daily empirical evidence on Figshare v3."""

import argparse
import json
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from scipy.stats import beta

from fleetcal.period import strict_threshold

ROOT = Path(__file__).resolve().parent
AHU = ROOT.parent / "E10-ahu-external"
sys.path.insert(0, str(AHU))
import external_ahu as ahu

DAYS = 30
MIN_DAYS = 24
HOURS = DAYS * ahu.HORIZON
CUTS = (0.025, 0.01)
LEVELS = (0.025, 0.05, 0.10)
FIRST_TEST_DAY = ahu.FIT_DAYS + ahu.SCALE_DAYS + ahu.BANK_DAYS
BUILDINGS = tuple(ahu.CHECKSUMS)
DETECTORS = ("cusum", "ewma", "mean_1h")
CHANNELS = (*ahu.CHANNELS, "group")


def evidence_tail(count, cut):
    return np.where(count > 0, np.minimum(1.0, DAYS * cut / np.maximum(1, count)), 1.0)


def daily_ranks(reference, scores):
    if len(reference) == 0:
        return np.full(scores.shape, np.nan)
    ranks = (1 + len(reference) - np.searchsorted(reference, scores, side="left")) / (len(reference) + 1)
    return np.where(np.isfinite(scores), ranks, np.nan)


def month_methods(reference, monthly_ref, scores, level):
    raw_tail = daily_ranks(reference, scores)
    seen = np.isfinite(raw_tail).cumsum(axis=1)
    ready = seen >= MIN_DAYS
    minimum = 1 / (len(reference) + 1)
    for cut in CUTS:
        hits = (raw_tail <= cut).cumsum(axis=1)
        evidence = evidence_tail(hits, cut)
        resolved = minimum <= cut <= level
        attainable = (seen[:, -1] >= MIN_DAYS) & (evidence_tail(seen[:, -1], cut) <= level)
        yield f"e_{cut}", resolved, attainable, ready & (evidence <= level), evidence[:, -1]
    for name, cut in (("bonferroni_days", level / DAYS), ("any_daily_0.05", 0.05)):
        best = np.min(np.where(np.isfinite(raw_tail), raw_tail, 1.0), axis=1)
        tail = np.minimum(1.0, DAYS * best) if name == "bonferroni_days" else best
        crossed = np.maximum.accumulate(raw_tail <= cut, axis=1)
        yield name, minimum <= cut, ready[:, -1], ready & crossed, tail
    threshold = strict_threshold(monthly_ref, level)
    running = np.maximum.accumulate(np.where(np.isfinite(scores), scores, -np.inf), axis=1)
    tail = daily_ranks(monthly_ref, running[:, -1])
    yield "direct_month", np.isfinite(threshold), ready[:, -1], ready & (running > threshold), tail


def daily_paths(frame):
    residuals = ahu.normalized_errors(frame, by_hour=True)
    size = len(frame) // ahu.HORIZON
    if residuals is None:
        return {(detector, channel): np.full(size, np.nan) for detector in DETECTORS for channel in CHANNELS}
    roles, _ = ahu.classification(frame)
    fitting, split = ahu.FIT_DAYS, ahu.FIT_DAYS + ahu.SCALE_DAYS
    output = {}
    for detector, path in ahu.rtu.score_paths(residuals, ahu.HORIZON).items():
        for i, channel in enumerate(ahu.CHANNELS):
            output[detector, channel] = ahu.rtu.maxima(ahu.release_path(path[:, :, i], "full"))
        scale = path[fitting:split][roles[fitting:split] == "normal"]
        group = (
            ahu.rtu.joint_paths(scale, path)[0]
            if ahu.rtu.covered(scale[:, :, 0]).sum() >= 2
            else np.full(path.shape[:2], np.nan)
        )
        output[detector, "group"] = ahu.rtu.maxima(ahu.release_path(group, "full"))
    return output


def window_truth(frame, anchor, starts):
    known = frame.label.notna().to_numpy()
    normal = frame.label.eq(ahu.NORMAL).to_numpy()
    faulty = known & ~normal
    onset = faulty & np.r_[False, normal[:-1]]
    states, begins, hours = [], [], []
    for day in starts + anchor:
        first = day * ahu.HORIZON
        span = slice(first, first + HOURS)
        starts_here = np.flatnonzero(onset[span])
        if normal[span].all():
            states.append("normal")
        elif known[span].all() and starts_here.size:
            states.append("onset")
        elif known[span].all():
            states.append("continuing")
        else:
            states.append("unknown")
        first_fault = np.zeros(HOURS, dtype=bool)
        if starts_here.size:
            onset_in_block = starts_here[0]
            after_onset = faulty[first + onset_in_block : first + HOURS]
            first_fault[onset_in_block:] = np.logical_and.accumulate(after_onset)
            begins.append(onset_in_block)
        else:
            begins.append(np.nan)
        hours.append(first_fault)
    return np.array(states), np.array(begins), np.array(hours, dtype=bool)


def unit_results(building, unit, frame):
    calendar_days = len(frame) // ahu.HORIZON
    test_days = calendar_days - FIRST_TEST_DAY
    starts = np.arange(0, test_days - DAYS + 1, DAYS)
    if not len(starts):
        return [], []
    offsets = np.arange(DAYS)
    grid = starts[:, None] + offsets
    truth, onset_hours, fault_hours = window_truth(frame, FIRST_TEST_DAY, starts)
    day_closes = np.arange(MIN_DAYS, DAYS + 1) * ahu.HORIZON
    calendar_opportunity = (truth == "onset") & fault_hours[:, day_closes - 1].any(axis=1)
    daily_labels, _ = ahu.classification(frame)
    bank_start = ahu.FIT_DAYS + ahu.SCALE_DAYS
    bank_normal = daily_labels[bank_start:FIRST_TEST_DAY] == "normal"
    all_offsets = np.arange(0, test_days - DAYS + 1)
    sliding_truth, _, _ = window_truth(frame, FIRST_TEST_DAY, all_offsets)
    records, support = [], []
    for (detector, channel), daily in daily_paths(frame).items():
        history = daily[bank_start:FIRST_TEST_DAY]
        daily_ref = tuple(sorted(history[bank_normal & np.isfinite(history)]))
        last_whole_days = (len(history) // DAYS) * DAYS
        month_bank = history[:last_whole_days].reshape(-1, DAYS)
        usable_month = bank_normal[:last_whole_days].reshape(-1, DAYS).all(axis=1) & (
            np.isfinite(month_bank).sum(axis=1) >= MIN_DAYS
        )
        monthly_ref = tuple(sorted(np.nanmax(month_bank[usable_month], axis=1)))
        futures = daily[FIRST_TEST_DAY:]
        scores = futures[grid]
        counts = np.isfinite(scores).sum(axis=1)
        sliding = np.isfinite(futures[all_offsets[:, None] + offsets]).sum(axis=1)
        for level in LEVELS if channel != "group" else LEVELS[1:]:
            for method, resolved, attainable, crossed, tail in month_methods(daily_ref, monthly_ref, scores, level):
                available = resolved & attainable
                flagged = available & crossed.any(axis=1)
                close = np.where(flagged, (crossed.argmax(axis=1) + 1) * ahu.HORIZON, 0)
                fault_at_close = fault_hours[np.arange(len(close)), np.maximum(0, close - 1)]
                timely = flagged & (truth == "onset") & (close > onset_hours) & fault_at_close
                early = flagged & (truth == "onset") & (close <= onset_hours)
                table = pd.DataFrame(
                    {
                        "building": building,
                        "unit": unit,
                        "detector": detector,
                        "channel": channel,
                        "q": level,
                        "method": method,
                        "state": truth,
                        "test_day": starts,
                        "onset_hour": onset_hours,
                        "calendar_opportunity": calendar_opportunity,
                        "daily_ref": len(daily_ref),
                        "monthly_ref": len(monthly_ref),
                        "usable_days": counts,
                        "resolved": resolved,
                        "available": available,
                        "flag": flagged,
                        "alarm_hour": close,
                        "tail": np.where(counts >= MIN_DAYS, tail, np.nan),
                        "timely": timely,
                        "early": early,
                        "delay_hours": np.where(timely, close - onset_hours, np.nan),
                    }
                )
                records.append(table)
        support.append(
            {
                "building": building,
                "unit": unit,
                "detector": detector,
                "channel": channel,
                "daily_ref": len(daily_ref),
                "monthly_ref": len(monthly_ref),
                "final_partial_days": test_days % DAYS,
                "full_windows": len(starts),
                "normal_windows": int((truth == "normal").sum()),
                "covered_normal_windows": int(((truth == "normal") & (counts >= MIN_DAYS)).sum()),
                "sliding_windows": len(all_offsets),
                "sliding_normal_windows": int((sliding_truth == "normal").sum()),
                "sliding_covered_normal_windows": int(((sliding_truth == "normal") & (sliding >= MIN_DAYS)).sum()),
            }
        )
    return records, support


def summarize(rows):
    keys = ["building", "detector", "channel", "q", "method"]
    out = []
    for key, data in rows.groupby(keys):
        normal = data[data.state.eq("normal")]
        changed = data[data.state.eq("onset")]
        n_available = int(normal.available.sum())
        false = int(normal.flag.sum())
        ideal_upper = beta.ppf(0.95, false + 1, n_available - false) if false < n_available else 1.0
        out.append(
            {
                **dict(zip(keys, key, strict=True)),
                "windows": len(data),
                "available": int(data.available.sum()),
                "normal": len(normal),
                "normal_available": n_available,
                "false": false,
                "iid_upper_if_applicable": ideal_upper if n_available else np.nan,
                "onsets": len(changed),
                "onsets_available": int(changed.available.sum()),
                "onsets_with_calendar_opportunity": int(changed.calendar_opportunity.sum()),
                "timely": int(changed.timely.sum()),
                "early": int(changed.early.sum()),
                "median_delay_hours": changed.delay_hours.median(),
                "continuations": int(data.state.eq("continuing").sum()),
                "unknown": int(data.state.eq("unknown").sum()),
            }
        )
    fleet = rows[rows.channel.ne("group") & rows.q.eq(0.025) & rows.state.eq("normal")].copy()
    grouping = ["building", "detector", "method"]
    blocks = fleet.groupby([*grouping, "unit", "test_day"], as_index=False).agg(
        fully_available=("available", "all"), false=("flag", "sum")
    )
    blocks["jointly_operating_false"] = blocks["false"].where(blocks.fully_available, 0)
    budget = blocks.groupby(grouping, as_index=False).agg(
        normal_blocks=("false", "size"),
        coverage=("fully_available", "sum"),
        false=("false", "sum"),
        jointly_operating_false=("jointly_operating_false", "sum"),
    )
    return pd.DataFrame(out), budget


def smoke_check():
    assert evidence_tail(np.array([0, 1, 14, 15, 30]), 0.025).tolist() == [1.0, 0.75, 0.75 / 14, 0.05, 0.025]
    scores = np.r_[np.tile(40.0, 15), np.tile(0.0, 9), np.tile(np.nan, 6)].reshape(1, DAYS)
    name, resolved, usable, flags, tail = next(month_methods(tuple(range(39)), (), scores, 0.05))
    assert name == "e_0.025" and resolved and usable[0] and tail[0] == 0.05
    assert np.flatnonzero(flags[0])[0] == 23
    assert not next(month_methods(tuple(range(38)), (), scores, 0.05))[1]
    labels = np.full(HOURS, ahu.NORMAL, dtype=object)
    labels[10:15] = labels[27:30] = "fault"
    state, onset, fault = window_truth(pd.DataFrame({"label": labels}), 0, np.array([0]))
    assert state.tolist() == ["onset"] and onset.tolist() == [10]
    assert np.flatnonzero(fault[0]).tolist() == [10, 11, 12, 13, 14]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--smoke", action="store_true")
    args = p.parse_args()
    smoke_check()
    start = perf_counter()
    frames, support = [], []
    for building in BUILDINGS[:1] if args.smoke else BUILDINGS:
        data, index, _ = ahu.load(AHU / "input" / f"{building}.csv", building)
        grid = pd.date_range(index[0], index[-1] + pd.Timedelta(hours=23), freq="h")
        for count, (unit, source) in enumerate(data.groupby("unit"), start=1):
            frame = source.set_index("start").reindex(grid)
            rows, stats = unit_results(building, unit, frame)
            frames.extend(rows)
            support.extend(stats)
            if args.smoke and count == 3:
                break
    decisions = pd.concat(frames, ignore_index=True)
    summary, fleet = summarize(decisions)
    seconds = perf_counter() - start
    if not args.smoke:
        out = ROOT / "results"
        out.mkdir(exist_ok=True)
        decisions.to_csv(out / "months.csv", index=False)
        pd.DataFrame(support).to_csv(out / "coverage.csv", index=False)
        summary.to_csv(out / "summary.csv", index=False)
        fleet.to_csv(out / "fleet.csv", index=False)
        (out / "runtime.json").write_text(
            json.dumps({"seconds": seconds, "rows": len(decisions)}) + "\n", encoding="utf-8"
        )
    print(f"{len(decisions)} decisions, {seconds:.2f} s")


if __name__ == "__main__":
    main()
