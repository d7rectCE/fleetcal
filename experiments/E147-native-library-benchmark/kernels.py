"""Deterministic synthetic kernels and native-score equivalents for E147.

All generators return independent complete paths.  No function in this module
changes NumPy's process-global random state.
"""

from __future__ import annotations

from typing import Final

import numpy as np
from numba import njit

LAWS: Final[tuple[str, ...]] = (
    "iid_gaussian",
    "ar_gaussian",
    "ar_t3",
    "garch",
)

_BURN: Final[int] = 512
_AR_PHI: Final[float] = 0.7
_MIN_REFERENCE_SD: Final[float] = 0.001


def _validate_count_horizon_seed(count: int, horizon: int, seed: int) -> None:
    if isinstance(count, (bool, np.bool_)) or not isinstance(count, (int, np.integer)):
        raise TypeError("count must be an integer")
    if isinstance(horizon, (bool, np.bool_)) or not isinstance(horizon, (int, np.integer)):
        raise TypeError("horizon must be an integer")
    if isinstance(seed, (bool, np.bool_)) or not isinstance(seed, (int, np.integer)):
        raise TypeError("seed must be an integer")
    if count <= 0:
        raise ValueError("count must be positive")
    if horizon <= 0:
        raise ValueError("horizon must be positive")


def _child_generators(count: int, seed: int) -> list[np.random.Generator]:
    # Per-path child streams make a prefix invariant to the requested count and
    # horizon, while retaining independent full paths.
    return [np.random.default_rng(child) for child in np.random.SeedSequence(seed).spawn(count)]


@njit(cache=False)
def _ar_recurrence(innovations: np.ndarray, horizon: int, phi: float, mean: float) -> np.ndarray:
    values = np.empty(horizon, dtype=np.float64)
    state = mean
    for tick in range(innovations.size):
        state = mean + phi * (state - mean) + innovations[tick]
        if tick >= _BURN:
            values[tick - _BURN] = state
    return values


def _ar_path(
    rng: np.random.Generator,
    horizon: int,
    phi: float,
    mean: float,
    innovation_sd: float,
    t3: bool = False,
) -> np.ndarray:
    total = _BURN + horizon
    if t3:
        innovations = rng.standard_t(3, size=total) * np.sqrt(1.0 / 3.0) * innovation_sd
    else:
        innovations = rng.normal(size=total) * innovation_sd
    return _ar_recurrence(innovations, horizon, phi, mean)


@njit(cache=False)
def _garch_recurrence(innovations: np.ndarray, horizon: int) -> np.ndarray:
    omega, alpha, beta = 0.05, 0.10, 0.85
    values = np.empty(horizon, dtype=np.float64)
    variance = omega / (1.0 - alpha - beta)
    previous = 0.0
    for tick in range(innovations.size):
        variance = omega + alpha * previous * previous + beta * variance
        previous = innovations[tick] * np.sqrt(variance)
        if tick >= _BURN:
            values[tick - _BURN] = previous
    return values


def _garch_path(rng: np.random.Generator, horizon: int) -> np.ndarray:
    return _garch_recurrence(rng.normal(size=_BURN + horizon), horizon)


def generate(law: str, count: int, horizon: int, seed: int) -> np.ndarray:
    """Generate independent float64 null paths of shape ``(count, horizon)``.

    Dependent laws discard 512 transitions.  AR laws have phi=0.7 and unit
    stationary variance; the t3 innovations are scaled to unit variance.
    """
    if law not in LAWS:
        raise ValueError(f"unknown law {law!r}; expected one of {LAWS}")
    _validate_count_horizon_seed(count, horizon, seed)

    result = np.empty((count, horizon), dtype=np.float64)
    generators = _child_generators(count, seed)
    if law == "iid_gaussian":
        for row, rng in enumerate(generators):
            result[row] = rng.normal(size=horizon)
    elif law == "ar_gaussian":
        innovation_sd = np.sqrt(1.0 - _AR_PHI * _AR_PHI)
        for row, rng in enumerate(generators):
            result[row] = _ar_path(rng, horizon, _AR_PHI, 0.0, innovation_sd)
    elif law == "ar_t3":
        innovation_sd = np.sqrt(1.0 - _AR_PHI * _AR_PHI)
        for row, rng in enumerate(generators):
            result[row] = _ar_path(rng, horizon, _AR_PHI, 0.0, innovation_sd, t3=True)
    else:
        for row, rng in enumerate(generators):
            result[row] = _garch_path(rng, horizon)
    return result


def simulate_model(
    count: int,
    horizon: int,
    seed: int,
    phi: float,
    mean: float,
    innovation_sd: float,
) -> np.ndarray:
    """Simulate independent Gaussian AR(1) paths with a 512-tick burn-in."""
    _validate_count_horizon_seed(count, horizon, seed)
    if not np.isfinite(phi) or not np.isfinite(mean) or not np.isfinite(innovation_sd):
        raise ValueError("phi, mean, and innovation_sd must be finite")
    if innovation_sd < 0.0:
        raise ValueError("innovation_sd must be non-negative")

    result = np.empty((count, horizon), dtype=np.float64)
    for row, rng in enumerate(_child_generators(count, seed)):
        result[row] = _ar_path(rng, horizon, float(phi), float(mean), float(innovation_sd))
    return result


def _reference_array(reference: np.ndarray) -> np.ndarray:
    values = np.asarray(reference, dtype=np.float64)
    if values.ndim != 1 or values.size < 2:
        raise ValueError("reference must be a one-dimensional array with at least two values")
    if not np.all(np.isfinite(values)):
        raise ValueError("reference must contain only finite values")
    return values


def fit_ar(reference: np.ndarray) -> dict[str, float]:
    """Fit a clipped mean-centred Gaussian AR(1) model to signed residuals."""
    values = _reference_array(reference)
    mean = float(np.mean(values))
    centered = values - mean
    denominator = float(np.dot(centered[:-1], centered[:-1]))
    if denominator == 0.0:
        phi = 0.0
    else:
        phi = float(np.dot(centered[1:], centered[:-1]) / denominator)
    phi = float(np.clip(phi, -0.95, 0.95))
    innovations = centered[1:] - phi * centered[:-1]
    innovation_sd = float(np.sqrt(np.mean(innovations * innovations)))
    return {"phi": phi, "mean": mean, "innovation_sd": innovation_sd}


@njit(cache=False)
def _wasserstein_sorted(left: np.ndarray, right: np.ndarray) -> float:
    """Wasserstein-1 for equally weighted empirical samples already sorted."""
    left_count = left.size
    right_count = right.size
    i = 0
    j = 0
    previous = 0.0
    have_previous = False
    distance = 0.0

    while i < left_count or j < right_count:
        if j == right_count or (i < left_count and left[i] < right[j]):
            point = left[i]
        elif i == left_count or right[j] < left[i]:
            point = right[j]
        else:
            point = left[i]
        if have_previous:
            distance += abs(i / left_count - j / right_count) * (point - previous)
        while i < left_count and left[i] == point:
            i += 1
        while j < right_count and right[j] == point:
            j += 1
        previous = point
        have_previous = True
    return distance


@njit(cache=False)
def _score_paths(
    absolute_reference_sorted: np.ndarray,
    reference_sd: float,
    paths: np.ndarray,
    window: int,
    minimum_available: int,
) -> np.ndarray:
    path_count, horizon = paths.shape
    chunk_count = horizon // window
    scores = np.empty((path_count, chunk_count, 2), dtype=np.float64)
    for row in range(path_count):
        for chunk in range(chunk_count):
            start = chunk * window
            end = start + window
            available = 0
            mae_sum = 0.0
            for index in range(start, end):
                value = paths[row, index]
                if not np.isnan(value):
                    available += 1
                    mae_sum += abs(value)
            if available < minimum_available:
                scores[row, chunk, 0] = np.nan
                scores[row, chunk, 1] = np.nan
                continue
            current = np.empty(available, dtype=np.float64)
            fill = 0
            for index in range(start, end):
                value = paths[row, index]
                if not np.isnan(value):
                    current[fill] = abs(value)
                    fill += 1
            current.sort()
            scores[row, chunk, 0] = _wasserstein_sorted(absolute_reference_sorted, current) / reference_sd
            scores[row, chunk, 1] = mae_sum / available
    return scores


def native_scores(reference: np.ndarray, residual_paths: np.ndarray, window: int) -> np.ndarray:
    """Return normalized W1 and MAE for each non-overlapping residual window.

    ``NaN`` residuals are ignored only when at least ``ceil(0.8 * window)``
    values remain in the chunk; otherwise both scores for that chunk are NaN.
    """
    signed_reference = _reference_array(reference)
    paths = np.asarray(residual_paths, dtype=np.float64)
    if paths.ndim != 2 or paths.shape[0] == 0 or paths.shape[1] == 0:
        raise ValueError("residual_paths must be a non-empty two-dimensional array")
    if isinstance(window, (bool, np.bool_)) or not isinstance(window, (int, np.integer)):
        raise TypeError("window must be an integer")
    if window <= 0 or paths.shape[1] % window != 0:
        raise ValueError("window must be positive and divide the path horizon exactly")
    if np.any(np.isinf(paths)):
        raise ValueError("residual_paths may contain NaN but not infinite values")

    absolute_reference = np.abs(signed_reference)
    reference_sd = max(float(np.std(absolute_reference, ddof=0)), _MIN_REFERENCE_SD)
    minimum_available = int(np.ceil(0.8 * int(window)))
    return _score_paths(np.sort(absolute_reference), reference_sd, paths, int(window), minimum_available)


def transform(paths: np.ndarray, mode: str, seed: int) -> np.ndarray:
    """Copy residual paths and apply a paired post-half alternative in place."""
    _validate_count_horizon_seed(1, 1, seed)
    values = np.asarray(paths, dtype=np.float64)
    if values.ndim != 2 or values.shape[0] == 0 or values.shape[1] < 2:
        raise ValueError("paths must be a two-dimensional array with horizon at least two")
    if not np.all(np.isfinite(values)):
        raise ValueError("paths must contain only finite values")
    if mode not in {"bias", "ramp", "scale", "rare", "recurrent"}:
        raise ValueError("unknown transform mode")

    result = values.copy()
    half = result.shape[1] // 2
    post = result[:, half:]
    if mode == "bias":
        post += 1.0
    elif mode == "ramp":
        post += np.linspace(0.0, 1.5, post.shape[1], dtype=np.float64)
    elif mode == "scale":
        post *= 1.5
    elif mode == "rare":
        rng = np.random.default_rng(np.random.SeedSequence(seed))
        post[rng.random(post.shape) < 0.05] += 8.0
    else:
        ticks = np.arange(post.shape[1])
        post[:, (ticks % 12) < 6] *= 2.0
    return result
