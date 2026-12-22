"""Numerical proposal only. The validator uses no part of this module."""

from fractions import Fraction as F
from itertools import combinations
from math import exp, fsum, log1p

from certificate import SCALES
from partition import partition
from record import guard
from validate import validate


def grid(study, targets):
    w = sorted({lam * targets[d][t].scale for d, entries in study.witness.items() for t, lam in entries.items()})
    lower = w[0] / 4
    top = 4 * w[-1]
    pool = set(w)
    while lower < top:
        pool.update(lower * F(i, 64) for i in range(64, 128))
        lower *= 2
    return sorted(pool)


def approximate(c, x):
    rate = float(x / c.scale)
    if rate * c.v >= 3 * c.d:
        return 1.0
    return exp(fsum(log1p(z * rate + (d * rate) ** 2 / 3) for z, d in c.terms) - c.v * rate**2 / 3)


def dual(f, g):
    lo, hi = 0.0, 1.0
    points = [(x - y, y) for x, y in zip(f, g, strict=True)]
    for _ in range(40):
        a = (lo + hi) / 2
        val, slope = max((a * s + y, s) for s, y in points)
        if slope > 0:
            hi = a
        else:
            lo = a
    return val, F(a).limit_denominator(10000)


def accepted(study, units, atoms):
    proposal = {"kind": "common", "units": units, "atoms": atoms}
    try:
        validate(study, proposal, units)
    except ArithmeticError:
        return None
    except ValueError as exc:
        if str(exc) != "forbidden or missed":
            raise
        return None
    return proposal


def find(study, units, start):
    """Float is only a proposer. Stop at the first rigorously validated answer."""
    guard(start)
    _, targets = study.curves(units)
    xs = grid(study, targets)
    maxima = {}
    for d, cs in targets.items():
        guard(start)
        maxima[d] = [max(approximate(c, x) for c in cs.values()) for x in xs]
    for i, x in enumerate(xs):
        if all(y[i] >= 2000 for y in maxima.values()):
            proposal = accepted(study, units, {str(x): "1"})
            if proposal:
                return proposal
    for d, e in combinations(maxima, 2):
        guard(start)
        val, a = dual(maxima[d], maxima[e])
        if val < 2000:
            proof = partition(targets, {d: str(a), e: str(1 - a)}, start)
            if proof:
                proposal = {"kind": "separation", "units": units, **proof}
                validate(study, proposal, units)
                return proposal

    # A sufficient construction: dedicate enough mass at one point per day
    # to cross on that day even if all other atoms contribute zero.
    allocation = {}
    for col in maxima.values():
        peak, x = max(zip(col, xs, strict=True))
        if peak < 2000:
            return {"units": units, "kind": "unknown"}
        share = F(int(2000 * 100 / peak) + 1, 100)
        allocation[x] = allocation.get(x, F(0)) + share
    remaining = 1 - sum(allocation.values())
    if remaining >= 0:
        if remaining:
            allocation[F(0)] = remaining
        candidate = accepted(study, units, {str(x): str(w) for x, w in sorted(allocation.items())})
        if candidate:
            return candidate
    return {"units": units, "kind": "unknown"}


def propose(study, start):
    results = {}
    for units in SCALES:
        try:
            results[units] = find(study, units, start)
        except TimeoutError:
            results[units] = {"units": units, "kind": "unknown"}
    return results
