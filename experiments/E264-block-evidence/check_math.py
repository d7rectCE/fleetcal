"""Independent scalar bisection and direct summation for the E264 pilot."""

import math
from itertools import product

import numpy as np
from scipy.special import logsumexp, xlogy

from fleetcal import block_evidence as be


def check():
    count = 0
    for n, m, b, g in product([0, 5, 719], [0, 2.25, 2460], [0.05, 0.66], [1, 1.25]):
        for x, y in product([0, n // 2, n], [0, m / 2, m]):
            a = 0.06

            def objective(r, x=x, y=y, n=n, m=m, b=b, a=a, g=g):
                f = r / (r + g * (1 - r))
                return (
                    xlogy(x, r / a)
                    + xlogy(n - x, (1 - r) / (1 - a))
                    + xlogy(y, max(f, b) / b)
                    + xlogy(m - y, (1 - max(f, b)) / (1 - b))
                )

            left, right = 0.0, 1.0
            for _ in range(70):
                r = (left + right) / 2
                if x + y > n * r + m * r / (r + g * (1 - r)):
                    left = r
                else:
                    right = r
            test = be._cost(x, n, y, m, b, a, g)[1]
            ref = max(objective(z) for z in [0.0, 1.0, x / n if n else 0.0, g * b / (1 - b + g * b), right])
            assert abs(test - ref) < 1e-8, (n, x, y, m, b, g, test, ref)
            count += 1
    rng = np.random.default_rng(42)
    edge = rng.integers(4, size=720)
    pred = np.log(np.array([0.92, 0.08, 0.28, 0.72]) / np.array([0.94, 0.06, 0.34, 0.66]))
    q = np.log(np.array([0.82, 0.18, 0.22, 0.78]) / np.array([0.94, 0.06, 0.34, 0.66]))
    iid = np.log(np.array([0.55, 0.45, 0.55, 0.45]) / np.array([0.94, 0.06, 0.34, 0.66]))
    state = (0.0, -math.inf, -math.inf)
    for t, k in enumerate(edge, 1):
        state = be._advance(t, k, 0.08, 0.72, *state)
        if t in (1, 50, 528, 529, 530, 720):
            for j, vec in enumerate([q, iid], 1):
                expected = logsumexp([pred[edge[:s]].sum() + vec[edge[s:t]].sum() for s in range(min(t, 529))])
                assert abs(expected - state[j]) < 1e-9
    return count
