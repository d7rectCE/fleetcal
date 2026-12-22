"""Local changes with an unknown AR(1) coefficient and exchangeable innovations.

For a fixed scheduled channel-window, suppose *some* rho in [-1,1]
makes the 2(w-1) within-half residuals x[t]-rho*x[t-1] exchangeable.
A constant intercept is immaterial. We never need to estimate the tail
law. In particular iid heavy-tailed innovations are allowed. A gap does
not remove a time step. As in LocalMonitor, either assume the null on
complete potential measurements or justify it conditional on missingness.

At the true rho the two KS tests, corrected by two, give a valid p.
We bound the supremum of that p over the ENTIRE coefficient interval.
The maximum with E225 can only raise a scheduled p. No conditional
validity given a detector flag. Fixed window, scale, channel and fleet
fees and full consumption after each release give the same expected-count
bound as in LocalMonitor; fixed schedule, no cross-address independence.

A persistent level jump can be just one huge innovation under rho=1.
This rule is deliberately conservative about that alternative. Nonlinear
feedback, changing volatility and higher order dependence can all violate
this null without any physical incident or loss of model performance.
"""

from __future__ import annotations

import math
from numbers import Real

import numpy as np
from numba import njit
from scipy.special import betaincinv

from fleetcal.local import (
    WIDTHS,
    LocalMonitor,
    _distance,
    _normalize,
    _profile,
    _quadratics,
    _rank,
    _schedule,
    _tails,
)
from fleetcal.risk import _count

_TABLE = np.ones((len(WIDTHS), max(WIDTHS)))
for _j, _w in enumerate(WIDTHS):
    _TABLE[_j, :_w] = np.minimum(1.0, 2 * _tails(_w - 1))


@njit
def _one_way(upper, lower):
    # For every y, count(upper_A <= y) - count(lower_B <= y)
    # is a lower bound for count(A <= y) - count(B <= y).
    a, b = np.sort(upper), np.sort(lower)
    best = j = 0
    for i, v in enumerate(a):
        while j < len(b) and b[j] <= v:
            j += 1
        best = max(best, i + 1 - j)
    return best


@njit
def _gap(lower, upper, n):
    return max(_one_way(upper[:n], lower[n:]), _one_way(upper[n:], lower[:n]))


@njit
def _enclosure(y, lag, a, b):
    # Symmetric padding after scaling to unit magnitude. One rounding
    # allowance for the innovations and another for centered magnitudes.
    n = len(y) // 2
    left = y - a * lag
    right = y - b * lag
    lo = np.minimum(left, right) - 1e-13
    hi = np.maximum(left, right) + 1e-13
    level = _gap(lo, hi, n)
    m0, m1 = np.median(lo), np.median(hi)
    small = np.maximum(0.0, np.maximum(lo - m1, m0 - hi) - 1e-13)
    big = np.maximum(m1 - lo, hi - m0) + 1e-13
    return max(level, _gap(small, big, n))


@njit
def _point(y, lag, rho):
    z = y - rho * lag
    n = len(z) // 2
    dev = np.abs(z - np.median(z))
    return max(_distance(z, np.argsort(z), n), _distance(dev, np.argsort(dev), n))


@njit
def _bound(x, idx, cost):
    w = WIDTHS[idx]
    y = np.concatenate((x[1:w], x[w + 1 :]))
    lag = np.concatenate((x[: w - 1], x[w:-1]))
    # Subtracting the same affine function from all residuals does
    # not affect either ordering, and tightens enclosures near plateaus.
    lag -= np.median(lag)
    y -= np.median(y)
    table = _TABLE[idx]
    # Points only guide subdivision or abstention. They never certify
    # a rejection. A leaf must cover every possible rho in its interval.
    best = w - 1
    for rho in (1.0, 0.0, -1.0):
        best = min(best, _point(y, lag, rho))
        if table[best] * cost >= 1.0:
            return 1.0
    stack = [(-1.0, 1.0, 0)]
    certified = w - 1
    nodes = 0
    while stack:
        a, b, depth = stack.pop()
        nodes += 1
        if nodes > 255:
            return 1.0
        lower = _enclosure(y, lag, a, b)
        if lower >= best or depth == 14 or table[lower] * cost <= 1e-6:
            certified = min(certified, lower)
        else:
            mid = (a + b) / 2
            best = min(best, _point(y, lag, mid))
            if table[best] * cost >= 1.0:
                return 1.0
            stack.append((a, mid, depth + 1))
            stack.append((mid, b, depth + 1))
    return table[certified]


@njit
def _candidate(x, idx, cost):
    z = _normalize(x)
    if not len(z):
        return 1.0, 1.0, 1.0, False
    r = _rank(z, idx)
    if r * cost >= 1.0:
        return 1.0, r, 1.0, True
    gaussian = _profile(_quadratics(z - z[0]), len(z) // 2)
    if gaussian * cost >= 1.0:
        return 1.0, r, 1.0, True
    ar = max(gaussian, _bound(z, idx, cost))
    return max(r, ar), r, ar, True


@njit
def _window(x, idx, cost):
    best = np.ones(4)
    best[1] = -1
    for channel in range(x.shape[1]):
        p, r, ar, complete = _candidate(x[:, channel], idx, cost)
        if complete and (best[1] < 0 or p < best[0]):
            best[0], best[1], best[2], best[3] = p, channel, r, ar
    return best


@njit
def _grid(x, idx, cost):
    w = WIDTHS[idx]
    stride = w // 4
    m = 1 + (len(x) - 2 * w) // stride
    out = np.empty((m, 4))
    for j in range(m):
        i = j * stride
        out[j] = _window(x[i : i + 2 * w], idx, cost)
    return out


class InnovationMonitor(LocalMonitor):
    """Streaming E226. Inputs and outputs follow LocalMonitor.

    ar_p now includes the exchangeable-innovation safeguard. A value
    of 1 also denotes abstention, e.g. on inconclusive interval bounds.
    """

    def update(self, values, *, tick, flag=False):
        t = _count("tick", tick)
        if t != self._tick + 1 or t > self.horizon:
            raise ValueError("expected next tick within horizon")
        if not isinstance(flag, (bool, np.bool_)):
            raise TypeError("flag must be boolean")
        if (
            not isinstance(values, (tuple, list, np.ndarray))
            or (isinstance(values, np.ndarray) and values.ndim != 1)
            or len(values) != self.channels
            or np.ma.isMaskedArray(values)
        ):
            raise ValueError("one value per channel")
        row = []
        for v in values:
            if v is None:
                row.append(math.nan)
            elif isinstance(v, Real) and not isinstance(v, (bool, np.bool_)) and math.isfinite(v):
                row.append(float(v))
            else:
                raise ValueError("channel must be finite or None")
        observed = any(math.isfinite(v) for v in row)
        if flag and not observed:
            raise ValueError("flag on empty observation")
        tests = []
        if t >= 32 and t % 4 == 0:
            due = [(i, w, cost) for i, (w, cost) in enumerate(self._plan) if t >= 2 * w and t % (w // 4) == 0]
            rows = [*self._rows, row]
            arr = np.asarray(rows[-2 * due[-1][1] :], dtype=np.float64)
            for i, w, cost in due:
                tests.append((w, cost, _window(arr[-2 * w :], i, cost)))
        result = self._policy.step(t, bool(flag), tests, observed)
        self._rows.append(row)
        self._tick = t
        return result


@njit
def _simulate(x, k, costs, cuts, robust):
    out = np.zeros((len(x), x.shape[1] // 32), dtype=np.int64)
    for i in range(len(x)):
        last = count = 0
        for t in range(32, x.shape[1] + 1, 4):
            for j in range(len(costs)):
                w = WIDTHS[j]
                if t - 2 * w < last:
                    break
                if t % (w // 4):
                    continue
                z = _normalize(x[i, t - 2 * w : t])
                if not len(z):
                    continue
                forms = _quadratics(z - z[0])
                lft, rgt, within, between = forms
                u = within[0] + within[1] + within[2]
                b = between[0] + between[1] + between[2]
                if u > cuts[j, 0] * (u + b) and min(lft[0], rgt[0]) > cuts[j, 1] * (lft[0] + rgt[0]):
                    continue
                p = _profile(forms, w)
                if p * costs[j] * k > 0.0500000001:
                    continue
                p = max(p, _rank(z, j))
                if robust and p * costs[j] * k <= 0.0500000001:
                    p = max(p, _bound(z, j, costs[j]))
                if math.nextafter(math.nextafter(p * costs[j], 1.0) * k, 1.0) <= 0.05:
                    last = t
                    out[i, count] = t
                    count += 1
                    break
    return out


def _times(x2d, k, robust):
    plan = _schedule(x2d.shape[1], 1)
    cuts = np.empty((len(plan), 2))
    for j, (w, cost) in enumerate(plan):
        bound = 0.05 / (cost * k)
        a = (w - 2) // 2
        cuts[j] = (bound / 2) ** (1 / (w - 2)) + 1e-8, betaincinv(a, a, bound / 4) + 1e-8
    return _simulate(x2d, k, np.asarray([c for w, c in plan]), cuts, robust)
