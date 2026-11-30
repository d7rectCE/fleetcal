"""Replay observable-regime weights on a chronological AHU archive."""

import argparse
import json
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

from fleetcal import PeriodCalibration

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E16-tail-extrapolation"))
from run_tail import AHU, BANK_START, BUILDINGS, ahu, signal_paths, weeks_interval

MODES = ("uniform", "stratified", "development", "rolling", "late_oracle")
LEVELS = (0.025, 0.05)
H = ahu.HORIZON
RANK_END = BANK_START + 90
DEV_START = RANK_END + 7
DEV_END = DEV_START + 36
LATE = DEV_END + 7
K = 8
WINDOW = 36


def context(frame, days):
    source = frame.setpoint.to_numpy().reshape(-1, H)
    temperature = np.full(len(days), 3, dtype=int)
    for day, values in enumerate(source[:-1, -6:], start=1):
        observed = values[np.isfinite(values)]
        if len(observed) >= 3:
            temperature[day] = np.searchsorted([22, 24], np.median(observed), side="right")
    return temperature + 4 * (days.day_of_week.to_numpy() >= 5)


def counts(categories):
    return np.bincount(categories, minlength=K)


def weight_ratio(source, target, prior):
    observed = source > 0
    weights = np.zeros(K, dtype=float)
    weights[observed] = (target[observed] + prior) / (source[observed] + prior)
    return weights


def first_fault(frame, onset):
    labels = frame.label
    fault = (labels.notna() & ~labels.eq(ahu.NORMAL)).to_numpy().reshape(-1, H)
    ticks = np.arange(H)
    active = np.logical_and.accumulate(np.where(ticks < onset[:, None], True, fault), axis=1)
    return active & (ticks >= onset[:, None])


def build_calibration(mode, q, code, refs, bank_codes, source, modes):
    if mode == "uniform":
        return PeriodCalibration(refs, horizon=H, level=q)
    if source[code] == 0:
        return None
    if mode == "stratified":
        return PeriodCalibration(refs[bank_codes == code], horizon=H, level=q)
    ratio = modes[mode]
    if ratio is None or ratio[code] == 0:
        return None
    return PeriodCalibration(refs, horizon=H, level=q, reference_weights=ratio[bank_codes], test_weight=ratio[code])


def unit_rows(building, unit, frame, days):
    truth, onset = ahu.classification(frame)
    normal = truth == "normal"
    codes = context(frame, days)
    active = first_fault(frame, onset)
    started = perf_counter()
    paths = signal_paths(frame, normal)
    path_seconds = perf_counter() - started
    rows = []
    started = perf_counter()
    for (detector, channel), path in paths.items():
        maxima = ahu.rtu.maxima(path)
        eligible = np.isfinite(maxima)
        historical = np.arange(BANK_START, RANK_END)
        selected = historical[normal[historical] & eligible[historical]]
        reference, bank_codes = maxima[selected], codes[selected]
        source = counts(bank_codes)
        dev = np.arange(DEV_START, DEV_END)
        dev = dev[(dev < len(days)) & normal[dev] & eligible[dev]]
        late = np.arange(LATE, len(days))
        oracle = late[normal[late] & eligible[late]]
        target_delayed = weight_ratio(source, counts(codes[dev]), 0.5) if len(dev) >= 10 else None
        target_oracle = weight_ratio(source, counts(codes[oracle]), 0)
        for q in LEVELS:
            frozen = {
                (mode, code): build_calibration(
                    mode,
                    q,
                    code,
                    reference,
                    bank_codes,
                    source,
                    {"development": target_delayed, "late_oracle": target_oracle},
                )
                for mode in MODES
                if mode != "rolling"
                for code in range(K)
            }
            for t in [*range(DEV_START, DEV_END), *late]:
                code = codes[t]
                all_modes = MODES if t >= LATE else MODES[:1]
                for mode in all_modes:
                    if mode == "rolling":
                        earlier = counts(codes[t - WINDOW : t])
                        ratios = {"rolling": weight_ratio(source, earlier, 0.5)}
                        cal = build_calibration(mode, q, code, reference, bank_codes, source, ratios)
                    else:
                        cal = frozen[mode, code]
                    available = eligible[t] and cal is not None and cal.rank_floor <= q
                    crossing = np.flatnonzero(path[t] > cal.threshold) if available else np.array([], dtype=int)
                    at = int(crossing[0]) if len(crossing) else None
                    timely = truth[t] == "onset" and at is not None and active[t, at]
                    rows.append(
                        {
                            "building": building,
                            "unit": unit,
                            "day": days[t],
                            "test_day": t - LATE,
                            "stage": "late" if t >= LATE else "development",
                            "truth": truth[t],
                            "channel": channel,
                            "detector": detector,
                            "mode": mode,
                            "q": q,
                            "context": code,
                            "bank": len(reference),
                            "in_context": source[code],
                            "test_weight": cal.test_weight if cal else None,
                            "available": available,
                            "flag": at is not None,
                            "alarm_hour": at + 1 if at is not None else None,
                            "timely": timely,
                            "delay": at + 1 - onset[t] if timely else None,
                            "early": truth[t] == "onset" and at is not None and at < onset[t],
                        }
                    )
    return rows, path_seconds, perf_counter() - started


def summarize(rows):
    keys = ["building", "channel", "detector", "q"]
    output = []
    for key, modes in rows[rows.stage.eq("late")].groupby(keys):
        reference = modes[modes["mode"].eq("uniform")].set_index(["unit", "day"])
        for label, data in modes.groupby("mode"):
            matched = data.set_index(["unit", "day"]).merge(
                reference[["available", "flag", "timely", "delay"]],
                left_index=True,
                right_index=True,
                suffixes=("", "_uniform"),
                validate="one_to_one",
            )
            common = matched.available & matched.available_uniform
            normal = matched[matched.truth.eq("normal")]
            null_compare = normal.loc[common.loc[normal.index]]
            events = matched[matched.truth.eq("onset")]
            hits = events.loc[common.loc[events.index]]
            retained = hits.loc[hits.timely & hits.timely_uniform]
            output.append(
                {
                    **dict(zip(keys, key, strict=True)),
                    "mode": label,
                    "normal_total": len(normal),
                    "available": int(normal.available.sum()),
                    "false": int(normal.flag.sum()),
                    "uniform_available": int(normal.available_uniform.sum()),
                    "common_normal": len(null_compare),
                    "common_false": int(null_compare.flag.sum()),
                    "common_uniform_false": int(null_compare.flag_uniform.sum()),
                    "timely": int(events.timely.sum()),
                    "early": int(events.early.sum()),
                    "common_onsets": len(hits),
                    "common_hit": int(hits.timely.sum()),
                    "common_uniform_hit": int(hits.timely_uniform.sum()),
                    "common_retained": len(retained),
                    "paired_change_hours": (retained.delay - retained.delay_uniform).median(),
                    "weekly_intervals": json.dumps(weeks_interval(matched)),
                }
            )
    return pd.DataFrame(output)


def decompose(rows):
    keys = ["building", "channel", "detector", "q"]
    data = rows[rows["mode"].eq("uniform") & rows.available & rows.truth.eq("normal")]
    summary = []
    for key, group in data.groupby(keys):
        by_cell = group.groupby(["unit", "context", "stage"]).flag.agg(["sum", "size"]).unstack("stage", fill_value=0)
        by_cell = by_cell.reindex(
            columns=pd.MultiIndex.from_product([["sum", "size"], ["development", "late"]]), fill_value=0
        )
        cells = by_cell[(by_cell["size"] >= 3).all(axis=1)]
        size = cells["size"].sum()
        p = cells["size"] / size
        r = cells["sum"] / cells["size"]
        summary.append(
            {
                **dict(zip(keys, key, strict=True)),
                "cells": len(cells),
                "early_count": int(size.development),
                "late_count": int(size.late),
                "total_late": int(group.stage.eq("late").sum()),
                "early_rate": float((p.development * r.development).sum()) if len(cells) else np.nan,
                "late_rate": float((p.late * r.late).sum()) if len(cells) else np.nan,
                "composition": float(((p.late - p.development) * r.development).sum()) if len(cells) else np.nan,
                "within": float((p.late * (r.late - r.development)).sum()) if len(cells) else np.nan,
            }
        )
    return pd.DataFrame(summary)


def fleet(rows):
    chosen = rows[rows.stage.eq("late") & rows.truth.eq("normal") & rows.q.eq(0.025) & rows.channel.ne("group")]
    keys = ["building", "detector", "mode"]
    days = chosen.groupby([*keys, "unit", "day"], as_index=False).agg(
        both=("available", "all"),
        flags=("flag", "sum"),
    )
    days["jointly_available_flags"] = days["flags"].where(days.both, 0)
    return days.groupby(keys, as_index=False).agg(
        blocks=("day", "size"),
        both_available=("both", "sum"),
        false=("flags", "sum"),
        false_both=("jointly_available_flags", "sum"),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    read = scoring = calibrating = 0.0
    rows = []
    for building in BUILDINGS[:1] if args.smoke else BUILDINGS:
        start = perf_counter()
        data, days, _ = ahu.load(AHU / "input" / f"{building}.csv", building, include_setpoint=True)
        grid = pd.date_range(days[0], days[-1] + pd.Timedelta(hours=23), freq="h")
        read += perf_counter() - start
        for i, (unit, stream) in enumerate(data.groupby("unit"), start=1):
            result, paths, decision = unit_rows(building, unit, stream.set_index("start").reindex(grid), days)
            rows.extend(result)
            scoring += paths
            calibrating += decision
            if args.smoke and i == 3:
                break
    data = pd.DataFrame(rows)
    comparisons, diagnosis, budget = summarize(data), decompose(data), fleet(data)
    details = {"rows": len(data), "read_seconds": read, "path_seconds": scoring, "decision_seconds": calibrating}
    if not args.smoke:
        destination = ROOT / "results"
        destination.mkdir(exist_ok=True)
        data.to_csv(destination / "replay.csv.gz", index=False)
        comparisons.to_csv(destination / "paired.csv", index=False)
        diagnosis.to_csv(destination / "decomposition.csv", index=False)
        budget.to_csv(destination / "fleet.csv", index=False)
        (destination / "runtime.json").write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(details))


if __name__ == "__main__":
    main()
