"""Log-domain mixture over bets and unknown starts within a fixed period."""

import math

import numba as nb
import numpy as np

BET_FRACTIONS = (0.10, 0.30, 0.60)


@nb.njit(cache=True)
def log_paths(hits, limits):
    """Return local log-wealth for [period, hour, member] arrays."""
    n, horizon, members = hits.shape
    result = np.empty(hits.shape)
    share = -math.log(horizon)
    lanes = len(BET_FRACTIONS)
    for i in range(n):
        running = np.full((members, lanes), -np.inf)
        for t in range(horizon):
            future = (horizon - t - 1) / horizon
            log_future = math.log(future) if future else -np.inf
            for k in range(members):
                gain = (1.0 / limits[i, t, k] - 1.0) if hits[i, t, k] else -1.0
                for j, fraction in enumerate(BET_FRACTIONS):
                    running[k, j] = np.logaddexp(running[k, j], share) + math.log1p(fraction * gain)
                peak = running[k].max()
                started = peak + math.log(np.exp(running[k] - peak).sum() / lanes)
                result[i, t, k] = np.logaddexp(started, log_future)
    return result


def group_paths(log_local):
    return np.logaddexp.reduce(log_local, axis=-1) - math.log(log_local.shape[-1])


def release(paths, level):
    crosses = paths >= -math.log(level)
    first = np.where(crosses.any(axis=1), crosses.argmax(axis=1) + 1, 0)
    log_peak = np.maximum(paths.max(axis=1), 0.0)
    return first, log_peak


def verify():
    hits = np.array([True, False, True, True, False])
    limits = np.array([0.10, 0.80, 0.05, 0.20, 0.60])
    reference = []
    for t in range(1, len(hits) + 1):
        wealth = []
        for b in BET_FRACTIONS:
            factors = 1 - b + b * hits[:t] / limits[:t]
            wealth.append((len(hits) - t + sum(factors[i:].prod() for i in range(t))) / len(hits))
        reference.append(np.mean(wealth))
    observed = log_paths(hits[None, :, None], limits[None, :, None])
    np.testing.assert_allclose(np.exp(observed.ravel()), reference, rtol=1e-14)
    huge = log_paths(np.ones((1, 720, 1), dtype=bool), np.full((1, 720, 1), 0.01))
    assert np.isfinite(huge).all() and huge[0, -1, 0] > 750
