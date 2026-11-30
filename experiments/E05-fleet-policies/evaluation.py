"""Measure local errors and simultaneous alert clusters using a whole park as the unit."""

import numpy as np
from scipy.stats import beta

from fleetcal.fleet import bh


def final_bh(maxima, simulated, alpha, margin=1.0):
    """Apply BH once at the closing time, using the full-rank p for every model."""
    simulated = np.asarray(simulated, dtype=float)
    maxima = np.asarray(maxima, dtype=float)
    if simulated.ndim != 2 or maxima.shape != (simulated.shape[1],):
        raise ValueError("Expected one score per model and one column per model in the bootstrap panel")
    counts = np.sum(simulated >= maxima, axis=0)
    p = np.minimum(1, margin * ((counts + 1.0) / (len(simulated) + 1)))
    p[~np.isfinite(maxima)] = 1.0
    return bh(p, alpha), p


def bounded_upper(observed, limit, tail):
    """One-sided empirical Bernstein bound for independent bounded values."""
    observed = np.asarray(observed, dtype=float)
    if observed.ndim != 1 or len(observed) < 2 or not 0 < tail < 1 or limit < 0:
        raise ValueError("Need independent observations, a nonnegative range and a tail probability")
    if not np.isfinite(observed).all() or not np.all((observed >= 0) & (observed <= limit)):
        raise ValueError("A value exceeds the prespecified bound")
    n = len(observed)
    log = np.log(2 / tail)
    radius = np.sqrt(2 * observed.var(ddof=1) * log / n) + 7 * limit * log / (3 * (n - 1))
    return min(limit, float(observed.mean() + radius))


def proportion_upper(success, total, tail):
    if total < 1 or not 0 <= success <= total or not 0 < tail < 1:
        raise ValueError("Invalid binomial count or tail probability")
    return float(beta.ppf(1 - tail, success + 1, total - success)) if success < total else 1.0


def summarize_park(first, changed, horizon, tau, healthy_limit, tail=0.025):
    """Keep false, timely, premature and missed alerts as distinct outcomes."""
    first = np.asarray(first)
    changed = np.asarray(changed, dtype=bool)
    if first.ndim != 2 or first.shape != changed.shape or not np.all((first >= 0) & (first <= horizon)):
        raise ValueError("Expected the same (park, model) grid of first indices and truth")
    if (np.count_nonzero(~changed, axis=1) > healthy_limit).any():
        raise ValueError("More healthy models than the prespecified limit")
    alerted = first < horizon
    false = (alerted & ~changed).sum(axis=1)
    discoveries = alerted.sum(axis=1)
    timely = alerted & changed & (first >= tau)
    premature = alerted & changed & (first < tau)
    affected = changed.sum()
    large = int((false >= 3).sum())
    fdp = np.divide(false, discoveries, out=np.zeros(len(false), dtype=float), where=discoveries > 0)
    powers = np.count_nonzero(timely)
    return {
        "parks": len(false),
        "expected_false": float(false.mean()),
        "expected_false_upper": bounded_upper(false, healthy_limit, tail),
        "three_or_more": large / len(false),
        "three_or_more_upper": proportion_upper(large, len(false), tail),
        "false_discovery_rate": float(fdp.mean()),
        "detection_fraction": powers / affected if affected else None,
        "premature_fraction": np.count_nonzero(premature) / affected if affected else None,
        "detected_delay_median": float(np.median(first[timely] - tau)) if powers else None,
    }
