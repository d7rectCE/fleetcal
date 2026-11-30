"""Evaluate fixed-rank decisions without generating unnecessary bootstrap paths."""

import numpy as np

from fleetcal.detectors import first_cross, path_max


def first_alerts(observed, specs, bootstrap_batches, total, levels, margin, *, early):
    """Use the same fixed-B decision and first-crossing thresholds in both branches."""
    maximum = path_max(observed, specs)
    grid = np.minimum(1.0, margin * (np.arange(1, total + 2) / (total + 1)))
    ranks = np.searchsorted(grid, levels, side="right")
    if (ranks > total).any():
        raise ValueError("Each local level must be less than one")
    count = np.zeros(len(specs), dtype=int)
    no_alerts = np.full((len(levels), len(specs)), len(observed), dtype=int)
    if early and not ranks.any():
        return no_alerts, 0

    batches = []
    sampled = 0
    for maxima in bootstrap_batches:
        count += (maxima >= maximum).sum(axis=0)
        batches.append(maxima)
        sampled += len(maxima)
        if early and (count >= ranks.max()).all():
            return no_alerts, sampled
    if sampled != total:
        raise ValueError(f"Expected {total} bootstrap maxima, saw {sampled}")

    ordered = np.sort(np.vstack(batches), axis=0)
    alerts = no_alerts.copy()
    for index, rank in enumerate(ranks):
        if rank:
            cutoff = np.nextafter(ordered[-rank], np.inf)
            alerts[index] = first_cross(observed, cutoff, specs)
    if not np.array_equal(alerts < len(observed), count[None, :] < ranks[:, None]):
        raise AssertionError("First-alert time and target rank disagree")
    return alerts, sampled
