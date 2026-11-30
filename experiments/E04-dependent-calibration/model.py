"""Fit and simulate a dependent null on the original hourly grid."""

from dataclasses import dataclass

import numba as nb
import numpy as np
from scipy.special import gammaln
from scipy.stats import t

DF_GRID = np.array([2.5, 3.0, 4.0, 6.0, 10.0, 20.0, 50.0, 200.0])
STUDENT_MEDIANS = t.ppf(0.75, DF_GRID)
STUDENT_CONSTANTS = gammaln((DF_GRID + 1) / 2) - gammaln(DF_GRID / 2) - np.log(np.pi * DF_GRID) / 2
GARCH_GRID = np.array(
    [(0.0, 0.0), *((a, p - a) for a in (0.05, 0.15, 0.25, 0.4, 0.55) for p in (0.75, 0.9, 0.97, 0.99))]
)


@dataclass(frozen=True)
class NullModel:
    location: np.ndarray
    scale: np.ndarray
    ar: np.ndarray
    innovation_df: float
    innovation_scale: float
    innov: np.ndarray
    volatility: np.ndarray


def location_scale(reference, hours, mode):
    period = 24
    available = np.isfinite(reference)
    if available.sum() < 256:
        raise ValueError("Too few available reference observations")
    center = float(np.nanmean(reference))
    spread = float(np.nanstd(reference))
    if spread <= 0:
        raise ValueError("Reference variability is zero")
    location = np.full(period, center)
    scale = np.full(period, spread)
    if mode == "none":
        return location, scale
    if mode != "daily":
        raise ValueError(f"Unknown profile mode: {mode}")
    phase = (np.arange(period) + 0.5) * 2 * np.pi / period
    design = np.array([np.ones(period), np.sin(phase), np.cos(phase), np.sin(2 * phase), np.cos(2 * phase)]).T
    phase_index = hours[available] % period
    x = design[phase_index]
    y = reference[available]
    penalty = np.diag([0.0, 16.0, 16.0, 16.0, 16.0])
    matrix = x.T @ x + penalty
    location = design @ np.linalg.solve(matrix, x.T @ y)
    squared = (y - location[phase_index]) ** 2
    # Smooth on the log scale and anchor the pooled second moment.
    log_moment = np.log(squared + 0.05 * spread**2)
    scale = np.exp(0.5 * (design @ np.linalg.solve(matrix, x.T @ log_moment)))
    scale *= np.sqrt(squared.mean() / (scale[phase_index] ** 2).mean())
    return location, np.clip(scale, spread * 0.25, spread * 4)


def fit_ar(values, max_order):
    if len(values) <= 2 * max_order:
        raise ValueError("Reference shorter than the AR design")
    all_rows = np.lib.stride_tricks.sliding_window_view(values, max_order + 1)
    pairs = all_rows[np.isfinite(all_rows).all(axis=1)]
    if len(pairs) < 128:
        raise ValueError("Too few complete lag vectors for the declared AR order range")
    response = pairs[:, -1]
    best_aic = len(response) * np.log(max(np.mean(response**2), 1e-12))
    best = np.empty(0)
    best_innovations = response
    for order in range(1, max_order + 1):
        design = pairs[:, -2 : -2 - order : -1]
        coefficients, *_ = np.linalg.lstsq(design, response, rcond=None)
        if np.any(np.abs(np.roots(np.r_[1.0, -coefficients])) >= 0.995):
            continue
        innovations = response - design @ coefficients
        aic = len(response) * np.log(max(np.mean(innovations**2), 1e-12)) + 2 * order
        if aic < best_aic:
            best_aic, best, best_innovations = aic, coefficients, innovations
    return best, best_innovations


@nb.njit(cache=True)
def filter_variance(values, omega, alpha, beta, initial):
    variances = np.empty(len(values))
    variance = initial
    for tick in range(len(values)):
        variances[tick] = variance
        innovation = values[tick]
        energy = innovation * innovation if np.isfinite(innovation) else variance
        variance = omega + alpha * energy + beta * variance
    return variances


def fit_volatility(standardized, coefficients, innovation_center):
    order = len(coefficients)
    trimmed = np.lib.stride_tricks.sliding_window_view(standardized, order + 1)
    innovations = trimmed[:, -1] - trimmed[:, :-1] @ coefficients[::-1] - innovation_center
    observed = np.isfinite(innovations)
    baseline = np.mean(innovations[observed] ** 2)
    if baseline <= 0 or not np.isfinite(baseline):
        raise ValueError("The innovation variance must be positive")
    best = np.inf
    best_parameters = None
    normalized = innovations[observed]
    for alpha, beta in GARCH_GRID:
        omega = baseline * (1 - alpha - beta)
        variance = filter_variance(innovations, omega, alpha, beta, baseline)[observed]
        likelihood = np.sum(np.log(variance) + innovations[observed] ** 2 / variance)
        if likelihood < best:
            best = likelihood
            best_parameters = np.array([omega, alpha, beta])
            normalized = innovations[observed] / np.sqrt(variance)
    return best_parameters, normalized


def fit_null(reference, phase0=0, profile="none", max_order=4, garch=False):
    reference = np.asarray(reference, dtype=float)
    hours = (phase0 + np.arange(len(reference))) % 24
    location, scale = location_scale(reference, hours, profile)
    standardized = (reference - location[hours]) / scale[hours]
    coefficients, innovations = fit_ar(standardized, max_order)
    median = np.median(innovations)
    innovations = innovations - median
    typical = float(np.median(np.abs(innovations)))
    if typical <= 0:
        raise ValueError("Median innovation deviation is zero")
    scales = typical / STUDENT_MEDIANS
    volatility = np.array([1.0, 0.0, 0.0])
    if garch:
        volatility, innovations = fit_volatility(standardized, coefficients, median)
        scales = np.sqrt((DF_GRID - 2) / DF_GRID)
    z = innovations[:, None] / scales
    shape = STUDENT_CONSTANTS - np.log(scales) - 0.5 * (DF_GRID + 1) * np.log1p(z**2 / DF_GRID)
    optimum = int(np.argmax(shape.sum(axis=0)))
    # Preserve the generator's fitted center while aligning AR innovations to zero.
    location += scale * median / (1 - coefficients.sum())
    return NullModel(
        location, scale, coefficients, float(DF_GRID[optimum]), float(scales[optimum]), innovations, volatility
    )


@nb.njit(cache=True)
def score_paths(standardized, window, window_fraction, allowance):
    """Positive CUSUM and nonoverlapping observed means in calendar windows."""
    n = len(standardized)
    out = np.full((n, 2), -np.inf)
    state = 0.0
    total = 0.0
    count = 0
    minimum = int(np.ceil(window_fraction * window))
    for i in range(n):
        value = standardized[i]
        if np.isfinite(value):
            state = max(0.0, state + value - allowance)
            out[i, 0] = state
            total += value
            count += 1
        if (i + 1) % window == 0:
            if count >= minimum:
                out[i, 1] = total / count
            total, count = 0.0, 0
    return out


@nb.njit(cache=True)
def draw_bootstrap(
    location,
    scale,
    ar,
    df,
    innovation_scale,
    volatility,
    empirical,
    innovations,
    reference_mask,
    mask_blocks,
    phase0,
    monitor_phase0,
    horizon,
    cap,
    seed,
    absolute,
    window,
    window_fraction,
    allowance,
):
    np.random.seed(seed)
    burn = 200
    n, h = len(reference_mask), horizon
    order = len(ar)
    history = np.zeros(order)
    path = np.empty(h)
    monitor_mask = np.empty(h, dtype=np.bool_)
    maxima = np.empty((cap, 2))
    omega, alpha, beta = volatility
    unconditional_variance = omega / (1 - alpha - beta)
    for rep in range(cap):
        history[:] = 0.0
        block_length = mask_blocks.shape[1]
        source = 0
        for hour in range(h):
            point = (monitor_phase0 + hour) % block_length
            if hour == 0 or point == 0:
                source = np.random.randint(len(mask_blocks))
            monitor_mask[hour] = mask_blocks[source, point]
        total = 0.0
        squares = 0.0
        count = 0
        variance = unconditional_variance
        for tick in range(-burn, n + h):
            unit_innovation = (
                innovations[np.random.randint(len(innovations))]
                if empirical
                else innovation_scale * np.random.standard_t(df)
            )
            shock = np.sqrt(variance) * unit_innovation
            variance = omega + alpha * shock**2 + beta * variance
            value = shock
            for lag in range(order):
                value += ar[lag] * history[lag]
            for lag in range(order - 1, 0, -1):
                history[lag] = history[lag - 1]
            if order:
                history[0] = value
            if tick < 0:
                continue
            phase = (phase0 + tick if tick < n else monitor_phase0 + tick - n) % len(location)
            observation = location[phase] + scale[phase] * value
            observation = abs(observation) if absolute else observation
            if tick < n:
                if reference_mask[tick]:
                    total += observation
                    squares += observation * observation
                    count += 1
            else:
                idx = tick - n
                path[idx] = observation if monitor_mask[idx] else np.nan
        mean = total / count
        spread = np.sqrt(max(squares / count - mean**2, 1e-12))
        scores = score_paths((path - mean) / spread, window, window_fraction, allowance)
        for detector in range(2):
            maxima[rep, detector] = scores[:, detector].max()
    return maxima
