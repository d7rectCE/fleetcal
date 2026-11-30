"""Fixed-horizon causal release paths with complete calendar reference slots."""

from math import ceil

import numpy as np

from fleetcal import PeriodCalibration

POLICIES = ("full", "prefix", "phase")
NO_SCORE = -1.0


def prefix(path, warmup, fraction, *, minimum_fraction=0.25):
    horizon = path.shape[1]
    observed = np.isfinite(path) & (np.arange(horizon) >= warmup)
    opportunities = np.maximum(0, np.arange(1, horizon + 1) - warmup)
    count = np.cumsum(observed, axis=1)
    minimum = max(1, ceil(minimum_fraction * (horizon - warmup)))
    acceptable = observed & (count >= minimum) & (count >= np.ceil(fraction * opportunities))
    return np.where(acceptable, np.maximum(0, path), np.nan)


def phase_scale(training_prefix, warmup):
    size = training_prefix.shape[1]
    scale = np.full(size, np.nan)
    for ticks in np.array_split(np.arange(warmup, size), 4):
        values = training_prefix[:, ticks]
        observed = np.isfinite(values)
        if observed.any(axis=1).sum() >= 2:
            scale[ticks] = np.quantile(values[observed], 0.80)
    supported = np.isfinite(scale)
    if supported.any():
        scale[supported] = np.maximum(scale[supported], max(1e-12, 0.25 * scale[supported].max()))
    return scale


def paths(raw, normal_scale, warmup, full_minimum, fraction):
    observed = np.isfinite(raw) & (np.arange(raw.shape[1]) >= warmup)
    count = np.cumsum(observed, axis=1)
    up = np.maximum.accumulate(np.where(observed, np.maximum(0, raw), NO_SCORE), axis=1)
    full = np.where(observed & (count >= full_minimum), up, np.nan)
    early = prefix(raw, warmup, fraction)
    scale = phase_scale(prefix(normal_scale, warmup, fraction), warmup)
    return dict(zip(POLICIES, (full, early, early / scale), strict=True)), scale


def evaluate(bank, test, level, upper_bound=None):
    maxima = np.where(np.isfinite(bank), bank, NO_SCORE).max(axis=1)
    calibration = PeriodCalibration(maxima, horizon=test.shape[1], level=level, score_upper_bound=upper_bound)
    cutoff = calibration.threshold
    available = np.isfinite(test).any(axis=1) & np.isfinite(cutoff) & (cutoff > NO_SCORE)
    if upper_bound is not None and cutoff >= upper_bound:
        available[:] = False
    passed = (test > cutoff) & available[:, None]
    crossing = passed.any(axis=1)
    hour = np.where(crossing, passed.argmax(axis=1) + 1, 0)
    return available, hour, cutoff, int((maxima > NO_SCORE).sum())
