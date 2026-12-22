"""Exhaustive coupling and convolution checks, and all integer bins of E251."""

import itertools
from fractions import Fraction as F

import numpy as np
from envelope import ZONES, bank, clipped, weights
from scipy.stats import binom


def tiny():
    counts = []
    for m, n, b in ((2, 2, 0), (3, 2, 1), (2, 3, 1)):
        observed = np.zeros((m + 1, n + 1), int)
        for word in itertools.product(range(4), repeat=m + n):
            lower, actual, upper = [], [], []
            for part in (word[:m], word[m:]):
                y = 0
                for j, draw in enumerate(part):
                    cutoff = (4 if y else 0) if b and j == 1 else 1 + y % 3
                    y += int(draw < cutoff)
                lower.append(sum(v < 1 for v in part) - b)
                upper.append(sum(v < 3 for v in part) + b)
                actual.append(y)
            assert all(l <= v <= h for l, v, h in zip(lower, actual, upper, strict=True))
            observed[max(lower[0], 1), max(lower[1], 1)] += 1
        counts.append(int(observed.sum()))
        x, y = [clipped(r, np.array([0.25]), np.arange(1, r + 1), -b) for r in (m, n)]
        np.testing.assert_allclose(observed[1:, 1:] / counts[-1], np.outer(x, y), atol=1e-14)
        # Exact prefix identity. An earlier accepted flag might spoil success.
        for score in itertools.product(range(4), repeat=3):
            for levels in itertools.combinations_with_replacement(range(4), 3):
                t = [next((j for j, value in enumerate(score) if value >= a), 3) for a in levels]
                assert t[0] <= t[1] <= t[2]
                for onset in (0, 1, 2):
                    assert int(onset <= t[1] < 3) >= int(onset <= t[2] < 3) - int(t[0] < onset)
        # An arbitrary first transition, then clean, possibly history-dependent.
        for tilt, base in ((F(4, 5), F(1, 4)), (F(5, 4), F(3, 4))):
            total = F(0)
            for path in itertools.product((0, 1), repeat=m + n):
                val = F(1)
                for j, bit in enumerate(path):
                    p = F(1) if b and j == 0 else F(1 + sum(path[:j]) % 3, 4)
                    val *= (p if bit else 1 - p) * tilt**bit / (1 - base + base * tilt)
                total += val
            assert total <= max(tilt, 1 / tilt) ** b
    assert (np.diff(bank.K, axis=0) >= 0).all() and (np.diff(bank.K, axis=1) >= 0).all()
    for b in (-16, 0, 16):
        left, right = [binom.pmf(z - b, m, p) for z, m, p in zip(ZONES, bank.M, bank.P, strict=True)]
        for pmf, z, m, p in zip((left, right), ZONES, bank.M, bank.P, strict=True):
            pmf[0] += binom.cdf(z[0] - b - 1, m, p)
        brute = np.bincount((bank.K - bank.LABELS[0]).ravel(), np.outer(left, right).ravel())
        np.testing.assert_allclose(weights(bank.P[:, None], b)[:, 0, 0], brute, atol=1e-12)
    return counts
