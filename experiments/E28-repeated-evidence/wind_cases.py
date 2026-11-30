"""Run E28 on the monitored SCADA years without using labels for release."""

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

import numpy as np
from repeat_rule import possible_release, replay

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E27-segmented-month"))
from segmented_replay import E26, HORIZON, MISSING, NANO_HOUR, calendar, detector_paths, load_manifest, panel

LEVELS = (0.05, 0.1, 0.2)


def rows(farm, score, scope, order, nominal, level, paths, bank, members, labels, *, address):
    dates, opening, ending, proxy = labels
    period, parts, _, _ = paths.shape
    decision = replay(paths, bank, order, level, address=address)
    clock = dates.asi8[:, None] + np.arange(1, HORIZON + 1) * NANO_HOUR
    listed = opening != MISSING
    window = clock[:, :, None] >= opening[:, None, :] - 24 * NANO_HOUR
    window &= listed[:, None, :] & (clock[:, :, None] < ending[:, None, :])
    opportunity = (possible_release(paths, order, address=address) & window).any(axis=(1, 2))
    for i in range(period):
        date = dates[i]
        hour, member = int(decision.hour[i]), int(decision.selected[i])
        targeted = hour > 0 and member >= 0
        timely = bool(window[i, hour - 1, member]) if targeted else bool(hour and window[i, hour - 1].any())
        offset = None
        if timely:
            opened = opening[i, member] if targeted else opening[i, window[i, hour - 1]].min()
            offset = (int(clock[i, hour - 1]) - int(opened)) / NANO_HOUR
        yield {
            "farm": farm,
            "detector": score,
            "scope": scope,
            "unit": str(members[0]) if scope in ("model", "bonferroni") else "park",
            "parts": parts,
            "confirmations": order,
            "nominal": nominal,
            "level": level,
            "period": date.isoformat(),
            "year": date.year,
            "bank": bank.shape[1],
            "minimum_p": min(1, parts / (order * (bank.shape[1] + 1))),
            "cutoff": float(decision.thresholds[0]),
            "tail": decision.tail[i],
            "available": bool(decision.available[i]),
            "covered_slots": int(decision.covered_slots[i]),
            "hour": hour,
            "selected": members[member] if targeted else None,
            "proxy_null": bool(proxy[i].all()),
            "on_proxy_member": bool(proxy[i, member]) if targeted else None,
            "event": bool(listed[i].any()),
            "opportunity": bool(opportunity[i]),
            "timely": timely,
            "offset": offset,
        }


def single_farm(farm, spec, smoke):
    grid = calendar(smoke)
    _, starts, _, split = grid
    began = perf_counter()
    members, values, past_stops, test_stops, opening, ending, carry = panel(farm, spec, grid, smoke)
    months, _, size = values.shape
    proxy = (np.isfinite(values[split:]).mean(axis=1) >= 0.60) & ~test_stops.any(axis=1)
    dates = starts[split:]
    mark = ~carry.any(axis=1, keepdims=True)
    park_labels = (dates, np.where(mark, opening, MISSING), np.where(mark, ending, MISSING), proxy)
    timings = {"load_and_labels_s": perf_counter() - began, "paths_s": {}, "decisions_s": {}}
    output = []
    for parts in (1, 5):
        start = perf_counter()
        width = HORIZON // parts
        segments = values.reshape(months * parts, width, size)
        end = split * parts
        can_use = np.isfinite(segments[:end]).mean(axis=1) >= 0.60
        can_use &= ~past_stops.reshape(end, width, size).any(axis=1)
        paths_by_detector = detector_paths(segments, width)
        timings["paths_s"][parts] = perf_counter() - start
        start = perf_counter()
        for score, paths in paths_by_detector.items():
            maxima = paths[:end].max(axis=1)
            eligible = can_use & np.isfinite(maxima)
            test = paths[end:].reshape(-1, parts, width, size)
            joint = np.sort(maxima[eligible.all(axis=1)].max(axis=1))
            joint = np.broadcast_to(joint, (parts, len(joint)))
            for order in (1,) if parts == 1 else (1, 2, 3):
                for q in LEVELS:
                    output.extend(
                        rows(
                            farm, score, "park_addressed", order, q, q, test, joint, members, park_labels, address=True
                        )
                    )
                    if parts > 1 and order == 2:
                        output.extend(
                            rows(
                                farm,
                                score,
                                "park_global",
                                order,
                                q,
                                q,
                                test,
                                joint,
                                members,
                                park_labels,
                                address=False,
                            )
                        )
                    for i, member in enumerate(members):
                        col = slice(i, i + 1)
                        bank = np.sort(maxima[eligible[:, i], i])
                        bank = np.broadcast_to(bank, (parts, len(bank)))
                        labels = (dates, opening[:, col], ending[:, col], proxy[:, col])
                        for scope, level in (("model", q), ("bonferroni", q / size)):
                            output.extend(
                                rows(
                                    farm,
                                    score,
                                    scope,
                                    order,
                                    q,
                                    level,
                                    test[:, :, :, col],
                                    bank,
                                    (member,),
                                    labels,
                                    address=True,
                                )
                            )
        timings["decisions_s"][parts] = perf_counter() - start
    print(f"{farm}: {len(output)} SCADA decisions", flush=True)
    return farm, output, timings


def run_wind(smoke):
    results, timing = [], {}
    farms = load_manifest(E26)
    with ProcessPoolExecutor(max_workers=len(farms)) as executor:
        jobs = [executor.submit(single_farm, farm, config, smoke) for farm, config in farms.items()]
        for job in jobs:
            farm, rows, times = job.result()
            results.extend(rows)
            timing[farm] = times
    return results, timing
