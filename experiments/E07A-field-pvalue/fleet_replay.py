"""Evaluate a group p-value on concurrent, chronological NOAA observations."""

import time
from pathlib import Path

import numpy as np
import pandas as pd
from replay import ONSET, H, paths, source, standardizer

from fleetcal import JointScore, PeriodCalibration, PeriodMonitor
from fleetcal.period import empirical_tail

ROOT = Path(__file__).resolve().parent
MEMBERS = (("8518750", 1), ("8724580", 0), ("9414290", 2))
Q = 0.05


def load_members():
    selected = []
    for station, detector in MEMBERS:
        ticks, water, tide = source(station)
        months, years = ticks.month.to_numpy(), ticks.year.to_numpy()
        signal = water - tide
        location, spread, _ = standardizer(signal, months, years, years <= 2004, True, False)
        selected.append((detector, (signal - location) / spread, spread))
    return ticks, selected


def windows(values, time_index):
    for start in range(0, values.shape[1] - H + 1, H):
        block = values[:, start : start + H]
        complete = np.isfinite(block).all(axis=0)
        if complete.sum() >= H * 0.90:
            yield time_index[start], np.where(complete, block, np.nan), complete


def local_paths(values, detectors):
    # Fixed zero start for nonnegative scores, carried until the next update.
    return np.array(
        [
            np.maximum.accumulate(np.maximum(paths(series)[detector], 0))
            for series, detector in zip(values, detectors, strict=True)
        ]
    )


def group_path(group, states, valid):
    group.reset()
    scores = np.full(H, -np.inf)
    for t in np.flatnonzero(valid):
        scores[t] = group.observe(states[:, t])
    return scores


def runtime_decisions(state, joint, valid, local_bank):
    monitor, traces = {}, {}
    for key, config, joint_score in joint:
        instance = PeriodMonitor(config)
        path = group_path(joint_score, state, valid)
        for t, value in enumerate(path):
            instance.observe(value if valid[t] else None)
        monitor[key] = instance.result().tail
        traces[key] = instance.result().alarm_at
    tail = np.vstack(
        [
            (1 + len(ref) - np.searchsorted(ref, score, side="left")) / (len(ref) + 1)
            for ref, score in zip(local_bank, state, strict=True)
        ]
    )
    for label, factor in (("bonferroni", len(local_bank)), ("min_diagnostic", 1)):
        combined = np.minimum(1.0, tail.min(axis=0) * factor)
        hits = np.flatnonzero(valid & (np.cumsum(valid) >= 648) & (combined <= Q))
        monitor[label] = float(combined[-1])
        traces[label] = int(hits[0]) + 1 if hits.size else None
        assert monitor[label] == min(
            1.0, factor * min(empirical_tail(bank, member[-1]) for bank, member in zip(local_bank, state, strict=True))
        )
    return monitor, traces


def evaluate(ticks, inputs, scope):
    detectors = [value[0] for value in inputs]
    data = np.stack([value[1] for value in inputs])
    scale = np.stack([value[2] for value in inputs])
    years = ticks.year.to_numpy()
    train, cal, test = (years >= 2005) & (years <= 2006), (years >= 2007) & (years < 2016), years >= 2016
    scale_ref = np.array(
        [local_paths(window, detectors)[:, -1] for _, window, _ in windows(data[:, train], ticks[train])]
    )
    calendar = [(local_paths(x, detectors), valid) for _, x, valid in windows(data[:, cal], ticks[cal])]
    local_bank = np.sort(np.array([state[:, -1] for state, _ in calendar]), axis=0).T
    joint = []
    for label in ("max", "mean_positive"):
        group = JointScore(scale_ref, aggregation=label)
        bank = [group_path(group, states, valid).max() for states, valid in calendar]
        joint.append((label, PeriodCalibration(bank, horizon=H, level=Q, minimum_observations=648), group))
    for anchor, current, valid in windows(data[:, test], ticks[test]):
        proposals = {"original": current, "one": current.copy(), "broad": current.copy()}
        pos = ticks[test].get_loc(anchor)
        base_scales = np.nanmedian(scale[:, test][:, pos : pos + H], axis=1)
        hour_scales = scale[:, test][:, pos : pos + H]
        proposals["one"][0, ONSET:] += base_scales[0] / hour_scales[0, ONSET:]
        proposals["broad"][:, ONSET:] += 0.35 * base_scales[:, None] / hour_scales[:, ONSET:]
        for changed, values in proposals.items():
            state = local_paths(values, detectors)
            start = time.perf_counter_ns()
            tails, alarms = runtime_decisions(state, joint, valid, local_bank)
            duration = time.perf_counter_ns() - start
            for label, p in tails.items():
                yield {
                    "scope": scope,
                    "H": H,
                    "anchor": str(anchor),
                    "test": changed,
                    "policy": label,
                    "n_bank": len(calendar),
                    "p": p,
                    "alarm_at": alarms[label],
                    "covered": int(valid.sum()),
                    "wall_ns_all_policies": duration,
                }


def main():
    ticks, members = load_members()
    rows = [*evaluate(ticks, members, "three"), *evaluate(ticks, members[:2], "eastern_two")]
    out = ROOT / "results"
    result = pd.DataFrame(rows)
    result.to_csv(out / "joint-field-replay.csv", index=False)
    print(
        result.assign(alarm=result.alarm_at.notna())
        .groupby(["scope", "policy", "test"])
        .alarm.mean()
        .round(4)
        .unstack()
        .to_string()
    )


if __name__ == "__main__":
    main()
