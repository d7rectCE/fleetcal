"""Chronological replay of fixed wind detector paths and period thresholds."""

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter

import numpy as np
import pandas as pd
from source import ROOT, hourly_index, load_farm, load_manifest

# isort: split
from events import MISSING, NANO_HOUR, event_roles, interpret
from replay_wind import score_paths
from schedule import prefix

sys.path.insert(0, str(ROOT.parent / "E25-capped-fleet"))
from rules import emissions

from fleetcal import CappedFleetCalibration, PeriodCalibration

HORIZON = 720
BUDGET = 0.05
POLICIES = ("telemetry", "no_forced", "no_stop_6h")
GATES = ("sync25", "local25", "local10")


def calendar(legacy):
    hours = hourly_index(2020, 2023 if legacy else 2025)
    starts = [hours[0] + pd.Timedelta(hours=i * HORIZON) for i in range(24)]
    for year in range(2022, 2023 if legacy else 2025):
        midnight = pd.Timestamp(year, 1, 1, tz="UTC")
        starts.extend(midnight + pd.Timedelta(hours=i * HORIZON) for i in range(12))
    starts = pd.DatetimeIndex(starts).as_unit("ns")
    offsets = hours.get_indexer(starts)
    if (offsets < 0).any() or (np.diff(offsets) < HORIZON).any() or offsets[-1] + HORIZON > len(hours):
        raise ValueError("Invalid or overlapping UTC replay windows")
    return hours.asi8, starts, offsets[:, None] + np.arange(HORIZON), 24 if legacy else 36


def unit_data(member, grid):
    turbine, residuals, historical, events, audit = member
    hours, starts, indices, split = grid
    values = residuals.to_numpy()[indices]
    old_hours = hours[: indices[split - 1, -1] + 1]
    _, forced, _, long, old_audit = interpret(historical, old_hours)
    _, _, stops, test_long, test_audit = interpret(events, hours)
    telemetry = np.isfinite(values).mean(axis=1) >= 0.60
    bank_indices = indices[:split]
    bank = {
        "telemetry": telemetry[:split],
        "no_forced": telemetry[:split] & ~forced[bank_indices].any(axis=1),
        "no_stop_6h": telemetry[:split] & ~long["no_stop_6h"][bank_indices].any(axis=1),
    }
    long_stops = stops[np.diff(stops, axis=1).ravel() >= 6 * NANO_HOUR]
    event = event_roles(starts[split:].asi8, HORIZON, long_stops)
    is_proxy = telemetry[split:] & ~test_long["no_stop_6h"][indices[split:]].any(axis=1)
    duplicate = np.column_stack((values.ravel(), values.ravel()))
    detector_paths = {
        "mean_6h" if name == "mean_1h" else name: path[:, :, 0]
        for name, path in score_paths(duplicate, HORIZON).items()
    }
    return turbine, bank, event, is_proxy, detector_paths, {**audit, "bank_events": old_audit, "events": test_audit}


def gate(raw, name):
    if name == "sync25":
        # np.max propagates a missing score from any member.
        admitted = np.isfinite(prefix(raw.max(axis=2), 5, 0.75))
        return np.where(admitted[..., None], raw, -np.inf)
    minimum = 0.10 if name == "local10" else 0.25
    clock = np.stack(
        [prefix(path, 5, 0.75, minimum_fraction=minimum) for path in raw.transpose(2, 0, 1)],
        axis=2,
    )
    return np.where(np.isfinite(clock), clock, -np.inf)


def assess(farm, members, grid):
    _, starts, _, split = grid
    names, roles, events, proxies, scores, audits = zip(*members, strict=True)
    opening, ending, carry = (np.stack(array, axis=1) for array in zip(*events, strict=True))
    proxy = np.stack(proxies, axis=1)
    dates = starts[split:]
    clock = dates.asi8[:, None] + np.arange(1, HORIZON + 1) * NANO_HOUR
    rows = []
    for detector in scores[0]:
        raw = np.stack([member[detector] for member in scores], axis=2)
        for release in GATES:
            paths = gate(raw, release)
            maxima = paths.max(axis=1)
            for policy in POLICIES:
                admit_bank = np.stack([role[policy] for role in roles], axis=1) & np.isfinite(maxima[:split])
                bank = maxima[:split]
                test = paths[split:]
                for position, turbine in enumerate(names):
                    local_bank = bank[admit_bank[:, position], position]
                    for level in (BUDGET, BUDGET / len(names)):
                        cutoff = PeriodCalibration(local_bank, horizon=HORIZON, level=level).threshold
                        rows.extend(
                            decisions(
                                farm,
                                turbine,
                                dates,
                                detector,
                                release,
                                policy,
                                level,
                                local_bank,
                                cutoff,
                                test[:, :, position : position + 1],
                                clock,
                                opening[:, position : position + 1],
                                ending[:, position : position + 1],
                                proxy[:, position : position + 1],
                                (turbine,),
                                False,
                            )
                        )
                joint = bank[admit_bank.all(axis=1)]
                cutoff = CappedFleetCalibration(joint, max_alerts=1, budget=BUDGET).threshold
                # As in E24, any carried event disables the park's evaluation of a new event.
                clean_start = ~carry.any(axis=1)
                rows.extend(
                    decisions(
                        farm,
                        "park",
                        dates,
                        detector,
                        release,
                        policy,
                        BUDGET,
                        joint.max(axis=1),
                        cutoff,
                        test,
                        clock,
                        np.where(clean_start[:, None], opening, MISSING),
                        np.where(clean_start[:, None], ending, MISSING),
                        proxy,
                        names,
                        True,
                    )
                )
    return rows, dict(zip(names, audits, strict=True))


def decisions(
    farm,
    unit,
    dates,
    detector,
    release,
    policy,
    level,
    bank,
    cutoff,
    paths,
    clock,
    opening,
    ending,
    proxy,
    members,
    capped,
):
    listed = opening != MISSING
    vicinity = listed[:, None, :] & (clock[..., None] >= opening[:, None, :] - 24 * NANO_HOUR)
    vicinity &= clock[..., None] < ending[:, None, :]
    for index, (date, path) in enumerate(zip(dates, paths, strict=True)):
        covered = bool(np.isfinite(path).any())
        available = bool(np.isfinite(cutoff) and covered)
        tail = float((1 + (bank >= path.max()).sum()) / (len(bank) + 1)) if len(bank) and covered else None
        hours = emissions(path, cutoff, "one_early" if capped else "uncapped_max")
        selected = np.flatnonzero(hours)
        position = int(selected[0]) if len(selected) else -1
        if (position >= 0) != (tail is not None and tail <= level):
            raise RuntimeError("Period tail and fixed-threshold replay disagree")
        hour = int(hours[position]) if position >= 0 else 0
        timing, delay = None, None
        if position >= 0 and listed[index].any():
            if not listed[index, position]:
                timing = "other_member"
            else:
                alarm = clock[index, hour - 1]
                start = opening[index, position]
                delay = (int(alarm) - int(start)) / NANO_HOUR
                if alarm >= ending[index, position]:
                    timing = "after_end"
                elif delay >= 0:
                    timing = "during"
                elif delay >= -24:
                    timing = "within_24h_before"
                else:
                    timing = "early"
        yield {
            "farm": farm,
            "unit": str(unit),
            "period": date.isoformat(),
            "year": date.year,
            "detector": detector,
            "release": release,
            "bank_policy": policy,
            "level": level,
            "bank": len(bank),
            "minimum_p": 1 / (len(bank) + 1),
            "cutoff": cutoff,
            "available": available,
            "path_covered": covered,
            "empirical_tail": tail,
            "proxy_null": bool(proxy[index].all()),
            "flag_on_proxy_member": bool(position >= 0 and proxy[index, position]),
            "event": bool(listed[index].any()),
            "opportunity": bool((vicinity[index] & np.isfinite(path)).any()),
            "flag": position >= 0,
            "hour": hour,
            "selected": members[position] if position >= 0 else None,
            "timely": timing in ("within_24h_before", "during"),
            "timing": timing,
            "delay_hours": delay,
        }


def replay_farm(farm, spec, grid, legacy, smoke, reconstruct_export):
    start = perf_counter()
    raw_members = list(
        load_farm(farm, spec, legacy=legacy, smoke=legacy or smoke, reconstruct_export=reconstruct_export)
    )
    loaded = perf_counter()
    members = [unit_data(member, grid) for member in raw_members]
    scored = perf_counter()
    rows, checks = assess(farm, members, grid)
    audit = {
        "units": checks,
        "load_s": loaded - start,
        "labels_and_score_s": scored - loaded,
        "replay_s": perf_counter() - scored,
    }
    print(f"{farm}: {len(rows)} replay rows", flush=True)
    return farm, rows, audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--legacy-smoke", action="store_true")
    mode.add_argument("--smoke", action="store_true")
    parser.add_argument("--original-export", action="store_true", help="Reproduce the strict-duplicate failure")
    args = parser.parse_args()
    grid = calendar(args.legacy_smoke)
    inputs = load_manifest(ROOT)
    results, audits = [], {}
    with ProcessPoolExecutor(max_workers=len(inputs)) as pool:
        jobs = [
            pool.submit(replay_farm, farm, spec, grid, args.legacy_smoke, args.smoke, not args.original_export)
            for farm, spec in inputs.items()
        ]
        for job in jobs:
            farm, rows, audit = job.result()
            results.extend(rows)
            audits[farm] = audit
    if args.legacy_smoke:
        label = "legacy-smoke"
    else:
        label = ("smoke" if args.smoke else "full") + ("" if args.original_export else "-reconstructed")
    out = ROOT / "results" / label
    out.mkdir(exist_ok=True, parents=True)
    pd.DataFrame(results).to_csv(out / "decisions.csv", index=False)
    (out / "audit.json").write_text(json.dumps(audits, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
