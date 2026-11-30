"""Replay an equal allocation of the 720-hour budget across fixed subperiods."""

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
E26 = ROOT.parent / "E26-wind-forward-transfer"
sys.path.insert(0, str(E26))
from replay_forward import BUDGET, HORIZON, calendar, gate
from source import load_farm, load_manifest

# isort: split
from events import MISSING, NANO_HOUR, event_roles, interpret
from replay_wind import score_paths
from rules import emissions

from fleetcal import PeriodCalibration

DIVISIONS = (1, 2, 3, 5, 6, 10, 30)
POLICIES = ("telemetry", "no_stop_6h")


def panel(farm, spec, grid, smoke):
    hours, starts, indices, split = grid
    dates = starts[split:].asi8
    past_end = indices[split - 1, -1] + 1
    members, errors, past_stops, test_stops, roles = [], [], [], [], []
    for member, values, historical, forward, _ in load_farm(farm, spec, legacy=smoke, smoke=smoke):
        _, _, _, past, _ = interpret(historical, hours[:past_end])
        _, _, stops, future, _ = interpret(forward, hours)
        relevant = stops[(stops[:, 1] - stops[:, 0]) >= 6 * NANO_HOUR]
        members.append(member)
        errors.append(values.to_numpy()[indices])
        past_stops.append(past["no_stop_6h"][indices[:split]])
        test_stops.append(future["no_stop_6h"][indices[split:]])
        roles.append(event_roles(dates, HORIZON, relevant))
    errors, past_stops, test_stops = (np.stack(items, axis=2) for items in (errors, past_stops, test_stops))
    opening, ending, carry = (np.stack(columns, axis=1) for columns in zip(*roles, strict=True))
    return members, errors, past_stops, test_stops, opening, ending, carry


def detector_paths(segments, horizon, *, require_consecutive=True):
    by_detector = {}
    for series in segments.transpose(2, 0, 1):
        repeated = np.column_stack((series.ravel(), series.ravel()))
        for name, path in score_paths(repeated, horizon, require_consecutive=require_consecutive).items():
            by_detector.setdefault(name, []).append(path[:, :, 0])
    return {
        ("mean_6h" if name == "mean_1h" else name): gate(np.stack(paths, axis=2), "local10")
        for name, paths in by_detector.items()
    }


def minimum_rank(bank, maxima, divisions):
    if not len(bank):
        return np.full(maxima.shape, np.nan)
    numerator = 1 + len(bank) - np.searchsorted(np.sort(bank), maxima, side="left")
    return np.minimum(1, divisions * numerator / (len(bank) + 1))


def replay_decision(paths, bank, divisions, route):
    horizon = HORIZON // divisions
    cutoff = PeriodCalibration(bank, horizon=horizon, level=BUDGET / divisions).threshold
    local = paths.reshape(-1, divisions, horizon, paths.shape[-1])
    slots = np.isfinite(local).any(axis=(2, 3))
    monthly_maxima = paths.max(axis=(1, 2))
    empirical = np.where(slots.any(axis=1), minimum_rank(bank, monthly_maxima, divisions), np.nan)
    first = np.stack([emissions(window, cutoff, "one_early" if route else "uncapped_max") for window in paths])
    if not np.array_equal(first.any(axis=1), empirical <= BUDGET):
        raise RuntimeError("Monthly p-value and causal release disagree")
    return cutoff, slots, empirical, first


def monthly_rows(farm, detector, policy, divisions, scope, bank, paths, members, calendar_labels):
    dates, opening, ending, proxy = calendar_labels
    unit = "park" if scope == "park" else str(members[0])
    cutoff, slots, empirical, first = replay_decision(paths, bank, divisions, scope == "park")
    clock = dates.asi8[:, None] + np.arange(1, HORIZON + 1) * NANO_HOUR
    listed = opening != MISSING
    event_hours = clock[:, :, None] >= opening[:, None, :] - 24 * NANO_HOUR
    event_hours &= listed[:, None, :] & (clock[:, :, None] < ending[:, None, :])
    opportunity = (np.isfinite(paths) & event_hours).any(axis=(1, 2))
    for i, date in enumerate(dates):
        chosen = np.flatnonzero(first[i])
        member = int(chosen[0]) if chosen.size else -1
        hour = int(first[i, member]) if chosen.size else 0
        timely = bool(chosen.size and event_hours[i, hour - 1, member])
        offset = (int(clock[i, hour - 1]) - int(opening[i, member])) / NANO_HOUR if timely else None
        yield {
            "farm": farm,
            "unit": unit,
            "scope": scope,
            "period": date.isoformat(),
            "year": date.year,
            "detector": detector,
            "policy": policy,
            "divisions": divisions,
            "bank": len(bank),
            "cutoff": cutoff,
            "minimum_p": min(1, divisions / (len(bank) + 1)),
            "empirical_tail": empirical[i],
            "covered_slots": int(slots[i].sum()),
            "available": bool(np.isfinite(cutoff) and slots[i].any()),
            "proxy_null": bool(proxy[i].all()),
            "flag_on_proxy_member": bool(chosen.size and proxy[i, member]),
            "flag": bool(chosen.size),
            "selected": members[member] if chosen.size else None,
            "hour": hour,
            "event": bool(listed[i].any()),
            "opportunity": bool(opportunity[i]),
            "timely": timely,
            "offset": offset,
        }


def slot_rows(farm, detector, policy, divisions, bank, paths, dates, proxy):
    peak = paths.max(axis=(1, 2))
    tails = np.where(np.isfinite(peak), minimum_rank(bank, peak, 1), np.nan).reshape(-1, divisions)
    proxy = proxy.all(axis=1).reshape(-1, divisions)
    for i, date in enumerate(dates):
        for j in range(divisions):
            yield {
                "farm": farm,
                "detector": detector,
                "policy": policy,
                "divisions": divisions,
                "period": date.isoformat(),
                "year": date.year,
                "quarter": (date + pd.Timedelta(hours=j * (HORIZON // divisions))).quarter,
                "slot": j + 1,
                "proxy": bool(proxy[i, j]),
                "tail": tails[i, j],
                "floor": 1 / (len(bank) + 1),
            }


def replay_farm(farm, spec, smoke):
    grid = calendar(smoke)
    _, starts, _, split = grid
    began = perf_counter()
    members, values, past_stops, test_stops, opening, ending, carry = panel(farm, spec, grid, smoke)
    count, _, size = values.shape
    dates = starts[split:]
    proxy = (np.isfinite(values[split:]).mean(axis=1) >= 0.60) & ~test_stops.any(axis=1)
    clean_start = ~carry.any(axis=1, keepdims=True)
    park_labels = (dates, np.where(clean_start, opening, MISSING), np.where(clean_start, ending, MISSING), proxy)
    stages = {"load_and_labels_s": perf_counter() - began, "score_s": {}, "replay_s": {}}
    rows, diagnostic = [], []
    for divisions in (1, 5, 10) if smoke else DIVISIONS:
        before_score = perf_counter()
        length = HORIZON // divisions
        segments = values.reshape(count * divisions, length, size)
        bank_end = split * divisions
        coverage = np.isfinite(segments).mean(axis=1) >= 0.60
        normal = ~past_stops.reshape(-1, length, size).any(axis=1)
        proxy_slot = coverage[bank_end:] & ~test_stops.reshape(-1, length, size).any(axis=1)
        all_paths = detector_paths(segments, length)
        stages["score_s"][divisions] = perf_counter() - before_score
        elapsed = {}
        for detector, paths in all_paths.items():
            before_decisions = perf_counter()
            maxima = paths[:bank_end].max(axis=1)
            can_use = np.isfinite(maxima) & coverage[:bank_end]
            test = paths[bank_end:].reshape(-1, HORIZON, size)
            for policy in POLICIES:
                eligible = can_use if policy == "telemetry" else can_use & normal
                joint = maxima[eligible.all(axis=1)].max(axis=1)
                rows.extend(monthly_rows(farm, detector, policy, divisions, "park", joint, test, members, park_labels))
                diagnostic.extend(
                    slot_rows(farm, detector, policy, divisions, joint, paths[bank_end:], dates, proxy_slot)
                )
                for idx, member in enumerate(members):
                    col = slice(idx, idx + 1)
                    labels = (dates, opening[:, col], ending[:, col], proxy[:, col])
                    local = maxima[eligible[:, idx], idx]
                    rows.extend(
                        monthly_rows(
                            farm, detector, policy, divisions, "model", local, test[:, :, col], (member,), labels
                        )
                    )
            elapsed[detector] = perf_counter() - before_decisions
        stages["replay_s"][divisions] = elapsed
    print(f"{farm}: {len(rows)} monthly decisions and {len(diagnostic)} slot rows", flush=True)
    return farm, rows, diagnostic, stages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    farms = load_manifest(E26)
    results, diagnostic, audit = [], [], {}
    with ProcessPoolExecutor(max_workers=len(farms)) as pool:
        jobs = [pool.submit(replay_farm, farm, design, args.smoke) for farm, design in farms.items()]
        for job in jobs:
            farm, rows, slots, timers = job.result()
            results.extend(rows)
            diagnostic.extend(slots)
            audit[farm] = timers
    out = ROOT / "results" / ("smoke" if args.smoke else "full")
    out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(results).to_csv(out / "decisions.csv", index=False)
    pd.DataFrame(diagnostic).to_csv(out / "slots.csv", index=False)
    (out / "timing.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
