"""Merge monotone finite ranks on a fixed partition."""

import numpy as np

EXPONENTS = {"power_1_5": 1.5, "power_1": 1.0}


def power_table(size, exponent):
    """Map numerator 0 (no view) and 1..size (observed) to e-values."""
    weights = np.arange(1, size + 1, dtype=float) ** (-exponent)
    return np.r_[0.0, size * weights / weights.sum()]


def monthly_ranks(paths, bank):
    """Convert detector paths, with unseen scores encoded as -inf, to ranks."""
    prefix = np.maximum.accumulate(paths, axis=2)
    size = len(bank) + 1
    ranks = size - np.searchsorted(bank, prefix, side="left")
    return np.where(np.isfinite(prefix), ranks, 0)


def trace(ranks, size, method):
    """Evaluate exactly the same monthly rule on each observed prefix."""
    n, parts, ticks = ranks.shape
    if method in EXPONENTS:
        current = power_table(size, EXPONENTS[method])[ranks]
        closed = np.cumsum(current[:, :, -1], axis=1)
        total = current + np.c_[np.zeros(n), closed[:, :-1]][:, :, None]
        return parts / np.maximum(parts, total)

    order = int(method.removeprefix("order_"))
    available_ranks = np.where(ranks > 0, ranks, size)
    history = available_ranks[:, :, -1]
    tails = np.ones((n, parts, ticks))
    for slot in range(order - 1, parts):
        previous = np.broadcast_to(history[:, None, :slot], (n, ticks, slot))
        candidate = np.concatenate((previous, available_ranks[:, slot, :, None]), axis=2)
        numerator = np.partition(candidate, order - 1, axis=2)[:, :, order - 1]
        tails[:, slot] = np.minimum(1.0, parts * numerator / (order * size))
    return tails


def attainable(observed_count, size, parts, method):
    """Smallest monthly p possible given the count and the same rank grid."""
    if method in EXPONENTS:
        cap = power_table(size, EXPONENTS[method])[1]
        return parts / np.maximum(parts, observed_count * cap)
    order = int(method.removeprefix("order_"))
    return np.where(observed_count >= order, min(1.0, parts / (order * size)), 1.0)


def smoke():
    bank = np.arange(150)
    paths = np.full((3, 5, 4), -np.inf)
    paths[0, :2, 1] = 150
    paths[1, :2, 1] = 149  # Tie with the bank maximum is conservative.
    paths[2, 1, 1] = 150  # One extreme does not suffice for the power rule.
    ranks = monthly_ranks(paths, bank)
    np.testing.assert_array_equal(ranks[:, :2, 1], [[1, 1], [2, 2], [0, 1]])
    np.testing.assert_array_equal(trace(ranks, 151, "power_1_5")[:, -1, -1] <= 0.05, [True, False, False])
    for method in ("power_1_5", "power_1", "order_1", "order_2", "order_3"):
        tails = trace(ranks, 151, method).reshape(3, -1)
        assert (np.diff(tails, axis=1) <= 1e-14).all()
        future = ranks.copy()
        future[:, 2:] = 1
        np.testing.assert_array_equal(trace(ranks, 151, method)[:, :2], trace(future, 151, method)[:, :2])
        for observed in range(6):
            best = np.zeros((1, 5, 1), dtype=int)
            best[0, :observed] = 1
            np.testing.assert_allclose(trace(best, 151, method)[0, -1, -1], attainable(observed, 151, 5, method))
    for exponent in EXPONENTS.values():
        assert abs(power_table(151, exponent)[1:].mean() - 1) < 1e-14
