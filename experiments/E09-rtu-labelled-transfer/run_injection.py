"""Paired injections into the later, labelled normal RTU measurements."""

import argparse
import json
from itertools import product
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

import numpy as np
import pandas as pd
import run as rtu

SEEDS = (992774, 992775)
ALTERNATIVES = ("step", "ramp", "cycle", "spread")
LEVELS = (0.05, 0.025)


def inject(errors, onset, shape, amplitude, target, seed):
    changed = errors.copy()
    n_blocks, horizon, _ = changed.shape
    ticks = np.arange(1, horizon - onset + 1)
    rng = np.random.default_rng(seed)
    if shape == "spread":
        shift = rng.choice((-1.0, 1.0), size=(n_blocks, len(ticks), 2))
    else:
        profiles = {
            "step": np.ones(len(ticks)),
            "ramp": np.minimum(ticks / 12, 1.0),
            "cycle": np.sin(ticks * np.pi / 6),
        }
        sign = rng.choice((-1.0, 1.0), size=(n_blocks, 1, 1))
        shift = sign * profiles[shape][None, :, None] * np.ones((1, 1, 2))
    additions = amplitude * shift * ([0, 1] if target == "pressure" else [1, 1])
    additions[np.abs(additions) <= 1e-12] = 0
    changed[:, onset:] += additions
    affected = (additions != 0) & np.isfinite(errors[:, onset:])
    observed_from = np.where(affected.any(axis=1), affected.argmax(axis=1) + onset + 1, horizon + 1)
    return changed, observed_from


def base_paths(errors):
    horizon = errors.shape[1]
    detectors = rtu.score_paths(errors.reshape(-1, 2), horizon)
    common_ticks = np.isfinite(detectors["ewma"][:, :, 0])
    energy = np.zeros((len(errors), 2))
    energy_path = np.full_like(errors, np.nan)
    for tick in range(horizon):
        pair = np.isfinite(errors[:, tick]).all(axis=1)
        clipped = np.minimum(np.square(errors[pair, tick]), 9.0)
        energy[pair] = 0.75 * energy[pair] + 0.25 * clipped
        output = common_ticks[:, tick]
        energy_path[output, tick] = energy[output]
    return {**detectors, "energy": energy_path}


def portfolio(scale, *parts):
    channels = []
    for channel in range(2):
        combinations = [
            np.stack((part["cusum"][:, :, channel], part["energy"][:, :, channel]), axis=2) for part in (scale, *parts)
        ]
        channels.append(rtu.joint_paths(combinations[0], *combinations[1:]))
    for part, values_by_channel in zip(parts, zip(*channels)):
        part["portfolio"] = np.stack(values_by_channel, axis=2)


def score_panels(scale, *parts):
    # Preserve the independently trained bank. The scale segment also acts as input
    # to its fitted inner aggregation when computing the outer aggregation scales.
    scale = scale.copy()
    portfolio(scale, scale, *parts)
    for detector in scale:
        local = [part[detector] for part in parts]
        yield detector, tuple(zip(local, rtu.joint_paths(scale[detector], *local)))


def estimate_calibration(bank, horizon, level):
    values = rtu.maxima(bank[rtu.covered(bank)])
    return rtu.PeriodCalibration(values, horizon=horizon, level=level, minimum_observations=horizon * 3 // 4)


def baseline_metrics(path, calibration, dates):
    clean = rtu.replay(path, dates, calibration)
    available = np.isfinite(calibration.threshold)
    clean.loc[~clean["qualified"] | (not available), "alarm"] = pd.NA
    supported = clean["alarm"].dropna().astype(int)
    stats = rtu.row(supported)
    if not available:
        stats["alarms"] = None
    return clean, {
        **stats,
        "rank_floor": calibration.minimum_tail,
        "bank_size": len(calibration.maxima),
        "threshold_available": available,
        "qualified": int(clean["qualified"].sum()),
    }


def injection_metrics(path, calibration, dates, clean, observed_from, onset, changed_channel):
    qualified = rtu.covered(path)
    if not np.array_equal(qualified, clean["qualified"].to_numpy()):
        raise AssertionError("Injections changed eligible observations")
    available = clean["alarm"].notna().to_numpy()
    if not available.any():
        return {"coverage": int(qualified.sum()), "decisions": 0}
    alternate = rtu.replay(path, dates, calibration)
    np.testing.assert_array_equal(alternate["qualified"], clean["qualified"])
    alarm = alternate["delay_minutes"].to_numpy()[available]
    baseline_alarm = clean.loc[available, "alarm"].to_numpy(dtype=int).astype(bool)
    if not changed_channel:
        np.testing.assert_array_equal(np.isfinite(alarm), baseline_alarm)
        np.testing.assert_array_equal(alarm, clean.loc[available, "delay_minutes"].to_numpy())
        return {
            "coverage": int(qualified.sum()),
            "decisions": int(available.sum()),
            "unchanged_flags": int(baseline_alarm.sum()),
        }
    seen = observed_from[available] * 10
    hit = np.isfinite(alarm) & (alarm >= seen)
    ahead = np.isfinite(alarm) & ~hit
    delays = alarm[hit] - onset * 10
    horizon_remaining = (path.shape[1] - onset) * 10
    return {
        "coverage": int(qualified.sum()),
        "decisions": int(available.sum()),
        "hits": int(hit.sum()),
        "hit_rate": hit.mean(),
        "new_hits": int((hit & ~baseline_alarm).sum()),
        "early_flags": int(ahead.sum()),
        "median_delay_minutes": float(np.median(delays)) if len(delays) else None,
        "mean_penalized_delay_minutes": float((delays.sum() + (~hit).sum() * horizon_remaining) / len(hit)),
    }


def run_site(site, frames, hours, smoke, baseline_rows, budget_rows, alternatives):
    horizon = hours * 6
    onset = horizon // 3
    basis = rtu.Profile(frames["fit"], "hour")
    parts = [frames[key] for key in ("scale", "bank", "test")]
    scale_errors, bank_errors, test_errors = [
        (basis.errors(frame) / basis.scale).reshape(-1, horizon, 2) for frame in parts
    ]
    scale, bank, clean = map(base_paths, (scale_errors, bank_errors, test_errors))
    dates = parts[-1].index[::horizon]
    calibrated = {}
    for detector, ((bank_path, bank_group), (clean_path, clean_group)) in score_panels(scale, bank, clean):
        local_budget = []
        for index, (reference, evaluation) in enumerate(
            [(bank_path[:, :, channel], clean_path[:, :, channel]) for channel in range(2)]
            + [(bank_group, clean_group)]
        ):
            name = [*rtu.CHANNELS, "group"][index]
            for level in LEVELS if index < 2 else LEVELS[:1]:
                calibration = estimate_calibration(reference, horizon, level)
                decisions, stats = baseline_metrics(evaluation, calibration, dates)
                calibrated[detector, name, level] = (calibration, decisions)
                baseline_rows.append(
                    {
                        "site": site,
                        "hours": hours,
                        "detector": detector,
                        "channel": name,
                        "q": level,
                        "periods": len(dates),
                        **stats,
                    }
                )
                if level == 0.025:
                    local_budget.append(decisions["alarm"])
        combined = pd.concat(local_budget, axis=1).dropna().sum(axis=1)
        stats = rtu.row(combined)
        if combined.empty:
            stats["alarms"] = None
        budget_rows.append(
            {"site": site, "hours": hours, "detector": detector, "budget": 0.05, "periods": len(dates), **stats}
        )
    seeds = SEEDS[:1] if smoke else SEEDS
    amplitudes = (1.5,) if smoke else (0.5, 1.5)
    targets = ("pressure",) if smoke else ("pressure", "both")
    for shape, seed, amplitude, target in product(ALTERNATIVES, seeds, amplitudes, targets):
        errors, observed_from = inject(test_errors, onset, shape, amplitude, target, seed)
        paths = base_paths(errors)
        seen = np.column_stack((observed_from, observed_from.min(axis=1)))
        for detector, ((local, joint),) in score_panels(scale, paths):
            for index, path in enumerate([local[:, :, 0], local[:, :, 1], joint]):
                name = [*rtu.CHANNELS, "group"][index]
                for level in LEVELS if index < 2 else LEVELS[:1]:
                    calibration, normal = calibrated[detector, name, level]
                    changed_channel = index > 0 or target == "both"
                    stats = injection_metrics(path, calibration, dates, normal, seen[:, index], onset, changed_channel)
                    alternatives.append(
                        {
                            "site": site,
                            "hours": hours,
                            "detector": detector,
                            "channel": name,
                            "q": level,
                            "scenario": shape,
                            "seed": seed,
                            "amplitude": amplitude,
                            "target": target,
                            "changed_channel": changed_channel,
                            **stats,
                        }
                    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=rtu.BASE / "input" / "rtu.zip")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    output = rtu.BASE / "results" / ("injection-smoke" if args.smoke else "injection-full")
    output.mkdir(parents=True, exist_ok=True)
    start = perf_counter()
    baseline, budget, alternatives = [], [], []
    checksums = {}
    with ZipFile(args.archive) as source:
        for site, spec in rtu.SITES.items():
            normal, checksums[spec["normal"]] = rtu.load(source, spec["normal"])
            frames = {part: rtu.take(normal, spec[part]) for part in ("fit", "scale", "bank", "test")}
            for hours in (6,) if args.smoke else (6, 24):
                run_site(site, frames, hours, args.smoke, baseline, budget, alternatives)
            if args.smoke:
                break
    pd.DataFrame(baseline).to_csv(output / "baseline.csv", index=False)
    pd.DataFrame(budget).to_csv(output / "budget.csv", index=False)
    pd.DataFrame(alternatives).to_csv(output / "alternatives.csv", index=False)
    info = {"source_csv_sha256": checksums, "seconds": perf_counter() - start, "scenarios": len(alternatives)}
    rendered = json.dumps(info, indent=2)
    (output / "run.json").write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
