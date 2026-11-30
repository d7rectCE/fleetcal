"""Compare conditional empirical CDFs before fixed-horizon AHU detectors."""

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
sys.path.insert(0, str(ROOT.parent / "E20-calibrated-early-release"))
from run_ahu import (
    AHU,
    BANK_START,
    BUILDINGS,
    LATE,
    LEVELS,
    RANK_END,
    H,
    ahu,
    composition,
    first_fault,
    fleet,
    summarize,
)
from schedule import evaluate, prefix

sys.path.insert(0, str(AHU))
from operating_context import regime_profiles

MIN_SUPPORT = 48
SHRINKAGE = 96
EPSILON = 0.005


def empirical_cdf(ordered, values):
    lower = np.searchsorted(ordered, values, side="left")
    upper = np.searchsorted(ordered, values, side="right")
    return (0.5 * (lower + upper) + 0.5) / (len(ordered) + 1)


def cdf_profile(values, train, phase, setpoint, dates):
    sorted_global = np.sort(values[train])
    overall = empirical_cdf(sorted_global, values)
    tail = overall.copy()
    matched = np.zeros(len(values), dtype=bool)
    bytes_by_profile = [sorted_global.nbytes, sorted_global.nbytes]
    for phase_id in np.unique(phase):
        in_phase = phase == phase_id
        layers = [in_phase]
        layers.extend(in_phase & (setpoint == s) for s in np.unique(setpoint[in_phase & np.isfinite(setpoint)]))
        for cell_id, cell in enumerate(layers):
            observed = train & cell
            count = observed.sum()
            if count < MIN_SUPPORT or dates[observed].nunique() < 7:
                continue
            ordered = np.sort(values[observed])
            weight = count / (count + SHRINKAGE)
            tail[cell] = (1 - weight) * tail[cell] + weight * empirical_cdf(ordered, values[cell])
            if cell_id > 0:
                matched[cell] = True
            bytes_by_profile[1] += ordered.nbytes
    return overall, tail, matched, bytes_by_profile


def normalize(frame, *, fit_mask=None):
    shape = (len(frame), len(ahu.CHANNELS))
    empty = np.full(shape, np.nan)
    context, _, _ = regime_profiles(frame, fit_mask=fit_mask)
    base = context.get("setpoint", empty)
    observed = np.isfinite(base).all(axis=1)
    selected = np.arange(len(frame)) < ahu.FIT_DAYS * H if fit_mask is None else fit_mask
    train = observed & frame.label.eq(ahu.NORMAL).to_numpy() & selected
    probabilities = {name: empty.copy() for name in ("global_cdf", "conditional_cdf")}
    matched = np.zeros(shape, dtype=bool)
    memory = {name: 0 for name in probabilities}
    if train.sum() >= MIN_SUPPORT:
        phase = frame.index.hour.to_numpy() // 6 + 4 * (frame.index.day_of_week.to_numpy() >= 5)
        setpoint = np.floor(frame.setpoint.shift().to_numpy())
        dates = frame.index.normalize()
        for i, values in enumerate(base.T):
            common, adjusted, supported, sizes = cdf_profile(values, train, phase, setpoint, dates)
            for j, (name, score) in enumerate(zip(probabilities, (common, adjusted), strict=True)):
                probabilities[name][:, i] = np.where(observed, score, np.nan)
                memory[name] += sizes[j]
            matched[:, i] = supported & observed
    signals = {"hour": np.where(observed[:, None], context.get("hour", empty), np.nan), "setpoint": base}
    signals.update({name: ndtri(np.clip(values, EPSILON, 1 - EPSILON)) for name, values in probabilities.items()})
    return signals, probabilities, matched, memory


def tail_counts(values, supported):
    observed = np.isfinite(values)
    low, high = values < 0.05, values > 0.95
    outside = low | high
    exposed = outside[:, :-1] & observed[:, 1:]
    return {
        "observed": int(observed.sum()),
        "low": int(low.sum()),
        "high": int(high.sum()),
        "top_limit": int((values >= 1 - EPSILON).sum()),
        "after_tail": int(exposed.sum()),
        "consecutive_tail": int((exposed & outside[:, 1:]).sum()),
        "matched": int(supported.sum()),
    }


def diagnostics(probabilities, matched, normal, days):
    results, monthly = [], []
    calendar = days.to_period("M")
    for name, profile in probabilities.items():
        for i, channel in enumerate(ahu.CHANNELS):
            values = profile[:, i].reshape(-1, H)
            supported = matched[:, i].reshape(-1, H) if name == "conditional_cdf" else np.zeros_like(values, dtype=bool)
            for period, bounds in {
                "fit": slice(0, ahu.FIT_DAYS),
                "bank": slice(BANK_START, RANK_END),
                "late": slice(LATE, None),
            }.items():
                tags = {"profile": name, "channel": channel, "period": period}
                present = normal[bounds]
                if period != "fit":
                    results.append({**tags, **tail_counts(values[bounds][present], supported[bounds][present])})
                for month in calendar[bounds].unique():
                    included = present & (calendar[bounds] == month)
                    counts = tail_counts(values[bounds][included], supported[bounds][included])
                    monthly.append({**tags, "month": str(month), **counts})
    return results, monthly


def replay(building, unit, frame, days):
    truth, onset = ahu.classification(frame)
    normal = truth == "normal"
    active = first_fault(frame, onset)[LATE:]
    started = perf_counter()
    signals, probabilities, matched, memory = normalize(frame)
    norm_seconds = perf_counter() - started
    started = perf_counter()
    scale = normal[ahu.FIT_DAYS : BANK_START]
    scored = []
    normal_limit = np.abs(ndtri([EPSILON, 1 - EPSILON])).max()
    best_scores = ahu.rtu.score_paths(np.full((H, len(ahu.CHANNELS)), normal_limit), H)
    for profile, data in signals.items():
        for detector, path in ahu.rtu.score_paths(data, H).items():
            name = "mean_6h" if detector == "mean_1h" else detector
            if profile in probabilities:
                best = best_scores[detector]
                local_cap = float(np.nanmax(best))
                combined = composition(np.concatenate((path, best)), scale)
                joint, ceiling = combined[:-1], combined[-1]
                joint_cap = float(np.nanmax(ceiling)) if np.isfinite(ceiling).any() else np.inf
            else:
                joint = composition(path, scale)
                local_cap = joint_cap = np.inf
            scored.extend((profile, name, channel, path[:, :, i], local_cap) for i, channel in enumerate(ahu.CHANNELS))
            scored.append((profile, name, "group", joint, joint_cap))
    scores_seconds = perf_counter() - started
    started = perf_counter()
    event = truth[LATE:] == "onset"
    rows = []
    for profile, detector, channel, path, cap in scored:
        path = prefix(path, 5, 0.75)
        bank = path[BANK_START:RANK_END][normal[BANK_START:RANK_END]]
        for q in LEVELS if channel != "group" else (0.05,):
            coverage_available, hour, cutoff, usable = evaluate(bank, path[LATE:], q)
            available = coverage_available & (cutoff < cap)
            if np.any((hour > 0) & ~available):
                raise ValueError("An alarm crossed the supposed mathematical ceiling")
            flag = hour > 0
            timely = flag & event & active[np.arange(len(hour)), np.maximum(0, hour - 1)]
            delay = hour - onset[LATE:]
            rows.append(
                pd.DataFrame(
                    {
                        "building": building,
                        "unit": unit,
                        "day": days[LATE:],
                        "test_day": np.arange(len(hour)),
                        "truth": truth[LATE:],
                        "profile": "prefix",
                        "policy": "full" if profile == "setpoint" else profile,
                        "detector": detector,
                        "channel": channel,
                        "q": q,
                        "available": available,
                        "flag": flag,
                        "cutoff": cutoff,
                        "score_ceiling": cap,
                        "coverage_available": coverage_available,
                        "bank_usable": usable,
                        "bank_slots": len(bank),
                        "hour": hour,
                        "timely": timely,
                        "early": flag & event & (hour <= onset[LATE:]),
                        "delay": np.where(timely, delay, np.nan),
                        "penalized_delay": np.where(event, np.where(timely, delay, H - onset[LATE:]), np.nan),
                    }
                )
            )
    seconds = norm_seconds, scores_seconds, perf_counter() - started
    diagnostics_rows, monthly_rows = diagnostics(probabilities, matched, normal, days)
    diagnostic = [{"building": building, "unit": unit, **row} for row in diagnostics_rows]
    monthly = [{"building": building, "unit": unit, **row} for row in monthly_rows]
    sizes = {"building": building, "unit": unit, **memory}
    return rows, diagnostic, monthly, sizes, seconds


def name_profiles(table):
    # Reuse the E20 paired summary, with E10C setpoint as its reference arm.
    return (
        table.drop(columns="profile").rename(columns={"policy": "profile"}).replace({"profile": {"full": "setpoint"}})
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    details, tail_checks, monthly_checks, memory = [], [], [], []
    timings = np.zeros(3)
    reading = 0.0
    for building in BUILDINGS:
        start = perf_counter()
        source, days, _ = ahu.load(AHU / "input" / f"{building}.csv", building, include_setpoint=True)
        hours = pd.date_range(days[0], days[-1] + pd.Timedelta(hours=23), freq="h")
        reading += perf_counter() - start
        for number, (unit, rows) in enumerate(source.groupby("unit"), 1):
            path = rows.set_index("start").reindex(hours)
            runtime, diagnostics_rows, monthly_rows, sizes, phases = replay(building, unit, path, days)
            details.extend(runtime)
            tail_checks.extend(diagnostics_rows)
            monthly_checks.extend(monthly_rows)
            memory.append(sizes)
            timings += phases
            if args.smoke and number == 3:
                break
    data = pd.concat(details, ignore_index=True)
    paired, budget = summarize(data), fleet(data)
    times = dict(zip(("normalization", "scoring", "release"), timings.tolist(), strict=True))
    runtime = {
        "rows": len(data),
        "units": len(memory),
        "reading": reading,
        **times,
        "python": platform.python_version(),
    }
    if not args.smoke:
        destination = ROOT / "results"
        destination.mkdir(parents=True, exist_ok=True)
        for name, table in {"decisions.csv.gz": data, "paired.csv": paired, "fleet.csv": budget}.items():
            name_profiles(table).to_csv(destination / name, index=False)
        pd.DataFrame(tail_checks).to_csv(destination / "diagnostics.csv", index=False)
        pd.DataFrame(monthly_checks).to_csv(destination / "monthly.csv", index=False)
        pd.DataFrame(memory).to_csv(destination / "memory.csv", index=False)
        (destination / "runtime.json").write_text(json.dumps(runtime, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(runtime))


if __name__ == "__main__":
    main()
