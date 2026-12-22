"""E230. Simulate only period maxima and integrate the next period given the history."""

import json
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from math import ceil, comb, exp, expm1, fsum, log
from pathlib import Path

import numpy as np
from scipy.special import expit, gammainc, gammaincinv

HERE = Path(__file__).resolve().parent
PROTOCOL = json.loads((HERE / "protocol.json").read_text(encoding="utf-8"))
GRID = PROTOCOL["grid"]
Q = Fraction(GRID["q"])
DELTA = GRID["delta"]
EPS = 1 / 64
WEIGHTS = ((1, 0.98), (30, 0.02))


def require(ok, message):
    if not ok:
        raise ValueError(message)


@cache
def factors(b, guard):
    """Minimum L/T to pass at q < 1/(B+1), index zero is never eligible."""
    require(0 < b and Q * (b + 1) < 1, "short banks only")
    coefficients = [0.0]
    for k in range(1, b + 1):
        c = expm1(log((k + 1) / ((b + 1) * float(Q))) / k)
        if guard:
            c = max(c, log(1 / float(Q)) / gammaincinv(k, DELTA))
        coefficients.append(c)
    return np.array(coefficients)


def point_p(bank, s, binned, guard):
    """Independent linear oracle on finite queries. Use rational values for E229."""
    require(np.isfinite(s) and s > 0, "positive finite queries only")
    old = [Fraction(x) for x in bank if x != -np.inf]
    require(all(x > 0 for x in old), "invalid reference score")
    x = Fraction(s)
    k, n = len(old), len(bank) + 1
    rank = Fraction(1 + sum(y >= x for y in old), n)
    endpoints = [ceil(y) if binned else y for y in old]
    if not k or x <= max(endpoints):
        return rank, rank
    total = sum(endpoints, Fraction())
    lower = ceil(x) - 1 if binned else x
    p = Fraction(k + 1, n) * (total / (total + lower)) ** k
    if guard:
        p = max(p, exp(-gammaincinv(k, DELTA) * float(lower / total)))
    return rank, min(rank, p)


@dataclass
class Draw:
    """Positive maxima packed by bank. Empty periods are implicit in B-k."""

    b: int
    g: int
    counts: np.ndarray
    raw: np.ndarray
    query: np.ndarray

    def unpack(self, i):
        end = self.counts[: i + 1].sum()
        values = np.repeat(self.raw[end - self.counts[i] : end], self.g).tolist()
        return values + [-np.inf] * (self.b - len(values))

    def stats(self, binned):
        values = np.ceil(self.raw) if binned else self.raw
        present = self.counts > 0
        starts = np.cumsum(self.counts)[present] - self.counts[present]
        totals = np.zeros(len(self.counts))
        peaks = np.zeros_like(totals)
        if len(starts):
            totals[present] = np.add.reduceat(values, starts) * self.g
            peaks[present] = np.maximum.reduceat(values, starts)
        return self.counts * self.g, totals, peaks


def scale(rng, n):
    return np.where(rng.random(n) < 0.02, 30.0, 1.0)


def draw(rng, n, b, pi, model):
    """Sample counts then iid positive marks. Online order is ancillary for a maximum."""
    require(model in GRID["models"] and 0 <= pi <= 1, "unknown model or flag rate")
    g = 6 if model == "clusters6" else 1
    require(b % g == 0, "incomplete group")
    counts = rng.binomial(b // g, pi, n)
    size = int(counts.sum())
    active = rng.random(n) < pi
    if model == "geometric":
        raw = rng.geometric(0.3, size).astype(float)
        query = rng.geometric(0.3, n).astype(float)
    else:
        raw = rng.standard_exponential(size)
        query = rng.standard_exponential(n)
        if model == "weibull":
            raw **= 2 / 3
            query **= 2 / 3
        elif model == "quantized":
            raw = np.floor(raw) + EPS
            query = np.floor(query) + EPS
        elif model == "iid_mix":
            raw *= scale(rng, size)
            query *= scale(rng, n)
        elif model in ("shared_all", "bank_switch"):
            environment = scale(rng, n)
            raw *= np.repeat(environment, counts)
            query *= environment if model == "shared_all" else scale(rng, n)
    query[~active] = -np.inf
    return Draw(b, g, counts, raw, query)


def modes(model):
    if model == "quantized":
        return ("bins", "point")
    return ("bins",) if model == "geometric" else ("point",)


def lattice_edge(b, k, total, peak, minimum, binned, guard):
    """Minimum passing index m (score m+1 for geometric, m+1/64 for quantized)."""
    shift = 0 if binned else EPS
    z = minimum - shift
    index = np.ceil(z)
    # Resolve roundoff near integer cutoffs by the exact rational tail comparison.
    near = (k > 0) & (np.abs(z - np.rint(z)) <= 1e-10)
    for i in np.flatnonzero(near):
        m, count = round(z[i]), int(k[i])
        t = Fraction(total[i])
        u = Fraction(m) + Fraction(shift)
        passed = Fraction(count + 1, b + 1) * (t / (t + u)) ** count <= Q
        if guard:
            passed &= gammaincinv(count, DELTA) * float(u / t) >= log(1 / float(Q))
        index[i] = m if passed else m + 1
    # Strict record against the largest historical bin (or largest observed point).
    return np.maximum(index, np.ceil(peak))


def evaluate(sample, stats, model, pi, mode, guard):
    """Return one observed crossing and the true conditional risk for every bank."""
    k, total, peak = stats
    c = factors(sample.b, guard)[k]
    minimum = c * total
    if model in ("geometric", "quantized"):
        edge = lattice_edge(sample.b, k, total, peak, minimum, mode == "bins", guard)
        new_index = sample.query - 1 if model == "geometric" else np.floor(sample.query)
        crossed = new_index >= edge
        survival = 0.7**edge if model == "geometric" else np.exp(-edge)
    else:
        edge = np.maximum(minimum, peak)
        crossed = (sample.query > peak) & (sample.query >= minimum)
        if model == "weibull":
            survival = np.exp(-(edge**1.5))
        elif model in ("shared_all", "bank_switch", "iid_mix"):
            weight = 0.02
            if model == "shared_all":
                weight = expit(log(0.02 / 0.98) - k * log(30) + total * (29 / 30))
            survival = (1 - weight) * np.exp(-edge) + weight * np.exp(-edge / 30)
        else:
            survival = np.exp(-edge)
    return crossed & (k > 0), np.where(k > 0, pi * survival, 0.0), edge


def integral(m, a, r):
    """Exact exponential integral, evaluated in floating point. See protocol."""
    return fsum(
        (-1) ** j * comb(m, j) * r / (r + j) * ((1 - j * a) / (1 + r * a)) ** m for j in range(m + 1) if j * a < 1
    )


def bad_fraction(m, a, pi):
    """P(max X_i < x and sum X_i < x/a), where x=log(pi/q)."""
    if pi <= float(Q):
        return 0.0
    x = log(pi / float(Q))
    return fsum((-1) ** j * comb(m, j) * exp(-j * x) * gammainc(m, x / a - j * x) for j in range(m + 1) if j * a < 1)


@cache
def analytic(b, pi, model, guard):
    if model not in ("exp", "shared_all", "bank_switch", "clusters6"):
        return None
    g = 6 if model == "clusters6" else 1
    n = b // g
    ratios = [(1, 1)]
    if model == "bank_switch":
        ratios = [(s / t, p * u) for s, p in WEIGHTS for t, u in WEIGHTS]
    marginal, bad = [], []
    for m in range(1, n + 1):
        weight = comb(n, m) * pi**m * (1 - pi) ** (n - m)
        a = g * factors(b, guard)[m * g]
        marginal.append(weight * pi * fsum(w * integral(m, a, r) for r, w in ratios))
        if model in ("exp", "clusters6"):
            bad.append(weight * bad_fraction(m, a, pi))
    return {"marginal": fsum(marginal), "bad_banks": fsum(bad) if bad else None}
