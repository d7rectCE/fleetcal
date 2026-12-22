"""Finite-window test of a constant affine conditional median.

No fit is plugged in. For the true b,rho and any predictable +/- guess
a strictly correct residual sign has conditional probability at most .5.
The number correct is therefore stochastically dominated by Bin(n,.5).
Simultaneously pay for all five guesses. Lower-bound the largest number
correct for EVERY possible pair (b,rho) before converting to an upper p.
Ties never earn a point. Conditional symmetry is unnecessary.
"""

import math

import numpy as np
from numba import njit

from fleetcal.innovations import _bound
from fleetcal.local import WIDTHS, _normalize, _profile, _quadratics, _rank, _schedule


def _table():
    table = np.ones((len(WIDTHS), 2 * max(WIDTHS) + 1))
    for j, w in enumerate(WIDTHS):
        n = 2 * w - 2
        total = 0
        for i in range(n, -1, -1):
            total += math.comb(n, i)
            table[j, i] = min(1.0, math.nextafter((5 * total) / (1 << n), 1.0))
    return table


_TAIL = _table()


@njit
def _prepare(x):
    w = len(x) // 2
    n = len(x) - 2
    y, lag, h = np.empty(n), np.empty(n), np.empty(n, dtype=np.int64)
    for start in (0, w):
        total = 0.0
        for r in range(1, w):
            j = r - 1 if start == 0 else w - 1 + r - 1
            prev = x[start + r - 1]
            total += prev
            h[j] = 1 if total / r >= prev else -1
            lag[j] = prev
            y[j] = x[start + r]
    # Pure algebraic reparameterization of the free intercept. Neither
    # center is used to form a prediction in h.
    y -= y.mean()
    lag -= lag.mean()
    return y, lag, h


@njit
def _counts(positive, negative, up, down, revert):
    return max(positive, negative, up, down, revert)


@njit
def _sweep(y, lag, h, rho, radius, floor):
    # For each possible intercept count only strict signs that hold
    # over the entire coefficient cell. Sweep the 2n line endpoints:
    # drop all positive points before adding any negatives at a tie.
    n = len(y)
    bounds = np.empty(2 * n)
    a, b, u, d, g = 0, 0, 0, 0, 0
    for i in range(n):
        v = y[i] - rho * lag[i]
        rad = radius * abs(lag[i]) + 1e-12
        bounds[i], bounds[n + i] = v - rad, v + rad
        if bounds[i] > 0:
            a += 1
            u += i < n // 2
            d += i >= n // 2
            g += h[i] > 0
        if bounds[n + i] < 0:
            b += 1
            u += i >= n // 2
            d += i < n // 2
            g += h[i] < 0
    # Underpowered even at b'=0. Abstain instead of sorting.
    if _counts(a, b, u, d, g) < floor:
        return 0
    order = np.argsort(bounds)
    a, b, u, d, g = n, 0, n // 2, n // 2, np.sum(h > 0)
    best = n
    i = 0
    while i < 2 * n:
        k = i
        while k < 2 * n and bounds[order[k]] == bounds[order[i]]:
            q = order[k]
            if q < n:
                a -= 1
                u -= q < n // 2
                d -= q >= n // 2
                g -= h[q] > 0
            k += 1
        best = min(best, _counts(a, b, u, d, g))
        if best < floor:
            return 0
        for step in range(i, k):
            q = order[step] - n
            if q >= 0:
                b += 1
                u += q >= n // 2
                d += q < n // 2
                g += h[q] < 0
        i = k
    return best


@njit
def _signs(x, j, floor):
    y, lag, h = _prepare(x)
    point = _sweep(y, lag, h, 0.0, 0.0, floor)
    if point < floor:
        return 1.0, 1.0, 1.0
    partial = point
    full = point
    # Start near 0 and move out to the endpoints. Every cell must pass.
    for i in range(16):
        for direction in (1, -1):
            rho = direction * (2 * i + 1) / 32.0
            n = _sweep(y, lag, h, rho, 1.0 / 32.0, floor)
            full = min(full, n)
            if i < 8:
                partial = min(partial, n)
            if full < floor:
                return 1.0, _TAIL[j, partial], _TAIL[j, point]
    return _TAIL[j, full], _TAIL[j, partial], _TAIL[j, point]


@njit
def _issued(p, cost, k):
    return math.nextafter(math.nextafter(p * cost, 1.0) * k, 1.0) <= 0.05


@njit
def _scan(paths, costs, cuts, k):
    out = np.zeros((4, len(paths), paths.shape[1]), np.bool_)
    for q in range(len(paths)):
        last = np.zeros(4, np.int64)
        for t in range(32, paths.shape[1] + 1, 4):
            for j in range(len(costs)):
                w = WIDTHS[j]
                if t < 2 * w:
                    break
                if t % (w // 4):
                    continue
                x = _normalize(paths[q, t - 2 * w : t])
                floor = cuts[j]
                if floor <= len(x) - 2:
                    p = _signs(x, j, floor)
                    for i in range(3):
                        if t - 2 * w >= last[i] and _issued(p[i], costs[j], k):
                            last[i] = t
                            out[i, q, t - 1] = True
                    if t - 2 * w >= last[3] and _issued(p[0], 2 * costs[j], k):
                        last[3] = t
                        out[3, q, t - 1] = True
                if t - 2 * w >= last[3]:
                    z = _profile(_quadratics(x - x[0]), w)
                    # Same unadjusted E226 scores with half the budget.
                    if (
                        _issued(z, 2 * costs[j], k)
                        and _issued(_rank(x, j), 2 * costs[j], k)
                        and _issued(_bound(x, j, costs[j]), 2 * costs[j], k)
                    ):
                        last[3] = t
                        out[3, q, t - 1] = True
    return out


def evaluate(paths, k=100):
    plan = _schedule(paths.shape[1], 1)
    costs = np.array([c for w, c in plan], int)
    cuts = np.array(
        [
            next((i for i in range(2 * w - 1) if _TAIL[j, i] * c * k <= 0.050000001), 2 * w)
            for j, (w, c) in enumerate(plan)
        ],
        int,
    )
    out = _scan(paths, costs, cuts, k)
    return dict(zip(("median", "median_half", "median_zero", "dual"), out, strict=True))
