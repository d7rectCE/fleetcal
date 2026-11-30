"""Calibrate masked finite-horizon detectors on a fitted null."""

import numpy as np
from model import draw_bootstrap, fit_null, score_paths

WINDOW, WINDOW_FRACTION, ALLOWANCE = 168, 0.80, 0.25


def daily_mask_blocks(available, reference_phase):
    """Extract complete UTC days from the reference's original time grid."""
    shift = (-reference_phase) % 24
    count = (len(available) - shift) // 24
    if count < 3:
        raise ValueError("Too few reference days to estimate availability")
    return available[shift : shift + count * 24].reshape(count, 24)


def simulate_maxima(reference, horizon, reference_phase, monitor_phase, total, seed, *, profile, calibration):
    if calibration not in {"direct", "sieve_t", "sieve_empirical", "garch_t"}:
        raise ValueError(f"Unknown calibration: {calibration}")
    available = np.isfinite(reference)
    absolute = calibration != "direct"
    values = np.where(available, reference, np.nan)
    if not absolute:
        values = np.abs(values)
    model = fit_null(values, reference_phase, profile, garch=calibration == "garch_t")
    blocks = daily_mask_blocks(available, reference_phase)
    rng = np.random.default_rng(seed)
    for start in range(0, total, 32):
        yield draw_bootstrap(
            model.location,
            model.scale,
            model.ar,
            model.innovation_df,
            model.innovation_scale,
            model.volatility,
            calibration == "sieve_empirical",
            model.innov,
            available,
            blocks,
            reference_phase,
            monitor_phase,
            horizon,
            min(total - start, 32),
            rng.integers(2**32),
            absolute,
            WINDOW,
            WINDOW_FRACTION,
            ALLOWANCE,
        )


def observed_paths(reference, monitor):
    loss = np.abs(reference)
    spread = np.nanstd(loss)
    if spread <= 0 or not np.isfinite(spread):
        raise ValueError("Reference loss variability is zero or unknown")
    return score_paths((np.abs(monitor) - np.nanmean(loss)) / spread, WINDOW, WINDOW_FRACTION, ALLOWANCE)


def first_alerts(paths, bootstrap_batches, total, levels, margins, *, require_full=False):
    """Return first indices or H for prespecified q/m combinations, with inclusive tail counts."""
    endpoint = paths.max(axis=0)
    q = np.asarray(levels, dtype=float)
    margin = np.broadcast_to(margins, q.shape)
    if not np.all((q >= 0) & (q < 1) & np.isfinite(margin) & (margin >= 1)):
        raise ValueError("Use local levels in [0, 1) and finite margins >= 1")
    ranks = (q * (total + 1) / margin).astype(int)
    ranks -= margin * (ranks / (total + 1)) > q
    ranks += margin * ((ranks + 1) / (total + 1)) <= q
    counts = np.zeros(paths.shape[1], dtype=int)
    hits = np.full((len(ranks), paths.shape[1]), len(paths), dtype=int)
    if not require_full and not ranks.any():
        return hits, 0, None

    retained = []
    simulated = 0
    for maxima in bootstrap_batches:
        counts += (maxima >= endpoint).sum(axis=0)
        simulated += len(maxima)
        retained.append(maxima)
        if not require_full and (counts >= ranks.max()).all():
            return hits, simulated, None
    if simulated != total:
        raise ValueError(f"Expected {total} maxima, received {simulated}")

    ordered = np.sort(np.vstack(retained), axis=0)
    for row, rank in enumerate(ranks):
        if rank:
            crossed = paths > ordered[-rank]
            hits[row] = np.where(crossed.any(axis=0), crossed.argmax(axis=0), len(paths))
    if not np.array_equal(hits < len(paths), counts[None, :] < ranks[:, None]):
        raise AssertionError("First alert and endpoint rank disagree")
    return hits, simulated, ordered
