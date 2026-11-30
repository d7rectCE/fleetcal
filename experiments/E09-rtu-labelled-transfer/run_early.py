"""Calibrate release paths on the same healthy RTU periods used in E09D."""

import argparse
import json
from itertools import product
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

import numpy as np
import pandas as pd
import run as rtu
from run_injection import ALTERNATIVES, SEEDS, inject

POLICIES = ("full", "prefix", "prefix_sqrt")
TICK_MINUTES = 10


def release_path(path, policy):
    horizon = path.shape[1]
    observed = np.isfinite(path)
    count = observed.cumsum(axis=1)
    if policy == "full":
        prefix_max = np.maximum.accumulate(np.where(observed, path, -np.inf), axis=1)
        return np.where(observed & (count >= horizon * 3 // 4), prefix_max, np.nan)
    opportunities = np.maximum(1, np.arange(1, horizon + 1) - 5)
    eligible = observed & (count >= 6) & (4 * count >= 3 * opportunities)
    weight = np.sqrt((horizon - 5) / opportunities) if policy == "prefix_sqrt" else 1.0
    return np.where(eligible, path * weight, np.nan)


def calibrate(path, q):
    maxima = rtu.maxima(path)
    return rtu.PeriodCalibration(maxima[np.isfinite(maxima)], horizon=path.shape[1], level=q)


def first_alarms(path, calibration):
    crossed = path > calibration.threshold
    available = np.isfinite(calibration.threshold) & np.isfinite(path).any(axis=1)
    first = np.where(crossed.any(axis=1), (crossed.argmax(axis=1) + 1) * TICK_MINUTES, np.nan)
    return available, first


def measure(available, first, normal, observed_from, onset, horizon):
    detected = np.isfinite(first) & (first >= observed_from * TICK_MINUTES)
    early = np.isfinite(first) & ~detected
    delay = np.where(detected, first - onset * TICK_MINUTES, (horizon - onset) * TICK_MINUTES)
    result = {"available": int(available.sum())}
    if available.any():
        result.update(
            hits=int(detected[available].sum()),
            early=int(early[available].sum()),
            new_hits=int((detected & ~np.isfinite(normal))[available].sum()),
            median_delay=np.median(delay[available & detected]) if (available & detected).any() else np.nan,
            mean_penalized_delay=delay[available].mean(),
        )
    return result, detected, early, delay


def panel(scale, *parts):
    for detector, training in scale.items():
        local = [paths[detector] for paths in parts]
        group = rtu.joint_paths(training, *local)
        for index, name in enumerate(rtu.CHANNELS):
            for level in (0.05, 0.025):
                yield (detector, name, level), [paths[:, :, index] for paths in local]
        yield (detector, "group", 0.05), group


def site_run(site, frames, hours, smoke, rows):
    baseline_rows, budget_rows, alternate_rows, paired_rows = rows
    horizon = hours * 6
    profile = rtu.Profile(frames["fit"], "hour")
    parts = [frames[part] for part in ("scale", "bank", "test")]
    errors = [profile.errors(part) / profile.scale for part in parts]
    scale, bank, healthy = [rtu.score_paths(values, horizon) for values in errors]
    dates = parts[-1].index[::horizon]
    spec = {"site": site, "hours": hours, "periods": len(dates)}
    fitted = {}
    budgets = {}
    for (detector, name, level), (bank_path, test_path) in panel(scale, bank, healthy):
        for policy in POLICIES:
            calibration = calibrate(release_path(bank_path, policy), level)
            release_scores = release_path(test_path, policy)
            available, times = first_alarms(release_scores, calibration)
            alerts = pd.Series(np.where(available, np.isfinite(times), np.nan), index=dates)
            stats = rtu.row(alerts.dropna().astype(int))
            if not available.any():
                stats["alarms"] = None
            baseline_rows.append(
                {
                    **spec,
                    "detector": detector,
                    "channel": name,
                    "q": level,
                    "policy": policy,
                    "bank_size": len(calibration.maxima),
                    "rank_floor": calibration.minimum_tail,
                    "threshold": calibration.threshold,
                    "usable_paths": int(np.isfinite(release_scores).any(axis=1).sum()),
                    "min_alarm_minutes": pd.Series(times).min(),
                    **stats,
                }
            )
            fitted[detector, name, level, policy] = (calibration, available, times)
            if level == 0.025:
                budgets.setdefault((detector, policy), []).append(alerts)
    for (detector, policy), columns in budgets.items():
        count = pd.concat(columns, axis=1).dropna().sum(axis=1)
        stats = rtu.row(count)
        if count.empty:
            stats["alarms"] = None
        budget_rows.append({**spec, "detector": detector, "policy": policy, "budget": 0.05, **stats})
    shapes = ("step",) if smoke else ALTERNATIVES
    seeds = SEEDS[:1] if smoke else SEEDS
    target_channels = ("pressure",) if smoke else ("pressure", "both")
    test = errors[-1].reshape(-1, horizon, 2)
    for onset, shape, seed, target in product((horizon // 3, horizon * 5 // 6), shapes, seeds, target_channels):
        affected, observed = inject(test, onset, shape, 1.5, target, seed)
        observations = dict(zip(rtu.CHANNELS, observed.T))
        observations["group"] = observed.min(axis=1)
        modified = rtu.score_paths(affected.reshape(-1, 2), horizon)
        for (detector, name, level), (path,) in panel(scale, modified):
            for policy in POLICIES:
                calibration, available, normal = fitted[detector, name, level, policy]
                supported, first = first_alarms(release_path(path, policy), calibration)
                np.testing.assert_array_equal(available, supported)
                if target == "pressure" and name == "cooling_split":
                    np.testing.assert_array_equal(normal, first)
                    continue
                result, hit, early, delay = measure(available, first, normal, observations[name], onset, horizon)
                fields = {
                    **spec,
                    "detector": detector,
                    "channel": name,
                    "q": level,
                    "policy": policy,
                    "onset_minutes": onset * TICK_MINUTES,
                    "scenario": shape,
                    "seed": seed,
                    "target": target,
                }
                alternate_rows.append({**fields, **result})
                if policy == "full":
                    base = (available, normal, first, hit, early, delay)
                    continue
                prior_available, prior_normal, prior_first, prior_hit, prior_early, prior_delay = base
                common = prior_available & available
                both = common & prior_hit & hit
                comparison = {"common": int(common.sum()), "both_detected": int(both.sum())}
                if common.any():
                    comparison.update(
                        full_false=int(np.isfinite(prior_normal[common]).sum()),
                        candidate_false=int(np.isfinite(normal[common]).sum()),
                        full_hits=int(prior_hit[common].sum()),
                        candidate_hits=int(hit[common].sum()),
                        full_early=int(prior_early[common].sum()),
                        candidate_early=int(early[common].sum()),
                        full_penalty=prior_delay[common].mean(),
                        candidate_penalty=delay[common].mean(),
                        earlier=int((first[both] < prior_first[both]).sum()),
                        median_minutes_saved=np.median(prior_first[both] - first[both]) if both.any() else np.nan,
                    )
                paired_rows.append({**fields, **comparison})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=rtu.BASE / "input" / "rtu.zip")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    output = rtu.BASE / "results" / ("early-smoke" if args.smoke else "early-full")
    output.mkdir(parents=True, exist_ok=True)
    began = perf_counter()
    rows = ([], [], [], [])
    checksums = {}
    with ZipFile(args.archive) as source:
        for site, settings in rtu.SITES.items():
            normal, checksums[settings["normal"]] = rtu.load(source, settings["normal"])
            frames = {part: rtu.take(normal, settings[part]) for part in ("fit", "scale", "bank", "test")}
            for hours in (6,) if args.smoke else (6, 24):
                site_run(site, frames, hours, args.smoke, rows)
            if args.smoke:
                break
    for name, records in zip(("baseline", "budget", "alternatives", "paired"), rows):
        pd.DataFrame(records).to_csv(output / f"{name}.csv", index=False)
    info = {"source_csv_sha256": checksums, "seconds": perf_counter() - began, "alternatives": len(rows[2])}
    result = json.dumps(info, indent=2)
    (output / "run.json").write_text(result + "\n", encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()
