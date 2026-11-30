"""Frozen multi-period location and scale for calendar-conditioned forecast errors."""

from dataclasses import dataclass
from itertools import combinations

import numpy as np


def fourier(ticks, periods):
    columns = [np.ones(len(ticks))]
    frequencies = set()
    for period in periods:
        for harmonic in (1, 2):
            frequency = harmonic / period
            if frequency not in frequencies:
                phase = (ticks % period) * (2 * np.pi * frequency)
                columns.extend((np.sin(phase), np.cos(phase)))
                frequencies.add(frequency)
    return np.column_stack(columns)


def covered_cycles(ticks, available, period):
    if len(ticks) == 0:
        return np.empty(0, dtype=np.int64)
    cycles, counts = np.unique(ticks[available] // period, return_counts=True)
    full = (cycles * period >= ticks[0]) & ((cycles + 1) * period - 1 <= ticks[-1])
    return cycles[full & (counts >= np.ceil(0.60 * period))]


def validation_slices(ticks, available, allowed_periods, cycle_aligned):
    if cycle_aligned:
        for period in sorted(set(allowed_periods), reverse=True):
            covered = covered_cycles(ticks, available, period)
            width = max(2, round(len(covered) / 6))
            if len(covered) - 2 * width >= 8:
                first, second = np.searchsorted(ticks, period * covered[[-2 * width, -width]])
                return slice(0, first), slice(first, second), slice(second, len(ticks))
    first = 2 * len(ticks) // 3
    second = 5 * len(ticks) // 6
    return slice(0, first), slice(first, second), slice(second, len(ticks))


def robust_fit(x, y):
    weights = np.ones(len(y))
    penalty = np.diag(np.r_[0.0, np.full(x.shape[1] - 1, 4.0)])
    for _ in range(4):
        fitted = np.linalg.solve(x.T @ (x * weights[:, None]) + penalty, x.T @ (weights * y))
        residual = y - x @ fitted
        spread = max(1e-12, 1.4826 * np.median(np.abs(residual - np.median(residual))))
        weights = 1 / np.maximum(1, np.abs(residual) / (1.5 * spread))
    return fitted


def train_center(ticks, values, periods):
    return robust_fit(fourier(ticks, periods), values)


def train_scale(ticks, residual, periods):
    floor = max(1e-12, 0.05 * np.median(np.abs(residual)))
    coefficient = robust_fit(fourier(ticks, periods), np.log(np.maximum(np.abs(residual), floor)))
    coefficient[0] = 0.0
    return coefficient


def scale_at(ticks, periods, coefficient):
    return np.exp(np.clip(fourier(ticks, periods) @ coefficient, np.log(0.1), np.log(10)))


@dataclass(frozen=True)
class Profile:
    location_periods: tuple[int, ...]
    scale_periods: tuple[int, ...]
    location: np.ndarray
    log_scale: np.ndarray

    def parameters(self, ticks):
        ticks = np.asarray(ticks, dtype=np.int64)
        return fourier(ticks, self.location_periods) @ self.location, scale_at(
            ticks, self.scale_periods, self.log_scale
        )

    def apply(self, ticks, values):
        center, scale = self.parameters(ticks)
        return (np.asarray(values, dtype=float) - center) / scale


def validation_error(residual, scale, reference_residual, reference_scale):
    level = np.quantile(np.abs(reference_residual) / reference_scale, 0.9)
    diff = np.abs(residual) - level * scale
    return np.maximum(0.9 * diff, -0.1 * diff).mean()


def select(alternatives, calculate):
    base = np.asarray(calculate(()))
    candidates = [(0.0, 0, ())]
    if np.any(base <= 0):
        return ()
    for periods in alternatives:
        improvement = float(np.min(1 - np.asarray(calculate(periods)) / base))
        if improvement >= 0.02:
            candidates.append((-improvement, len(periods), periods))
    return min(candidates)[-1]


def fit_profile(ticks, residual, allowed_periods=(24, 168), *, cycle_aligned=False):
    ticks = np.asarray(ticks, dtype=np.int64)
    residual = np.asarray(residual, dtype=float)
    if ticks.ndim != 1 or ticks.shape != residual.shape or not np.all(np.diff(ticks) == 1):
        raise ValueError("Supply an ordered unit-spaced calendar grid, preserving missing rows")
    available = np.isfinite(residual)
    allowed_periods = tuple(period for period in allowed_periods if period >= 6)
    slices = validation_slices(ticks, available, allowed_periods, cycle_aligned)
    masks = tuple(available[sl] for sl in slices)
    if min(sum(valid) for valid in masks) < 32:
        raise ValueError("Insufficient observed errors for fixed profile validation")
    eligible = [
        period
        for period in sorted(set(allowed_periods))
        if all(
            len(covered_cycles(ticks[sl], valid, period)) >= required
            for sl, valid, required in zip(slices, masks, (8, 2, 2), strict=True)
        )
    ]
    alternatives = [item for width in range(1, len(eligible) + 1) for item in combinations(eligible, width)]
    blocks = tuple((ticks[sl][valid], residual[sl][valid]) for sl, valid in zip(slices, masks, strict=True))
    train_t, train_y = blocks[0]

    def location_score(periods):
        coefficients = train_center(train_t, train_y, periods)
        return [np.abs(values - fourier(axis, periods) @ coefficients).mean() for axis, values in blocks[1:]]

    location_periods = select(alternatives, location_score)
    trial_location = train_center(train_t, train_y, location_periods)

    def center(axis, values):
        return values - fourier(axis, location_periods) @ trial_location

    train_r = center(train_t, train_y)
    validation = [(axis, center(axis, values)) for axis, values in blocks[1:]]

    def scale_score(periods):
        coefficients = train_scale(train_t, train_r, periods)
        ref_scale = scale_at(train_t, periods, coefficients)
        return [
            validation_error(values, scale_at(axis, periods, coefficients), train_r, ref_scale)
            for axis, values in validation
        ]

    scale_periods = select(alternatives, scale_score)
    all_t, all_y = ticks[available], residual[available]
    final_location = train_center(all_t, all_y, location_periods)
    final_residual = all_y - fourier(all_t, location_periods) @ final_location
    return Profile(location_periods, scale_periods, final_location, train_scale(all_t, final_residual, scale_periods))
