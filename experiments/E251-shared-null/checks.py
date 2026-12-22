"""Audit bank coupling, interpolation and stopped likelihoods."""

import itertools
from fractions import Fraction as F

import numpy as np
from shared import CAP, GRID, HIGH, LOW, TH, factors, last

from core import A, Q  # isort: skip


def tiny():
    tests = []
    for length, m0, m1 in [(2, 1, 1), (3, 2, 1), (4, 1, 2)]:

        def outcome(i, j):
            return 1 + i + j

        def weight(seq, a):
            return np.prod([a if x else 1 - a for x in seq])

        def brute(a, b, length=length, m0=m0, m1=m1):
            # Two other histories each start with 0. Threshold by pooled counts.
            exact = F(0)
            for data in itertools.product((0, 1), repeat=2 * length):
                rows = [[], []]
                for word in (data[:length], data[length:]):
                    for prev, cur in zip((0, *word[:-1]), word, strict=True):
                        rows[prev].append(cur)
                if len(rows[0]) >= m0 and len(rows[1]) >= m1:
                    k = outcome(sum(rows[0][:m0]), sum(rows[1][:m1]))
                    exact += weight(rows[0], a) * weight(rows[1], b) * a**k
            return exact

        def extended(a, b, m0=m0, m1=m1):
            val = F(0)
            for r in itertools.product((0, 1), repeat=m0):
                for v in itertools.product((0, 1), repeat=m1):
                    k = outcome(sum(r), sum(v))
                    # An extra k successes in independent Bernoulli(a) trials.
                    change = F(4, 5)
                    via_u = change**k * (a / change) ** k
                    if isinstance(a, F):
                        assert via_u == a**k
                    else:
                        assert abs(via_u - a**k) < 1e-14
                    val += weight(r, a) * weight(v, b) * via_u
            return val

        ratio = F(0)
        for i, j in itertools.product(range(1, 5), repeat=2):
            a, b = F(i, 6), F(j, 6)
            ex = brute(a, b)
            bound = extended(a, b)
            assert ex <= bound
            ratio = max(ratio, ex / bound)
        # Uniform grid in logit for the independent, extended event.
        ax = np.array([0.2, 0.5, 0.8])
        for a, b in itertools.product(range(1, 10), repeat=2):
            p, q = 0.2 + 0.06 * a, 0.2 + 0.06 * b
            i, j = int(p >= 0.5), int(q >= 0.5)
            mx = max(extended(x, y) for x in ax[i : i + 2] for y in ax[j : j + 2])
            assert extended(p, q) <= mx * factors(ax, 2 * m0 + m1 + 1)[i] * factors(ax, m1)[j]
        tests.append({"bank": length, "cap_ratio": str(ratio)})
    return tests


def direct(paths, flags, counts, inv, tau, sums):
    for i, x in enumerate(paths[:4]):
        edges = 2 * x[719:-1] + x[720:]
        t = np.r_[0, np.cumsum(np.log(Q / A)[edges])]
        best = np.zeros(len(TH), int)
        for j in np.flatnonzero(flags[i]):
            a = (np.exp(t[j + 1] - t[: min(529, j + 1)]).sum() + max(0, 528 - j)) / 529
            starts = np.arange(max(0, j - 191), min(j + 1, 529))
            d = np.exp(t[j + 1] - t[starts] + (j - 191 - starts) / 10).sum() / 529
            n = np.bincount(edges[: j + 1], minlength=4).reshape(2, 2)
            v = np.clip(n[:, 1] / np.maximum(1, n.sum(axis=1)), LOW, HIGH)
            cap = 1.3 * np.prod((np.stack((1 - v, v), axis=1).ravel() / A) ** n.ravel()) / a
            if cap <= CAP:
                best[(best == 0) & (TH <= d)] = j + 1
        np.testing.assert_array_equal(best, tau[:, i])
    for i, j in ((0, 0), (16, 16), (32, 32), (23, 19)):
        a, b = GRID[0, i], GRID[1, j]
        r = np.array([1 - a, a, 1 - b, b]) / A
        lastp = last(a, b)
        w = np.exp(counts[:, :, :4] @ np.log(r)) * inv * np.where(counts[:, :, 4], lastp / 0.15, (1 - lastp) / 0.85)
        assert np.max(w) <= CAP
        np.testing.assert_allclose(sums[0, :, i, j], w.sum(axis=1), rtol=1.0e-10)
        np.testing.assert_allclose(sums[1, :, i, j], (w * w).sum(axis=1), rtol=1.0e-10)
