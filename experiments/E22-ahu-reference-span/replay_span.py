"""Replay the same AHU dates after varying the calendar support of the fitted norm."""

import argparse
import json
import platform
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from scipy.special import ndtri

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E21-ahu-distributional-normalization"))
from replay_pit import (
    AHU,
    BUILDINGS,
    EPSILON,
    LEVELS,
    H,
    ahu,
    evaluate,
    first_fault,
    fleet,
    normalize,
    prefix,
    summarize,
    tail_counts,
)

FIT_END, SCALE_END, BANK_END, TEST_START = 180, 195, 255, 262


def fit_days(days):
    return {
        "first_60": days < 60,
        "recent_30": (days >= 150) & (days < FIT_END),
        "recent_60": (days >= 120) & (days < FIT_END),
        "recent_90": (days >= 90) & (days < FIT_END),
        "all_180": days < FIT_END,
        "spread_60": (days < FIT_END) & (days % 30 >= 20),
    }


def coverage_limits(labels):
    counts = []
    for days in (1, 7, 30):
        bank = labels[SCALE_END:BANK_END]
        holdout = labels[TEST_START:]
        slots = [int(len(segment) // days) for segment in (bank, holdout)]
        normals = [
            int((segment[: count * days].reshape(count, days) == "normal").all(axis=1).sum())
            for count, segment in zip(slots, (bank, holdout), strict=True)
        ]
        counts.append(
            {
                "horizon": days * H,
                "bank_slots": slots[0],
                "bank_normal": normals[0],
                "test_slots": slots[1],
                "test_normal": normals[1],
            }
        )
    return counts


def recorded_scores(inputs, normal, bounded_profiles):
    normal_limit = np.abs(ndtri([EPSILON, 1 - EPSILON])).max()
    best = ahu.rtu.score_paths(np.full((H, len(ahu.CHANNELS)), normal_limit), H)
    for profile, signal in inputs.items():
        for detector, path in ahu.rtu.score_paths(signal, H).items():
            name = "mean_6h" if detector == "mean_1h" else detector
            bounded = profile in bounded_profiles
            cap = float(np.nanmax(best[detector])) if bounded else None
            for i, channel in enumerate(ahu.CHANNELS):
                yield profile, name, channel, path[:, :, i], cap
            joint_fit = path[FIT_END:SCALE_END][normal[FIT_END:SCALE_END]]
            joint_scores = np.full(path.shape[:2], np.nan)
            joint_cap = None
            if ahu.rtu.covered(joint_fit[:, :, 0]).sum() >= 2:
                if bounded:
                    joint_scores, ceiling = ahu.rtu.joint_paths(joint_fit, path, best[detector])
                    joint_cap = max(0.0, float(np.nanmax(ceiling)))
                else:
                    joint_scores = ahu.rtu.joint_paths(joint_fit, path)[0]
            yield profile, name, "group", joint_scores, joint_cap


def tail_diagnostics(probabilities, matched, normal):
    for profile, values in probabilities.items():
        for i, channel in enumerate(ahu.CHANNELS):
            grid = values[:, i].reshape(-1, H)
            cells = matched[:, i].reshape(-1, H) if profile == "conditional_cdf" else np.zeros_like(grid, dtype=bool)
            for part, bounds in {"bank": slice(SCALE_END, BANK_END), "test": slice(TEST_START, None)}.items():
                selected = normal[bounds]
                yield {
                    "profile": profile,
                    "channel": channel,
                    "part": part,
                    **tail_counts(grid[bounds][selected], cells[bounds][selected]),
                }


def monitor(scores, labels, onset, active, dates, key):
    normal = labels == "normal"
    event = labels[TEST_START:] == "onset"
    for profile, detector, channel, raw, cap in scores:
        path = prefix(raw, 5, 0.75)
        bank = path[SCALE_END:BANK_END][normal[SCALE_END:BANK_END]]
        test_path = path[TEST_START:]
        path_has_score = np.isfinite(test_path).any(axis=1)
        for q in LEVELS if channel != "group" else (0.05,):
            available, hour, cutoff, usable = evaluate(bank, test_path, q, cap)
            flag = hour > 0
            timely = flag & event & active[np.arange(len(hour)), np.maximum(0, hour - 1)]
            delay = hour - onset[TEST_START:]
            yield pd.DataFrame(
                {
                    **key,
                    "day": dates[TEST_START:],
                    "test_day": np.arange(len(hour)),
                    "truth": labels[TEST_START:],
                    "profile": profile,
                    "detector": detector,
                    "channel": channel,
                    "q": q,
                    "available": available,
                    "flag": flag,
                    "cutoff": cutoff,
                    "score_ceiling": cap,
                    "path_has_score": path_has_score,
                    "bank_slots": len(bank),
                    "bank_usable": usable,
                    "hour": hour,
                    "timely": timely,
                    "early": flag & event & (hour <= onset[TEST_START:]),
                    "delay": np.where(timely, delay, np.nan),
                    "penalized_delay": np.where(event, np.where(timely, delay, H - onset[TEST_START:]), np.nan),
                }
            )


def replay(building, unit, frame, dates):
    labels, onset = ahu.classification(frame)
    normal = labels == "normal"
    active = first_fault(frame, onset)[TEST_START:]
    measured_normal = frame.label.eq(ahu.NORMAL).to_numpy() & np.isfinite(frame[ahu.CHANNELS].to_numpy()).all(axis=1)
    rows, diagnostics, support = [], [], []
    times = np.zeros(3)
    for variant, selected in fit_days(np.arange(len(dates))).items():
        mask = np.repeat(selected, H)
        key = {"building": building, "unit": unit, "policy": "full" if variant == "first_60" else variant}
        began = perf_counter()
        inputs, probabilities, matched, memory = normalize(frame, fit_mask=mask)
        times[0] += perf_counter() - began
        began = perf_counter()
        scores = list(recorded_scores(inputs, normal, probabilities))
        times[1] += perf_counter() - began
        began = perf_counter()
        rows.extend(monitor(scores, labels, onset, active, dates, key))
        times[2] += perf_counter() - began
        diagnostics.extend({**key, **values} for values in tail_diagnostics(probabilities, matched, normal))
        hours = measured_normal & mask
        support.append(
            {
                **key,
                "calendar_days": int(selected.sum()),
                "normal_hours": int(hours.sum()),
                "days_with_normal": int(hours.reshape(-1, H).any(axis=1).sum()),
                "normal_months": int(dates[hours.reshape(-1, H).any(axis=1)].to_period("M").nunique()),
                **memory,
            }
        )
    capacity = [{"building": building, "unit": unit, **row} for row in coverage_limits(labels)]
    return rows, diagnostics, support, capacity, times


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--smoke", action="store_true")
    args = cli.parse_args()
    cumulative = np.zeros(3)
    data, counts, support, capacity = [], [], [], []
    reading = 0.0
    units = 0
    for building in BUILDINGS:
        began = perf_counter()
        values, dates, _ = ahu.load(AHU / "input" / f"{building}.csv", building, include_setpoint=True)
        grid = pd.date_range(dates[0], periods=len(dates) * H, freq="h")
        reading += perf_counter() - began
        for i, (unit, samples) in enumerate(values.groupby("unit"), 1):
            frame = samples.set_index("start").reindex(grid)
            rows, diagnostics, sizes, limits, elapsed = replay(building, unit, frame, dates)
            units += 1
            cumulative += elapsed
            data.extend(rows)
            counts.extend(diagnostics)
            support.extend(sizes)
            capacity.extend(limits)
            if args.smoke and i >= 3:
                break
    decisions = pd.concat(data, ignore_index=True)
    paired, budget = summarize(decisions), fleet(decisions)
    seconds = dict(zip(("fit", "scoring", "release"), cumulative.tolist(), strict=True))
    runtime = {"rows": len(decisions), "units": units, "read": reading, **seconds, "python": platform.python_version()}
    if not args.smoke:
        out = ROOT / "results"
        out.mkdir(parents=True, exist_ok=True)
        for name, table in {
            "decisions.csv.gz": decisions,
            "paired.csv": paired,
            "fleet.csv": budget,
            "diagnostics.csv": pd.DataFrame(counts),
            "support.csv": pd.DataFrame(support),
            "capacity.csv": pd.DataFrame(capacity),
        }.items():
            table.rename(columns={"policy": "fit_window"}).replace({"fit_window": {"full": "first_60"}}).to_csv(
                out / name, index=False
            )
        (out / "runtime.json").write_text(json.dumps(runtime, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(runtime))


if __name__ == "__main__":
    main()
