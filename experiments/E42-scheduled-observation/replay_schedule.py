"""Calibrate fixed nominal observation schedules on physically labelled cycles."""

import argparse
import json
import platform
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from scipy.stats import beta

from fleetcal.period import empirical_tail, strict_threshold

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E37-hydraulic-weak-faults"))
from replay_weak_faults import CASES, EXPECTED, SEEDS, SENSORS, H, load, phase_residuals, setting_indices

CHECKS = np.arange(10, H + 1, 5)
SCHEDULES = ("full", "staggered", "early_gap", "unexpected")
METHODS = ("mixed", "same", "sync", "projected", "guarded")
LEVEL = 0.05


def schedules():
    second = np.arange(1, H + 1)[:, None]
    sensor = np.arange(len(SENSORS))
    full = np.ones((H, len(SENSORS)), dtype=bool)
    staggered = (second + sensor) % 3 != 0
    early_gap = full.copy()
    early_gap[:20, 0] = False
    early_gap[3::4, 1] = False
    return np.stack((full, staggered, early_gap))


def fit_residuals(data, rows, fit):
    settings = rows.shape[-1]
    residual = np.stack(
        [phase_residuals(data[sensor][rows].reshape(-1, settings, H), fit) for sensor in SENSORS], axis=-1
    )
    training = residual[0, fit]
    tables = np.quantile(training, np.arange(1, 256) / 256, axis=(0, 1)).T
    ranked = np.stack([np.searchsorted(table, residual[..., k]) / 256 for k, table in enumerate(tables)], axis=-1)
    center = ranked[0, fit].mean(axis=(0, 1))
    spread = np.maximum(ranked[0, fit].std(axis=(0, 1)), 1e-12)
    return residual, (ranked - center) / spread - 0.10, np.quantile(training, 0.90, axis=(0, 1))


def detector_paths(residual, increments, observed):
    """Both paths use the same instantaneous and ten-second observation requirement."""
    live = np.broadcast_to(observed, residual.shape)
    memory = np.zeros(residual.shape[:-2] + (len(SENSORS),))
    cumulative = np.empty_like(residual)
    for t in range(H):
        memory = np.where(live[..., t, :], np.maximum(0, memory + increments[..., t, :]), memory)
        cumulative[..., t, :] = memory
    count = np.lib.stride_tricks.sliding_window_view(live, 10, axis=-2)[..., CHECKS - 10, :, :].sum(axis=-1)
    visible = live[..., CHECKS - 1, :] & (count >= 4)
    values = np.where(live, residual, 0.0)
    sums = np.lib.stride_tricks.sliding_window_view(values, 10, axis=-2)[..., CHECKS - 10, :, :].sum(axis=-1)
    return {
        "cusum": np.where(visible, cumulative[..., CHECKS - 1, :], -np.inf),
        "mean": np.divide(sums, count, where=visible, out=np.full_like(sums, -np.inf)),
    }


def monitor_paths(paths, full, fit):
    train = full[0, fit].max(axis=1)
    center = np.median(train, axis=0)
    unit = np.maximum(np.quantile(train, 0.90, axis=0) - center, np.maximum(0.1 * np.abs(center), 1e-12))
    normalized = (paths - center) / unit
    group = normalized.max(axis=-1)
    synchronous = np.where(np.isfinite(paths).all(axis=-1), group, -np.inf)
    return np.concatenate((group[..., None], synchronous[..., None], paths), axis=-1)


def observation_states(residual, alert_size):
    plan = schedules()
    unexpected = plan[1] & ((np.arange(H)[:, None] < 20) | (residual <= alert_size))
    losses = plan[1] & ~unexpected
    return plan, unexpected, losses


def first_loss(missing):
    return np.where(missing.any(axis=-1), missing.argmax(axis=-1) + 1, H + 1)


def evaluate_rank(path, bank, levels, first_missing):
    peak = float(path.max())
    m = len(bank)
    p = empirical_tail(bank, peak) if m and np.isfinite(peak) else None
    for level in levels:
        cut = strict_threshold(bank, level)
        when = np.flatnonzero(path > cut)
        at = int(CHECKS[when[0]]) if when.size else None
        if (at is not None) != (p is not None and p <= level):
            raise AssertionError("First flag does not agree with its period rank")
        if at is not None:
            status = "alarm"
        elif first_missing <= H:
            status = "insufficient_observations"
        elif not m:
            status = "insufficient_reference"
        elif not np.isfinite(cut):
            status = "unreachable_threshold"
        elif p is None:
            status = "insufficient_observations"
        else:
            status = "no_alarm"
        available = status in ("alarm", "no_alarm")
        yield {
            "q": level,
            "bank": m,
            "peak": peak if np.isfinite(peak) else None,
            "threshold": cut if np.isfinite(cut) else None,
            "prefix_rank": p,
            "tail": p if available else None,
            "alarm_at": at,
            "available": available,
            "status": status,
            "first_missing": first_missing if first_missing <= H else None,
        }


def score_split(data, rows, fit, output_metadata):
    started = perf_counter()
    residual, increments, alert_size = fit_residuals(data, rows, fit)
    fit_seconds = perf_counter() - started
    plan, unexpected, losses = observation_states(residual, alert_size)
    scored_at = perf_counter()
    planned = [detector_paths(residual, increments, visible) for visible in plan]
    built_at = perf_counter()
    extra = detector_paths(residual, increments, unexpected)
    paths = {
        detector: np.stack([monitor_paths(result[detector], planned[0][detector], fit) for result in (*planned, extra)])
        for detector in extra
    }
    # First planned but unavailable point, in real seconds, by portfolio and channel.
    missing = np.concatenate((first_loss(losses.any(axis=-1))[..., None], first_loss(losses.swapaxes(-1, -2))), axis=-1)
    sample = (0, fit[0])
    timing_at = perf_counter()
    for _ in range(120):
        detector_paths(residual[sample], increments[sample], plan[1])
    output_metadata.update(
        fit_seconds=fit_seconds,
        planned_scores_seconds=built_at - scored_at,
        scores_and_group_paths_seconds=timing_at - scored_at,
        two_scores_us_per_panel=1e6 * (perf_counter() - timing_at) / 120,
    )
    return paths, missing


def split_decisions(paths, first_missing, settings, chosen, evaluated, scheduled, rows):
    channels = [("group", "array", 0, (LEVEL, 0.10, 0.20))]
    channels.extend(("local", name, k + 2, (LEVEL, LEVEL / len(SENSORS))) for k, name in enumerate(SENSORS))
    for index in evaluated:
        donors = chosen[chosen != index]
        for label, channel, col, levels in channels:
            for scenario, schedule in enumerate(SCHEDULES):
                declared = 1 if schedule == "unexpected" else scenario
                selected = donors[scheduled[donors] == declared]
                for method in METHODS:
                    draw_col = 1 if method == "sync" and col == 0 else col
                    if method == "mixed" or method == "sync":
                        known = paths[scheduled[donors], 0, donors, :, draw_col]
                    elif method == "same":
                        known = paths[declared, 0, selected, :, draw_col]
                    else:
                        known = paths[declared, 0, donors, :, draw_col]
                    peaks = known.max(axis=1)
                    bank = np.sort(peaks[np.isfinite(peaks)]).tolist()
                    for event in range(rows.shape[0] * rows.shape[1]):
                        sample, state = divmod(event, rows.shape[1])
                        series = paths[scenario, event, index, :, draw_col]
                        failed = H + 1
                        if method == "guarded" and schedule == "unexpected":
                            failed = first_missing[event, index, 0 if col == 0 else col - 1]
                            series = np.where(CHECKS < failed, series, -np.inf)
                        for decision in evaluate_rank(series, bank, levels, failed):
                            yield {
                                **settings,
                                "detector_setting": index,
                                "row": rows[sample, state, index],
                                "state": state,
                                "sample": ("first", "last")[sample],
                                "scenario": schedule,
                                "policy": method,
                                "scope": label,
                                "unit": channel,
                                **decision,
                            }


def assert_censoring(result):
    guarded = result[result.policy == "guarded"]
    index = ["component", "seed", "detector", "detector_setting", "row", "scope", "unit", "q"]
    planned = guarded[guarded.scenario == "staggered"].set_index(index).sort_index()
    stress = guarded[guarded.scenario == "unexpected"].set_index(index).sort_index()
    assert planned.index.equals(stress.index)
    found = stress.alarm_at.notna()
    np.testing.assert_array_equal(stress.alarm_at[found], planned.alarm_at[found])


def summarize(result):
    group = result[result.scope == "group"]
    cells = ["component", "seed", "detector", "scenario", "policy", "q", "state", "sample"]
    summary = (
        group.assign(flag=group.alarm_at.notna(), early=group.alarm_at.le(30), capped=group.alarm_at.fillna(H))
        .groupby(cells, as_index=False)
        .agg(
            cycles=("flag", "size"),
            available=("available", "sum"),
            flags=("flag", "sum"),
            early=("early", "sum"),
            median_alarm_s=("alarm_at", "median"),
            mean_capped_s=("capped", "mean"),
            bank_min=("bank", "min"),
            bank_max=("bank", "max"),
        )
    )
    k, n = summary["flags"], summary["cycles"]
    summary["null_iid_upper_95"] = np.where(
        summary.state == 0, np.where(k == n, 1, beta.ppf(0.95, k + 1, n - k)), np.nan
    )
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    destination = ROOT / "results" / ("smoke" if args.smoke else "full")
    destination.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    labels, data = load()
    load_s = perf_counter() - started
    records, timing, partition = [], [], []
    for component, (target, states) in CASES.items():
        if args.smoke and component != "pump":
            continue
        contexts, rows = setting_indices(labels, target, states)
        for seed in SEEDS[:1] if args.smoke else SEEDS:
            permutation = np.random.default_rng(seed).permutation(len(contexts))
            fit, chosen = permutation[:8], permutation[8:]
            evaluated = chosen[:3] if args.smoke else chosen
            history = np.zeros(len(contexts), dtype=np.int8)
            partial = len(chosen) // 10
            history[chosen[:partial]] = 1
            history[chosen[partial : 2 * partial]] = 2
            identifiers = {"component": component, "seed": seed}
            duration = identifiers.copy()
            paths, missing = score_split(data, rows, fit, duration)
            begin = perf_counter()
            for detector, path in paths.items():
                scope = {**identifiers, "detector": detector}
                records.extend(split_decisions(path, missing, scope, chosen, evaluated, history, rows))
            duration["rank_seconds"] = perf_counter() - begin
            timing.append(duration)
            partition.append(
                {
                    **identifiers,
                    "fit": fit.tolist(),
                    "evaluated": evaluated.tolist(),
                    "chosen": chosen.tolist(),
                    "historical_mask": history.tolist(),
                    "rows": rows.tolist(),
                }
            )
    result = pd.DataFrame(records)
    assert_censoring(result)
    table = summarize(result)
    if not args.smoke:
        exact = table.query("scenario != 'unexpected' and policy == 'guarded' and state == 0 and sample == 'first'")
        assert (exact["flags"] <= np.floor(exact.q * exact.cycles)).all()
    result.to_csv(destination / "decisions.csv.gz", index=False, compression={"method": "gzip", "compresslevel": 3})
    table.to_csv(destination / "summary.csv", index=False)
    pd.DataFrame(timing).to_csv(destination / "timing.csv", index=False)
    info = {
        "archive_sha256": EXPECTED,
        "partitions": partition,
        "loading_s": load_s,
        "total_s": perf_counter() - started,
        "numpy": np.__version__,
        "python": platform.python_version(),
    }
    (destination / "manifest.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf8")
    print(f"{len(result):,} decisions in {info['total_s']:.2f} s", flush=True)


if __name__ == "__main__":
    main()
