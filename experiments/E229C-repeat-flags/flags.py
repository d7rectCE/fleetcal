"""Exact output-only flag-count policies, kept separate. See protocol.json for assumptions."""

from fractions import Fraction
from math import comb
from numbers import Integral

import numpy as np


def _count(value):
    if isinstance(value, (bool, np.timedelta64)) or not isinstance(value, Integral) or value < 0:
        raise ValueError("use nonnegative integer flag counts from complete periods")
    return int(value)


def at_flag(counts, r, *, policy):
    """Marginal evidence for a period. Return at every flag, issue at most once."""
    if isinstance(counts, np.ma.MaskedArray):
        raise TypeError("masked periods must not be interpreted as empty")
    r = _count(r)
    old = tuple(_count(c) for c in counts)
    b = len(old)
    if not b or r == 0:
        raise ValueError("need a complete bank and a positive flag index")
    k = sum(c > 0 for c in old)
    if policy == "restart":
        return Fraction(comb(k + r, k), comb(b + r, b))
    if policy == "empty" and k == 0:
        return min(Fraction(1, b + 1), Fraction(b**b * r**r, (b + r) ** (b + r)))
    if policy in ("rank", "empty"):
        return Fraction(1 + sum(c >= r for c in old), b + 1)
    if policy == "poisson":
        n = sum(old) + r
        return 1 - Fraction(sum(comb(n, j) * b ** (n - j) for j in range(r)), (b + 1) ** n)
    raise ValueError("choose a single registered policy")
