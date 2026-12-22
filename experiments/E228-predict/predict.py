"""One-step candidate-specific sign prediction under a composite median null."""

import math

import numpy as np
from numba import njit

from fleetcal.innovations import _bound
from fleetcal.local import WIDTHS, _normalize, _profile, _quadratics, _rank, _schedule


def _tail():
    table = np.ones((len(WIDTHS), 2 * max(WIDTHS) + 1))
    for j, w in enumerate(WIDTHS):
        n = 2 * w - 2
        total = 0
        for k in range(n, -1, -1):
            total += math.comb(n, k)
            table[j, k] = math.nextafter(total / (1 << n), 1.0)
    return table


TAIL = _tail()
METHODS = ("mean", "median", "short", "dual", "median_dual", "short_dual")


@njit
def _forecasts(x):
    # All predictions precede their response. Row zero in each half
    # supplies context. Incrementally insert for the running median.
    w = len(x) // 2
    n = len(x) - 2
    values = np.empty((5, n))
    ordered = np.empty(w)
    for begin in (0, w):
        total = recent = 0.0
        for r in range(1, w):
            k = r - 1 if begin == 0 else w + r - 2
            t = begin + r
            previous = x[t - 1]
            total += previous
            recent += previous
            if r > 8:
                recent -= x[t - 9]
            pos = r - 1
            while pos > 0 and ordered[pos - 1] > previous:
                ordered[pos] = ordered[pos - 1]
                pos -= 1
            ordered[pos] = previous
            values[0, k] = total / r
            values[1, k] = (ordered[(r - 1) // 2] + ordered[r // 2]) * 0.5
            values[2, k] = recent / min(8, r)
            values[3, k] = x[t]
            values[4, k] = previous
    # Recenter the free intercept after computing all forecasts.
    center = values[3].mean()
    for i in range(4):
        values[i] -= center
    values[4] -= values[4].mean()
    return values


@njit
def _overlap(lo, hi):
    # Closed intervals: a start is processed before an equal end.
    starts = np.sort(lo)
    stops = np.sort(hi)
    j = most = 0
    for i in range(len(starts)):
        while stops[j] < starts[i]:
            j += 1
        most = max(most, i + 1 - j)
    return most


@njit
def _minimum(values, method, floor):
    n = values.shape[1]
    lo = np.empty(n)
    hi = np.empty(n)
    best = n
    for group in range(16):
        for direction in (1, -1):
            rho = direction * (2 * group + 1) / 32.0
            at_zero = 0
            for i in range(n):
                observed = values[3, i]
                forecast = values[method, i]
                prev = values[4, i]
                slack = abs(prev) / 32.0 + 1e-12
                lo[i] = min(forecast, observed) - rho * prev - slack
                hi[i] = max(forecast, observed) - rho * prev + slack
                at_zero += lo[i] > 0.0 or hi[i] < 0.0
            if at_zero < floor:
                return 0
            best = min(best, n - _overlap(lo, hi))
            if best < floor:
                return 0
    return best


@njit
def _issued(p, c, k):
    return math.nextafter(math.nextafter(p * c, 1.0) * k, 1.0) <= 0.05


@njit
def _scan(paths, costs, cuts, k):
    out = np.zeros((6, len(paths), paths.shape[1]), np.bool_)
    for q in range(len(paths)):
        last = np.zeros(6, np.int64)
        for t in range(32, paths.shape[1] + 1, 4):
            for j in range(len(costs)):
                w = WIDTHS[j]
                start = t - 2 * w
                if start < 0:
                    break
                if t % (w // 4) or np.min(last) > start:
                    continue
                x = _normalize(paths[q, start:t])
                cost = costs[j]
                once = False
                if np.min(last[3:]) <= start:
                    z = _profile(_quadratics(x - x[0]), w)
                    once = (
                        _issued(z, 2 * cost, k)
                        and _issued(_rank(x, j), 2 * cost, k)
                        and _issued(_bound(x, j, cost), 2 * cost, k)
                    )
                values = _forecasts(x)
                for m in range(3):
                    if last[m] > start and last[m + 3] > start:
                        continue
                    p = TAIL[j, _minimum(values, m, cuts[j])]
                    if last[m] <= start and _issued(p, cost, k):
                        last[m] = t
                        out[m, q, t - 1] = True
                    if last[m + 3] <= start and (once or _issued(p, 2 * cost, k)):
                        last[m + 3] = t
                        out[m + 3, q, t - 1] = True
    return out


def evaluate(paths, k=100):
    plan = _schedule(paths.shape[1], 1)
    costs = np.array([c for w, c in plan], int)
    cuts = np.array(
        [
            next((i for i in range(2 * w - 1) if TAIL[j, i] * c * k <= 0.050000001), 2 * w)
            for j, (w, c) in enumerate(plan)
        ],
        int,
    )
    out = _scan(paths, costs, cuts, k)
    return dict(zip(METHODS, out, strict=True))
