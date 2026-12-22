"""Online evidence for a new local change, separately from model-regret tests.

Under the local null for a planned complete channel-window either (i) values
are exchangeable, or (ii) given the first value, subsequent values follow a
constant-intercept AR(1) with iid nondegenerate Gaussian innovations and
|rho| <= 1. This is not a test of generic stationarity, harm, or causality.
The design, including preprocessing, must be fixed in advance. Missing
windows abstain; the null must apply before selective omission of windows
(or conditional on the design/mask). Never remove gaps from the time grid.

The maximum of the two p-values is valid for this union. Weight all
scheduled tests, not just flags. Each release consumes its support. Thus a
false rejection costs a distinct planned true test; summing its marginal
probability gives E[V] <= .05 per plan even with dependent addresses.
No guarantee conditional on a detector flag. One-based start, split (first
tick on the right), end. Channel index is zero-based. See E225 protocol.
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass
from numbers import Real

import numpy as np
from numba import njit
from scipy.special import betaincinv

from fleetcal.risk import _count

WIDTHS = (16, 32, 64, 128, 256, 512)
_MIN = math.nextafter(0.0, 1.0)


def _tails(w):
    # Reflection at +/- d. Count all 2w-step bridges whose maximum
    # absolute displacement reaches d, including equality, in integers.
    total = math.comb(2 * w, w)
    table = np.ones(w + 1)
    for d in range(1, w + 1):
        hits = 2 * sum((-1) ** (j + 1) * math.comb(2 * w, w - j * d) for j in range(1, w // d + 1))
        table[d] = min(1.0, math.nextafter(hits / total, 1.0))
    return table


_KS = np.ones((len(WIDTHS), max(WIDTHS) + 1))
for _i, _w in enumerate(WIDTHS):
    _KS[_i, : _w + 1] = _tails(_w)


@njit
def _distance(x, order, w):
    s = best = 0
    for i, j in enumerate(order):
        s += 1 if j < w else -1
        # The path after each tie group is a subset of the steps of
        # every continuous refinement, including a uniform random one.
        if i == 2 * w - 1 or x[j] != x[order[i + 1]]:
            best = max(best, abs(s))
    return best


@njit
def _rank(x, index):
    w = len(x) // 2
    order = np.argsort(x)
    median = 0.5 * x[order[w - 1]] + 0.5 * x[order[w]]
    dev = np.abs(x - median)
    location = _distance(x, order, w)
    scale = _distance(dev, np.argsort(dev), w)
    return min(1.0, 2 * _KS[index, max(location, scale)])


@njit
def _sse(x, lo, hi):
    # Coefficients of sum_i ((x_i - mean) - rho*(x_{i-1} - lag_mean))^2.
    n = hi - lo
    y = lag = 0.0
    for i in range(lo, hi):
        y += x[i]
        lag += x[i - 1]
    y /= n
    lag /= n
    a = b = c = 0.0
    for i in range(lo, hi):
        u, v = x[i] - y, x[i - 1] - lag
        a += u * u
        b -= 2 * u * v
        c += v * v
    return (a, b, c), y, lag


@njit
def _quadratics(x):
    w = len(x) // 2
    left, y1, lag1 = _sse(x, 1, w)
    right, y2, lag2 = _sse(x, w + 1, 2 * w)
    within = (left[0] + right[0], left[1] + right[1], left[2] + right[2])
    # Decompose between-group SS into L vs R, then L+R vs pulse.
    n = w - 1
    u, v = y1 - y2, lag1 - lag2
    r, s = x[w] - (y1 + y2) / 2, x[w - 1] - (lag1 + lag2) / 2
    k = 2 * n / (2 * n + 1)
    between = (n / 2 * u * u + k * r * r, -n * u * v - 2 * k * r * s, n / 2 * v * v + k * s * s)
    return left, right, within, between


@njit
def _fraction_lower(a, b):
    # Lower enclosure for min_{|rho|<=1} A/(A+B).
    # At trial q check (1-q) A - q B > 0 on the whole interval,
    # including a possible interior minimum. Never just sample a rho grid.
    tol = 1e-11 * (a[0] + a[2] + b[0] + b[2])
    low, high = 0.0, 1.0
    for _ in range(40):
        q = (low + high) / 2
        u = a[0] - q * (a[0] + b[0])
        v = a[1] - q * (a[1] + b[1])
        z = a[2] - q * (a[2] + b[2])
        minimum = u - v * v / (4 * z) if abs(v) < 2 * z else (u + z) - abs(v)
        if minimum > tol:
            low = q
        else:
            high = q
    return low


@njit
def _beta_tail(x, a):
    # 2*I_x(a,a) as twice a Bin(2a-1,x) upper tail. a is integral.
    if x >= 0.5:
        return 1.0
    if x <= 0.0:
        return _MIN
    n = 2 * a - 1
    first = math.lgamma(n + 1) - math.lgamma(a + 1) - math.lgamma(a)
    term = math.exp(first + a * math.log(x) + (a - 1) * math.log1p(-x))
    total = term
    for j in range(a + 1, n + 1):
        term *= (n - j + 1) * x / (j * (1 - x))
        total += term
        if term <= total * 1e-17:
            break
    return min(1.0, max(1e-300, (2 + 1e-11) * total))


@njit
def _profile(forms, w):
    lft, rgt, within, between = forms
    # For the true rho the residuals are iid Gaussian. Splitting off
    # the pulse costs one extra df in the location F test. The two
    # residual variances each have w-2 degrees of freedom.
    p_mean = (1 - _fraction_lower(between, within)) ** (w - 2)
    lo = max(_fraction_lower(lft, rgt), _fraction_lower(rgt, lft))
    p_scale = _beta_tail(1 - lo, (w - 2) // 2)
    return min(1.0, max(1e-300, (2 + 1e-11) * min(p_mean, p_scale)))


@njit
def _normalize(raw):
    # Affine changes leave both tests invariant. Avoid overflow in
    # differences and sums of squares; no dependence on future extrema.
    largest = 0.0
    for v in raw:
        if not math.isfinite(v):
            return np.empty(0)
        largest = max(largest, abs(v))
    if largest == 0:
        return np.zeros(len(raw))
    shift = math.frexp(largest)[1]
    x = np.empty(len(raw))
    for i in range(len(x)):
        x[i] = math.ldexp(raw[i], -shift)
    return x


@njit
def _window(x, idx):
    # Columns: p per rule, winning channel, rank p, AR p. One
    # minimization per rule. Never mix components of different channels.
    best = np.ones((3, 4))
    best[:, 1] = -1
    for channel in range(x.shape[1]):
        z = _normalize(x[:, channel])
        if not len(z):
            continue
        r = _rank(z, idx)
        ar = _profile(_quadratics(z - z[0]), len(z) // 2)
        for rule, p in enumerate((max(r, ar), r, ar)):
            if best[rule, 1] < 0 or p < best[rule, 0]:
                best[rule, 0] = p
                best[rule, 1] = channel
                best[rule, 2] = r
                best[rule, 3] = ar
    return best


@njit
def _grid(x, idx):
    w = WIDTHS[idx]
    stride = w // 4
    m = 1 + (len(x) - 2 * w) // stride
    out = np.empty((m, 3, 4))
    for j in range(m):
        i = j * stride
        out[j] = _window(x[i : i + 2 * w], idx)
    return out


def _schedule(horizon, channels):
    widths = [w for w in WIDTHS if 2 * w <= horizon]
    return [(w, channels * len(widths) * (1 + (horizon - 2 * w) // (w // 4))) for w in widths]


@dataclass(frozen=True, slots=True)
class LocalReading:
    tick: int
    flag: bool
    eligible: bool
    p_value: float
    fleet_p_value: float
    alert: bool
    releases: int
    start: int | None
    split: int | None
    end: int | None
    channel: int | None
    width: int | None
    rank_p: float | None
    ar_p: float | None


class _Policy:
    def __init__(self, k, mode, followup):
        self.k, self.mode, self.followup = k, mode, followup
        self.last = self.count = self.seen = 0
        self.flag_at = None
        self.pending = deque()

    def step(self, t, flag, tests, observed=True):
        if observed:
            self.seen += 1
        if flag:
            self.flag_at = self.seen
        allowed = self.mode == "standalone" or (self.flag_at is not None and self.seen - self.flag_at <= self.followup)
        keep = 24 if self.mode == "flags" else 0
        while self.pending and self.pending[0][1] < t - keep:
            self.pending.popleft()
        for w, cost, result in tests:
            if t - 2 * w >= self.last and result[1] >= 0:
                p = min(1.0, math.nextafter(float(result[0]) * cost, 1.0))
                self.pending.append((p, t, w, int(result[1]), float(result[2]), float(result[3])))
        p, adjusted = 1.0, 1.0
        start = split = end = w = channel = rank = ar = None
        if self.pending:
            p, end, w, channel, rank, ar = min(self.pending, key=lambda a: (a[0], a[2], a[3], -a[1]))
            start, split = end - 2 * w + 1, end - w + 1
            adjusted = min(1.0, math.nextafter(p * self.k, 1.0))
        eligible = bool(allowed and observed and self.pending)
        alert = eligible and adjusted <= 0.05
        if alert:
            self.last = t
            self.count += 1
            self.pending.clear()
            self.flag_at = None
        return LocalReading(t, flag, eligible, p, adjusted, alert, self.count, start, split, end, channel, w, rank, ar)


class LocalMonitor:
    """One address within a declared fleet. Never restart within the plan.

    Send all consecutive ticks, using None for missing channel values.
    In flags mode, a flag permits a decision on evidence completed <=24
    ticks ago, then for followup additional observed ticks. A release
    consumes that flag. p_value already pays for all scheduled looks,
    widths and channels. fleet_p_value also pays for the other addresses.
    rank_p and ar_p are unadjusted diagnostics for the winning window.
    """

    def __init__(self, *, horizon=720, channels=1, fleet_size=1, mode="standalone", followup=0):
        self.horizon = _count("horizon", horizon)
        self.channels = _count("channels", channels)
        self.fleet_size = _count("fleet_size", fleet_size)
        self.followup = _count("followup", followup, 0)
        if mode not in ("standalone", "flags") or (mode == "standalone" and self.followup):
            raise ValueError("use flags mode for followup")
        if max(self.horizon, self.channels, self.fleet_size, self.followup) > 2**53 - 1:
            raise ValueError("plan dimensions out of range")
        self._plan = _schedule(self.horizon, self.channels)
        self._policy = _Policy(self.fleet_size, mode, self.followup)
        self._tick = 0
        self._rows = deque(maxlen=2 * max(WIDTHS) - 1)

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
                tests.append((w, cost, _window(arr[-2 * w :], i)[0]))
        result = self._policy.step(t, bool(flag), tests, observed)
        self._rows.append(row)
        self._tick = t
        return result


@njit
def _simulate(x, costs, cuts):
    """Single-channel joint null replay with a cheap necessary condition."""
    out = np.zeros(len(x), dtype=np.int64)
    for i in range(len(x)):
        last = 0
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
                # If mean test cannot reject at rho=1 and scale test
                # cannot reject at rho=0, we can skip both suprema.
                lft, rgt, within, between = forms
                u = within[0] + within[1] + within[2]
                b = between[0] + between[1] + between[2]
                if u > cuts[j, 0] * (u + b) and min(lft[0], rgt[0]) > cuts[j, 1] * (lft[0] + rgt[0]):
                    continue
                if _profile(forms, w) <= cuts[j, 2] and _rank(z, j) <= cuts[j, 2]:
                    last = t
                    out[i] += 1
                    break
    return out


def _count_batch(x2d, k):
    plan = _schedule(x2d.shape[1], 1)
    cuts = np.empty((len(plan), 3))
    for j, (w, cost) in enumerate(plan):
        bound = 0.05 / (cost * k)

        # Match both upward roundings of the online policy at the boundary.
        def allowed(p, cost=cost):
            return math.nextafter(math.nextafter(p * cost, 1.0) * k, 1.0) <= 0.05

        while not allowed(bound):
            bound = math.nextafter(bound, 0.0)
        while allowed(math.nextafter(bound, 1.0)):
            bound = math.nextafter(bound, 1.0)
        a = (w - 2) // 2
        cuts[j] = (bound / 2) ** (1 / (w - 2)) + 1e-8, betaincinv(a, a, bound / 4) + 1e-8, bound
    return _simulate(x2d, np.asarray([c for w, c in plan]), cuts)
