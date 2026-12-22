"""Research-only p-values on finite flag scores. Explicit assumptions in protocol.json."""

from bisect import bisect_left
from dataclasses import dataclass
from fractions import Fraction
from math import ceil, inf, nextafter
from numbers import Real

import numpy as np


def exact(value):
    """Treat binary floating-point inputs as their actual represented values."""
    if isinstance(value, (bool, np.bool_, np.timedelta64)) or not isinstance(value, Real):
        raise TypeError("use a finite scalar score")
    try:
        if isinstance(value, np.integer):
            return Fraction(int(value))
        return Fraction(*value.as_integer_ratio())
    except (ValueError, OverflowError, AttributeError) as exc:
        raise ValueError("use a finite scalar score") from exc


def upward(value):
    result = float(value)
    return nextafter(result, inf) if Fraction(result) < value else result


@dataclass(frozen=True)
class Evidence:
    rank: Fraction
    p: Fraction

    @property
    def extrapolated(self):
        return self.p < self.rank

    def as_dict(self):
        return {"rank": upward(self.rank), "p": upward(self.p), "extrapolated": self.extrapolated}


@dataclass(frozen=True, init=False)
class Bank:
    """One historical maximum per complete period. Only -inf encodes no flag."""

    size: int
    values: tuple[Fraction, ...]
    u: Fraction
    k: int
    total: Fraction
    width: Fraction | None
    mode: str
    barrier: Fraction

    def __init__(self, maxima, *, mode="rank", u=0, width=None):
        if mode not in ("rank", "point", "bins") or (width is not None) != (mode == "bins"):
            raise ValueError("choose rank, point or bins with a fixed positive width")
        if isinstance(maxima, np.ma.MaskedArray):
            raise TypeError("incomplete periods are not flagless")
        threshold = exact(u)
        step = None if width is None else exact(width)
        if step is not None and step <= 0:
            raise ValueError("bin width must be positive")
        n = 0
        values = []
        for raw in maxima:
            n += 1
            if isinstance(raw, (float, np.floating)) and raw == -inf:
                continue
            values.append(exact(raw))
        if not n:
            raise ValueError("at least one complete reference period is required")
        values.sort()
        upper = [s - threshold for s in values if s > threshold]
        if step is not None:
            upper = [ceil(x / step) * step for x in upper]
        for name, value in {
            "size": n,
            "values": tuple(values),
            "u": threshold,
            "k": len(upper),
            "total": sum(upper, Fraction()),
            "width": step,
            "mode": mode,
            "barrier": threshold + (upper[-1] if upper else 0),
        }.items():
            object.__setattr__(self, name, value)

    def evaluate(self, score):
        s = exact(score)
        rank = Fraction(1 + len(self.values) - bisect_left(self.values, s), self.size + 1)
        if self.mode == "rank" or not self.k or s <= self.barrier:
            return Evidence(rank, rank)
        lower = s - self.u
        if self.width is not None:
            lower = (ceil(lower / self.width) - 1) * self.width
        tail = Fraction(self.k + 1, self.size + 1) * (self.total / (self.total + lower)) ** self.k
        return Evidence(rank, min(rank, tail))

    def crossing_index(self, ordered, q):
        """First passing index in ascending unique finite query scores."""
        q = exact(q)
        if not 0 < q < 1:
            raise ValueError("q must be in (0, 1)")
        if q < Fraction(1, self.size + 1) and (not self.k or self.mode == "rank"):
            return len(ordered)
        low, high = 0, len(ordered)
        while low < high:
            mid = (low + high) // 2
            if self.evaluate(ordered[mid]).p <= q:
                high = mid
            else:
                low = mid + 1
        return low
