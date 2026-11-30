"""Replay two labelled RTUs with frozen pooled and calendar-phase banks."""

import argparse
import json
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

import numpy as np
import pandas as pd
import run as rtu

HORIZON = 36
MINIMUM_OBSERVATIONS = 27
POLICIES = ("pooled", "two_phases", "four_phases")


def phase_keys(dates, policy):
    hours = dates.hour.to_numpy()
    if policy == "four_phases":
        return hours
    if policy == "two_phases":
        return np.where((6 <= hours) & (hours < 18), 6, 0)
    return np.zeros(len(hours), dtype=int)


def replay_stratified(bank, dates_bank, segments, dates, policy, level):
    calibration_rows = []
    segments_by_key = [[], []]
    bank_keys = phase_keys(dates_bank, policy)
    eligible_bank = rtu.covered(bank)
    maxima = rtu.maxima(bank)
    for category in np.unique(phase_keys(dates[0], policy)):
        values = maxima[(bank_keys == category) & eligible_bank]
        calibration = rtu.PeriodCalibration(
            values, horizon=HORIZON, level=level, minimum_observations=MINIMUM_OBSERVATIONS
        )
        available = np.isfinite(calibration.threshold)
        calibration_rows.append(
            {
                "category": category,
                "bank_size": len(values),
                "min_rank": calibration.minimum_tail,
                "threshold": calibration.threshold,
                "threshold_available": available,
            }
        )
        for index, (path, starts) in enumerate(zip(segments, dates)):
            selected = phase_keys(starts, policy) == category
            output = rtu.replay(path[selected], starts[selected], calibration)
            output.loc[~output["qualified"] | (not available), "alarm"] = pd.NA
            segments_by_key[index].append(output)
    return [pd.concat(parts).sort_index() for parts in segments_by_key], calibration_rows


def summarize(healthy, fault, fault_file_start):
    scored = healthy["alarm"].dropna().astype(int)
    hit = fault.loc[fault["alarm"].eq(1), "delay_minutes"]
    first = hit.index[0] + pd.Timedelta(minutes=hit.iloc[0]) if len(hit) else pd.NaT
    return {
        "health_total": len(healthy),
        "health_qualified": int(healthy["qualified"].sum()),
        "fault_total": len(fault),
        "fault_qualified": int(fault["qualified"].sum()),
        "fault_available": int(fault["alarm"].count()),
        "fault_flags": len(hit) if fault["alarm"].count() else None,
        "retrospective_first_alarm": first,
        "minutes_from_fault_file_start": (first - fault_file_start).total_seconds() / 60,
        **rtu.row(scored),
        "alarms": int(scored.sum()) if len(scored) else None,
    }


def summarize_common(baseline, candidate):
    row = {}
    for label, standard, phased in zip(("normal", "fault"), baseline, candidate):
        common = standard["alarm"].notna() & phased["alarm"].notna()
        row[f"{label}_common"] = int(common.sum())
        row[f"{label}_pooled_flags"] = int(standard.loc[common, "alarm"].sum()) if common.any() else None
        row[f"{label}_candidate_flags"] = int(phased.loc[common, "alarm"].sum()) if common.any() else None
    return row


def measure_site(site, frames, smoke, records):
    summary, banks, block_records, common_rows, budget_rows = records
    profile = rtu.Profile(frames["fit"], "hour")
    parts = [frames[key] for key in ("scale", "bank", "test", "fault_dates")]
    scale, bank, healthy, fault = [rtu.score_paths(profile.errors(frame) / profile.scale, HORIZON) for frame in parts]
    dates_bank, *dates = [part.index[::HORIZON] for part in parts[1:]]
    fault_file_start = dates[1][0]
    detectors = ("ewma",) if smoke else tuple(bank)
    for detector in detectors:
        paths = (bank[detector], healthy[detector], fault[detector])
        joint = rtu.joint_paths(scale[detector], *paths)
        local = [(name, *(path[:, :, index] for path in paths)) for index, name in enumerate(rtu.CHANNELS)]
        budget_flags = {policy: [] for policy in POLICIES}
        for name, reference, norm, fail in [*local, ("group", *joint)]:
            levels = (0.05,) if name == "group" else (0.05, 0.025)
            for level in levels:
                baseline = None
                for policy in POLICIES:
                    fields = {"site": site, "detector": detector, "channel": name, "q": level, "policy": policy}
                    replays, details = replay_stratified(reference, dates_bank, (norm, fail), dates, policy, level)
                    health, faulted = replays
                    if policy == "pooled":
                        baseline = replays
                    else:
                        common_rows.append({**fields, **summarize_common(baseline, replays)})
                    banks.extend({**fields, **detail} for detail in details)
                    summary.append({**fields, "start_hour": "all", **summarize(health, faulted, fault_file_start)})
                    for hour in (0, 6, 12, 18):
                        hourly = summarize(
                            health.loc[health.index.hour == hour],
                            faulted.loc[faulted.index.hour == hour],
                            fault_file_start,
                        )
                        summary.append({**fields, "start_hour": hour, **hourly})
                    for split, data in zip(("normal", "fault"), replays):
                        block_records.append(data.rename_axis("start").reset_index().assign(**fields, split=split))
                    if level == 0.025:
                        budget_flags[policy].append(health["alarm"])
        for policy, alarms in budget_flags.items():
            combined = pd.concat(alarms, axis=1).dropna().sum(axis=1)
            fields = {"site": site, "detector": detector, "policy": policy, "budget": 0.05}
            for hour in ("all", 0, 6, 12, 18):
                sample = combined if hour == "all" else combined.loc[combined.index.hour == hour]
                total = len(dates[0]) if hour == "all" else int((dates[0].hour == hour).sum())
                stats = rtu.row(sample)
                if sample.empty:
                    stats["alarms"] = None
                budget_rows.append({**fields, "start_hour": hour, "total": total, **stats})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=rtu.BASE / "input" / "rtu.zip")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    output = rtu.BASE / "results" / ("phase-smoke" if args.smoke else "phase-full")
    output.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    checksums = {}
    summary, banks, blocks, common, budget = [], [], [], [], []
    with ZipFile(args.archive) as source:
        for site, spec in rtu.SITES.items():
            normal, checksums[spec["normal"]] = rtu.load(source, spec["normal"])
            fault, checksums[spec["fault"]] = rtu.load(source, spec["fault"])
            frames = {
                key: rtu.take(normal if key != "fault_dates" else fault, spec[key])
                for key in ("fit", "scale", "bank", "test", "fault_dates")
            }
            measure_site(site, frames, args.smoke, (summary, banks, blocks, common, budget))
            if args.smoke:
                break
    pd.DataFrame(summary).to_csv(output / "summary.csv", index=False)
    pd.DataFrame(banks).to_csv(output / "banks.csv", index=False)
    pd.concat(blocks, ignore_index=True).to_csv(output / "blocks.csv", index=False)
    pd.DataFrame(common).to_csv(output / "matched.csv", index=False)
    pd.DataFrame(budget).to_csv(output / "budget.csv", index=False)
    info = {"source_csv_sha256": checksums, "total_seconds": perf_counter() - started}
    rendered = json.dumps(info, indent=2)
    (output / "run.json").write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
