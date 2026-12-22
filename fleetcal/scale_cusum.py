"""One-sided scale evidence for CUSUM. The null is calibrated over full paths."""

from __future__ import annotations

import math
from bisect import bisect_left
from dataclasses import dataclass
from fractions import Fraction
from numbers import Real

import numba as nb
import numpy as np

from fleetcal.panel import _positive


@nb.njit
def _components(x, center, phi, alpha, beta):
    # Conditional variance under a baseline theta is A + D * theta.
    out = np.empty((len(x), 3))
    ar = math.sqrt(1 - phi * phi)
    omega = 1.0 - alpha - beta
    a, d, prev = 0.0, 1.0, np.nan
    for i, raw in enumerate(x):
        y = raw - center
        if np.isnan(y):
            out[i, 0] = np.nan
            out[i, 1] = a
            out[i, 2] = d
            a = (alpha + beta) * a
            d = omega + (alpha + beta) * d
        else:
            e = y if np.isnan(prev) else (y - phi * prev) / ar
            out[i, 0] = e * e
            out[i, 1] = a
            out[i, 2] = d
            a = alpha * e * e + beta * a
            d = omega + beta * d
        prev = y
    return out


@nb.njit
def _estimate(reference, phi, alpha, beta):
    obs = reference[np.isfinite(reference)]
    if obs.size < 256 or np.min(obs) == np.max(obs):
        raise ValueError("need at least 256 observations with positive spread")
    center = obs.mean()
    c = _components(reference, center, phi, alpha, beta)
    valid = c[np.isfinite(c[:, 0])]
    lo = 0.0
    hi = 16.0 * np.mean((obs - center) ** 2)
    if not math.isfinite(hi) or hi <= 0:
        raise ValueError("invalid variance range")
    for _ in range(12):
        theta = (lo + hi) / 2
        score = 0.0
        for j in range(len(valid)):
            e, a, d = valid[j]
            v = a + d * theta
            score += d / v * (5 * e / (2 * v + e) - 1)
        if score > 0:
            lo = theta
        else:
            hi = theta
    return center, (lo + hi) / 2, c


@nb.njit
def _contribution(e, a, d, theta, scale):
    v0 = a + d * theta
    v1 = a + d * theta * scale**2
    return 0.5 * math.log(v0 / v1) + 2.5 * math.log((1 + e / (2 * v0)) / (1 + e / (2 * v1)))


@nb.njit
def _scale_path(components, theta, scale):
    current = 0.0
    total = 0.0
    count = 0
    out = np.empty(len(components))
    for i in range(len(out)):
        e, a, d = components[i]
        if np.isnan(e):
            out[i] = np.nan
        else:
            val = _contribution(e, a, d, theta, scale)
            total += val
            count += 1
            current = max(0.0, current + val)
            out[i] = current
    return out, total / count if count else -np.inf


def _vector(x):
    if np.ma.isMaskedArray(x):
        raise TypeError("explicitly convert unavailable measurements to NaN")
    raw = np.asarray(x)
    if raw.ndim != 1 or not raw.size or raw.dtype.kind not in "iuf":
        raise TypeError("supply a nonempty one-dimensional numeric series")
    x = raw.astype(float)
    if np.isinf(x).any():
        raise ValueError("infinite residual")
    return x


def _value(x):
    if isinstance(x, bool) or not isinstance(x, Real) or not math.isfinite(float(x)):
        raise ValueError("finite real number required")
    return float(x)


def _coefficients(phi, alpha, beta):
    p, a, b = map(_value, (phi, alpha, beta))
    if abs(p) >= 1 or a < 0 or b < 0 or a + b >= 1:
        raise ValueError("require stationary AR and nonnegative GARCH with alpha+beta < 1")
    return p, a, b


@dataclass(frozen=True)
class ScaleCUSUM:
    """Supply frozen coefficients. Each path begins a new period.

    Inputs are signed forecast residuals. Use NaN only for a measurement
    explicitly unavailable at a known calendar position. A missing log
    cannot be substituted with an empty trajectory.
    """

    phi: float
    alpha: float
    beta: float
    center: float
    variance: float
    scale: float = 1.5

    def __post_init__(self):
        _coefficients(self.phi, self.alpha, self.beta)
        for key in ("phi", "alpha", "beta", "center", "variance", "scale"):
            object.__setattr__(self, key, _value(getattr(self, key)))
        if self.variance <= 0 or self.scale <= 1 or not math.isfinite(self.variance * self.scale * self.scale):
            raise ValueError("positive variance and a finite scale increase required")

    @classmethod
    def fit(cls, reference, *, phi, alpha, beta, scale=1.5):
        """Estimate center and baseline variance on a disjoint reference path."""
        p, a, b = _coefficients(phi, alpha, beta)
        center, theta, _ = _estimate(_vector(reference), p, a, b)
        return cls(p, a, b, center, theta, scale)

    def path(self, residuals):
        """Return causal CUSUM scores. NaN holds state and never emits a score."""
        x = _vector(residuals)
        components = _components(x, self.center, self.phi, self.alpha, self.beta)
        if not np.isfinite(components[np.isfinite(x)]).all():
            raise ValueError("residual scale overflow")
        values, _ = _scale_path(components, self.variance, self.scale)
        if not np.isfinite(values[np.isfinite(x)]).all():
            raise ValueError("score overflow")
        return values


@dataclass(frozen=True)
class ScaleResult:
    tick: int | None
    tail: Fraction
    p_value: Fraction | None
    maximum: float | None


@dataclass(frozen=True, init=False)
class ScaleBank:
    """Maximum of each complete path. A recorded empty period uses -inf.

    The default rank has empirical status. Only opt in if the full test
    maximum is jointly exchangeable with these maxima under the null,
    including reference estimation, initialization, masks and horizon.
    """

    ordered: tuple[float, ...]
    horizon: int
    exchangeable: bool

    def __init__(self, maxima, *, horizon, exchangeable=False):
        if type(exchangeable) is not bool:
            raise TypeError("exchangeable must be boolean")
        if np.ma.isMaskedArray(maxima):
            raise TypeError("supply a complete unmasked bank of period maxima")
        raw = np.asarray(maxima)
        if raw.ndim != 1 or not raw.size or raw.dtype.kind not in "iuf":
            raise TypeError("supply one maximum per period in a numeric array")
        x = raw.astype(float)
        if np.isnan(x).any() or np.isposinf(x).any() or np.any(np.isfinite(x) & (x < 0)):
            raise ValueError("require nonnegative maxima or -inf for observed empty periods")
        object.__setattr__(self, "ordered", tuple(sorted(x.tolist())))
        object.__setattr__(self, "horizon", _positive(horizon, "horizon"))
        object.__setattr__(self, "exchangeable", exchangeable)

    def threshold(self, level: Fraction):
        """For strict crossing. Uses the experiment's fixed safety factor 3/5."""
        if not isinstance(level, Fraction) or not 0 < level < 1:
            raise ValueError("use an exact Fraction strictly between 0 and 1")
        index = math.floor(Fraction(3, 5) * level * (len(self.ordered) + 1))
        return self.ordered[-index] if index else math.inf

    def evaluate(self, scores, *, level: Fraction, prefix=False):
        """One first crossing. Use the same full bank for a prefix or at close."""
        cut = self.threshold(level)
        x = _vector(scores)
        if type(prefix) is not bool or len(x) > self.horizon or (not prefix and len(x) != self.horizon):
            raise ValueError("provide a complete path or mark a shorter prefix")
        if np.any(x < 0):
            raise ValueError("negative CUSUM")
        when = np.flatnonzero(x > cut)
        peak = float(np.nanmax(x)) if np.isfinite(x).any() else None
        n = len(self.ordered) + 1
        rank = n - (bisect_left(self.ordered, peak) if peak is not None else 0)
        tail = min(Fraction(1), Fraction(5 * rank, 3 * n))
        return ScaleResult(int(when[0] + 1) if when.size else None, tail, tail if self.exchangeable else None, peak)
