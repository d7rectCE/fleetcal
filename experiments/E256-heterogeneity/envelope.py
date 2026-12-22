"""Bounds for predictable changes to the other histories. The target rule is unmodified."""

import itertools
import math

import numpy as np
from reference import EPS, TAIL, bank
from scipy.special import expit, logit
from scipy.stats import binom

SETTINGS = [(i / 40, 0) for i in range(11)] + [(c, b) for c in (0.0, 0.05) for b in (1, 2, 4, 6, 8, 12, 16)]
ZONES = bank.zone()
T = 99 * 719


def ends(c, r):
    d = c * bank.SD / (bank.P * (1 - bank.P))
    if r.ndim == 2:
        d = d[:, None]
    return expit(logit(r) - d), expit(logit(r) + d)


def clipped(m, probs, zone, shift):
    pmf = binom.pmf(zone[None, :] - shift, m, probs[:, None])
    pmf[:, 0] = binom.cdf(zone[0] - shift, m, probs)
    np.testing.assert_allclose(pmf.sum(axis=1), binom.cdf(zone[-1] - shift, m, probs), rtol=1e-10, atol=1e-12)
    return pmf


def weights(grid, shift):
    p, q = [clipped(m, prob, zone, shift) for m, prob, zone in zip(bank.M, grid, ZONES, strict=True)]
    # For each first-row count use the CDF of the second through each bin.
    cdf = np.column_stack((np.zeros(len(q)), q.cumsum(axis=1)))
    out = []
    previous = np.zeros(len(ZONES[0]), np.int64)
    for k in bank.LABELS:
        ind = (bank.K <= k).sum(axis=1)
        out.append(p @ (cdf[:, ind] - cdf[:, previous]).T)
        previous = ind
    out = np.stack(out)
    np.testing.assert_allclose(out.sum(axis=0), np.outer(p.sum(axis=1), q.sum(axis=1)), atol=1e-10)
    assert np.min(out) >= 0
    return out


def shortage(lo, hi, b):
    # Exponential supermartingale of all next bits minus previous bits.
    answer = []
    for t, p, left, right in ((-0.08, lo, 0, bank.M[1]), (0.08, hi, T - bank.M[0], T)):
        a0, a1 = np.log1p(p * np.expm1(t)) - np.array([0, t])
        exponent = (99 + 2 * b) * abs(t) + max((T - k) * a0 + k * a1 for k in (left, right))
        answer.append(min(1.0, math.exp(exponent)))
    return answer


def outside(c, b):
    left = ends(c, bank.LOW)[1]
    right = ends(c, bank.HIGH)[0]
    terms = []
    for m, zone, p, q in zip(bank.M, ZONES, left, right, strict=True):
        terms += [float(binom.sf(zone[0] - b - 1, m, p)), float(binom.cdf(zone[-1] + b, m, q))]
    return terms


def factor(base, shifted, m):
    def maximum(x):
        v = np.clip(0.5, x[:-1], x[1:])
        return v * (1 - v)

    return np.exp((1439 * maximum(base) + m * maximum(shifted)) * np.diff(logit(base)) ** 2 / 8)


def certify(fine, freq, n, c, b):
    lo, hi = ends(c, bank.P)
    shifted = ends(c, bank.FINE)[0]
    mix = weights(shifted, -b)
    nodes = (fine * mix).sum(axis=0) + EPS
    cell = np.maximum.reduce([nodes[i : i + 128, j : j + 128] for i, j in itertools.product(range(2), repeat=2)])
    cost = np.outer(*[factor(x, y, m) for x, y, m in zip(bank.FINE, shifted, bank.M, strict=True)])
    inner = float(np.max(cell * cost) + EPS)
    outer = outside(c, b)
    level = 100 * max(inner, max(outer) + EPS)
    right = weights(hi[:, None], b)[:, 0, 0]
    success = float(freq @ right)
    denied = [float(binom.cdf(z[0] + b - 1, m, p)) for z, m, p in zip(ZONES, bank.M, lo, strict=True)]
    short = shortage(lo, hi, b)
    early = float(nodes[64, 64])
    radius = math.sqrt(math.log(1 / TAIL) / (2 * n)) + EPS
    power = max(0.0, success - radius - sum(short) - sum(denied) - early - EPS)
    return {
        "c": c,
        "B": b,
        "lo_A": lo.tolist(),
        "hi_A": hi.tolist(),
        "inner": inner,
        "outer": outer,
        "EV_high": level,
        "success_upper_bank": success,
        "radius": radius,
        "low_gate": denied,
        "shortage": short,
        "early": early,
        "power_low": power,
        "passed": level <= 0.05 and power >= 0.8,
    }


def all_ones():
    return float(binom.cdf(ZONES[1][-1] - 719, bank.M[1] - 719, bank.P[1]) + EPS)
