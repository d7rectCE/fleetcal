"""CARE replay with aligned scales for independent physical sensor channels."""

from pathlib import Path

import numpy as np
import pandas as pd
from care_replay import DATA, TARGETS, H, N, episode_data, residuals
from replay import DETECTORS, fit_norm, score

from fleetcal import PeriodCalibration, PeriodMonitor

ROOT = Path(__file__).resolve().parent
MIN_HOURS = 101
TRANSFORM_BLOCKS = 6
POLICIES = ("raw_max", "scaled_max", "scaled_second")


def trajectories(norms, values):
    active = np.isfinite(values).sum(axis=0) >= 3
    hours = np.zeros(values.shape[1], dtype=int)
    paths = np.stack(
        [score(norm, np.where(active, channel, np.nan), hours) for norm, channel in zip(norms, values, strict=True)]
    )
    return paths, int(active.sum())


def fit_geometry(blocks):
    peaks = np.stack([path.max(axis=2) for path in blocks])
    center = np.zeros(peaks.shape[1:])
    scale = np.ones(peaks.shape[1:])
    for channel, detector in np.ndindex(center.shape):
        series = peaks[:, channel, detector]
        valid = series[np.isfinite(series)]
        if len(valid) >= 4:
            median, upper = np.quantile(valid, [0.5, 0.9])
            center[channel, detector] = median
            scale[channel, detector] = max(upper - median, 0.1 * median, 1e-12)
    return center[:, :, None], scale[:, :, None]


def combine(paths, center, scale):
    adjusted = (paths - center) / scale
    return np.stack((paths.max(axis=0), adjusted.max(axis=0), np.sort(adjusted, axis=0)[-2]))


def evaluate(meta, *, data_dir=DATA, raw_by_canonical=None, frozen_only=False):
    learn, future, telemetry_hours, _, _ = episode_data(meta, data_dir, raw_by_canonical)
    total = pd.concat((learn, future), ignore_index=True)
    names, norms, signals = [], [], []
    for var, friendly in TARGETS.items():
        values = residuals(total, var, "regime")
        if values is None or np.isfinite(values[:N]).mean() < 0.60 or np.nanstd(values[:N]) <= 1e-8:
            continue
        names.append("main_rotor_bearing" if raw_by_canonical and friendly == "hydraulic_oil" else friendly)
        norms.append(fit_norm(values[:N], np.zeros(N, dtype=int), False))
        signals.append(values)
    reference, coverage = [], 0
    if len(signals) >= 3:
        data = np.stack(signals)
        for start in range(N, len(learn) - H + 1, H):
            path, usable = trajectories(norms, data[:, start : start + H])
            if usable >= MIN_HOURS:
                reference.append(path)
        event, coverage = trajectories(norms, data[:, len(learn) :])
    usable_reference = len(reference) > TRANSFORM_BLOCKS
    policies = POLICIES[:1] if frozen_only else POLICIES
    if usable_reference:
        if frozen_only:
            maxima = np.array([path.max(axis=(0, 2))[None, :] for path in reference[TRANSFORM_BLOCKS:]])
            event = event.max(axis=0)[None, :, :]
        else:
            center, scale = fit_geometry(reference[:TRANSFORM_BLOCKS])
            maxima = np.array([combine(path, center, scale).max(axis=2) for path in reference[TRANSFORM_BLOCKS:]])
            event = combine(event, center, scale)
    else:
        maxima = np.empty((0, len(policies), len(DETECTORS)))
        event = np.full((len(policies), len(DETECTORS), H), -np.inf)
    for i, policy in enumerate(policies):
        for j, detector in enumerate(DETECTORS):
            for q in (0.05, 0.10):
                ref = maxima[:, i, j]
                # A non-finite whole-asset maximum has no eligible observations under this policy.
                calibration = PeriodCalibration(
                    ref[np.isfinite(ref)], horizon=H, level=q, minimum_observations=MIN_HOURS
                )
                monitor = PeriodMonitor(calibration)
                for value in event[i, j]:
                    monitor.observe(value if np.isfinite(value) else None)
                result = monitor.result()
                yield {
                    "episode": meta.event_id,
                    "asset": meta.asset,
                    "label": meta.event_label,
                    "detector": detector,
                    "policy": policy,
                    "q": q,
                    "available": coverage,
                    "measured": result.observations,
                    "telemetry_hours": telemetry_hours,
                    "calibration": result.calibration_periods,
                    "status": result.status,
                    "crossing_at": result.crossing_at,
                    "alarm_at": result.alarm_at,
                    "tail": result.tail,
                    "sensors": "+".join(names),
                }


def main():
    labels = pd.read_csv(DATA / "event_info.csv", sep=";").sort_values("event_id")
    assert len(labels) == 22
    results = pd.DataFrame(row for meta in labels.itertuples() for row in evaluate(meta))
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    results.to_csv(out / "care-channels.csv", index=False)
    print(
        results.assign(alarm=results["status"] == "alarm")
        .groupby(["q", "detector", "policy", "label"])
        .alarm.sum()
        .unstack()
        .to_string()
    )


if __name__ == "__main__":
    main()
