"""Fixed-horizon ranks for the third-largest of five segment maxima."""

from itertools import combinations
from math import comb

import numpy as np

PARTS = 5
REQUIRED = 3


def batch_table(m):
    """Exact upper hypergeometric tails indexed by number of bank values >= T."""
    total = m + PARTS
    denominator = comb(total, PARTS)
    return np.array(
        [
            sum(comb(g + REQUIRED, k) * comb(total - g - REQUIRED, PARTS - k) for k in range(REQUIRED, PARTS + 1))
            / denominator
            for g in range(m + 1)
        ]
    )


def month_table(m):
    return np.arange(1, m + 2) / (m + 1)


def peak_median(peaks):
    return np.partition(peaks, PARTS - REQUIRED, axis=-1)[..., PARTS - REQUIRED]


def median_trace(paths):
    """Use -inf for future segments and retain the visible segment maximum."""
    periods, parts, ticks = paths.shape
    if parts != PARTS:
        raise ValueError("expected five predeclared segments")
    current = np.maximum.accumulate(paths, axis=2)
    closed = current[:, :, -1]
    trace = np.full_like(paths, -np.inf)
    for slot in range(REQUIRED - 1, PARTS):
        history = np.broadcast_to(closed[:, None, :slot], (periods, ticks, slot))
        candidates = np.concatenate((history, current[:, slot, :, None]), axis=2)
        trace[:, slot] = np.partition(candidates, slot + 1 - REQUIRED, axis=2)[:, :, slot + 1 - REQUIRED]
    return trace


def vector_rank(bank, statistic):
    """Count bank values at least as large as the statistic, including ties."""
    return bank.shape[1] - (bank < statistic[:, None]).sum(axis=1)


def smoke():
    # Enumerate every possible role allocation for small, distinct combined scores.
    combined = np.arange(9)
    p_values = []
    tab = batch_table(4)
    for selected in combinations(combined, PARTS):
        test = np.asarray(selected)
        bank = np.setdiff1d(combined, test)
        observed = peak_median(test)
        g = np.count_nonzero(bank >= observed)
        same_or_more = sum(peak_median(np.asarray(other)) >= observed for other in combinations(combined, PARTS))
        assert tab[g] == same_or_more / comb(9, 5)
        p_values.append(tab[g])
    assert all(np.mean(np.array(p_values) <= v) <= v + 1e-15 for v in set(p_values))
    assert 0.000016 < batch_table(150)[0] < 0.000017
    x = np.full((3, PARTS, 4), -np.inf)
    x[0, :3, 2] = 8
    x[1, :2, 2] = 8
    x[2, :3, 2] = 4
    t = median_trace(x).reshape(3, -1)
    np.testing.assert_array_equal(t[:, -1], [8, -np.inf, 4])
    np.testing.assert_array_equal(t[:, 9], -np.inf)
    np.testing.assert_array_equal(t[:, 10], [8, -np.inf, 4])
    y = x.copy()
    y[:, 3:] = 100
    np.testing.assert_array_equal(median_trace(x)[:, :3], median_trace(y)[:, :3])
    assert vector_rank(np.array([[1, 4, 4, 5]]), np.array([4]))[0] == 3
