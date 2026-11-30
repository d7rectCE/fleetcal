"""Causal order-statistic merging of ranks across predetermined segments."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Replay:
    tail: np.ndarray
    available: np.ndarray
    hour: np.ndarray
    selected: np.ndarray
    covered_slots: np.ndarray
    thresholds: np.ndarray


def replay(paths, bank, confirmations, level, *, address):
    """Evaluate [period, segment, tick, model] paths with sorted phase banks."""
    periods, parts, width, members = paths.shape
    if bank.shape[0] != parts or not 1 <= confirmations <= parts:
        raise ValueError("align banks and paths and use a feasible confirmation count")
    size = bank.shape[1]
    ranks = np.arange(1, size + 2)
    monthly_levels = parts * ranks / (confirmations * (size + 1))
    rank_limit = int((monthly_levels <= level).sum())
    cuts = bank[:, -rank_limit] if rank_limit else np.full(parts, np.inf)
    available_slots = np.isfinite(paths).any(axis=2)
    coverage = available_slots.sum(axis=1).max(axis=1) if address else available_slots.any(axis=2).sum(axis=1)
    cutoff = cuts[None, :, None, None]
    crosses = paths > cutoff
    ticks = parts * width
    first = np.where(crosses.any(axis=2), crosses.argmax(axis=2) + width * np.arange(parts)[None, :, None], ticks)
    peaks = paths.max(axis=2)
    numerator = np.stack(
        [size + 1 - np.searchsorted(values, peaks[:, j], side="left") for j, values in enumerate(bank)],
        axis=1,
    )
    if address:
        earliest = np.partition(first, confirmations - 1, axis=1)[:, confirmations - 1, :]
        best = earliest.min(axis=1)
        flat = paths.reshape(periods, ticks, members)
        current = flat[np.arange(periods), np.minimum(best, ticks - 1), :]
        selected = np.where(best < ticks, np.where(earliest == best[:, None], current, -np.inf).argmax(axis=1), -1)
        endpoint = np.partition(numerator, confirmations - 1, axis=1)[:, confirmations - 1, :].min(axis=1)
    else:
        by_segment = first.min(axis=2)
        best = np.partition(by_segment, confirmations - 1, axis=1)[:, confirmations - 1]
        endpoint = np.partition(numerator.min(axis=2), confirmations - 1, axis=1)[:, confirmations - 1]
        selected = np.full(periods, -1, dtype=int)
    tail = np.where((coverage >= confirmations) & (size > 0), np.minimum(1, monthly_levels[endpoint - 1]), np.nan)
    hour = np.where(best < ticks, best + 1, 0)
    if not np.array_equal(hour > 0, tail <= level):
        raise AssertionError("causal decisions disagree with the merged closing rank")
    return Replay(tail, (coverage >= confirmations) & (rank_limit > 0), hour, selected, coverage, cuts)


def possible_release(paths, confirmations, *, address):
    observed = np.isfinite(paths)
    present = observed.any(axis=2)
    if not address:
        present = present.any(axis=2, keepdims=True)
        observed = np.broadcast_to(observed.any(axis=3, keepdims=True), observed.shape)
    past = present.cumsum(axis=1) - present
    return (observed & (past[:, :, None, :] >= confirmations - 1)).reshape(paths.shape[0], -1, paths.shape[-1])


def smoke_rule():
    bank = np.tile(np.arange(100), (5, 1))
    paths = np.full((3, 5, 4, 2), -np.inf)
    paths[:, :, 1, :] = 0
    paths[0, 0, 1, 0] = 98.5
    paths[0, 1, 1, 0] = 98.5
    paths[1, 0, 1, 0] = 98.5
    paths[1, 1, 1, 1] = 98.5
    paths[2, 0, 1, 0] = 99
    paths[2, 1, 1, 0] = 98.5
    np.testing.assert_array_equal(replay(paths, bank, 2, 0.05, address=True).hour, [6, 0, 6])
    np.testing.assert_array_equal(replay(paths, bank, 2, 0.05, address=False).hour, [6, 6, 6])
    np.testing.assert_array_equal(replay(paths, bank, 1, 0.05, address=True).hour, [0, 0, 0])
    np.testing.assert_array_equal(replay(paths, bank, 1, 0.1, address=True).hour, [2, 2, 2])
    future = paths.copy()
    future[:, 3:] = 1e9
    np.testing.assert_array_equal(replay(future, bank, 2, 0.05, address=True).hour[[0, 2]], [6, 6])
    assert not possible_release(paths, 2, address=True)[:, :4].any()
    # Under the arbitrary-dependence null, each column is a uniform rank.
    # The first three periods each arrange two ranks <= 2, attaining .05.
    null_ranks = np.empty((60, 3), dtype=int)
    for col in range(3):
        rare = np.arange(3) != col
        null_ranks[:3, col][rare] = (1, 2)
        null_ranks[np.r_[~rare, np.ones(57, dtype=bool)], col] = np.arange(3, 61)
    assert (3 * np.partition(null_ranks, 1, axis=1)[:, 1] / 120 <= 0.05).mean() == 0.05
