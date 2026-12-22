"""Exact probability transfer for a predictable budget of relative transition errors.

Independent of the terminal rank computation. The endpoint law is common
to both measures before the first charged transition. No randomization is
required to apply the piecewise-linear map or its inverse.
"""

from bisect import bisect_left
from dataclasses import dataclass, field
from fractions import Fraction


def _probability(x):
    if type(x) not in (int, Fraction) or not 0 <= x <= 1:
        raise ValueError("use a rational probability in [0,1]")
    return Fraction(x)


@dataclass(frozen=True, slots=True)
class Interpolation:
    """Upper binomial tail above k plus gamma times the atom at k."""

    k: int
    gamma: Fraction
    value: Fraction


@dataclass(frozen=True, slots=True)
class BinomialTransfer:
    """G_{m,h} and its inverse, using exact integer cumulative weights.

    m bounds the number of possibly changed transitions on every path.
    h is a relative radius applying to the probabilities of BOTH symbols.
    Build once per (m,h). Queries need one binary search and a linear
    interpolation, including at the endpoints 0 and 1.
    """

    m: int
    h: Fraction
    _base: tuple[int, ...] = field(init=False, repr=False, compare=False)
    _tilted: tuple[int, ...] = field(init=False, repr=False, compare=False)

    def __post_init__(self):
        if type(self.m) is not int or self.m < 0:
            raise ValueError("m must be a nonnegative integer")
        h = _probability(self.h)
        if h == 1:
            raise ValueError("h must be strictly below one")
        object.__setattr__(self, "h", h)
        # Descending k. On each segment the likelihood ratio is constant.
        top = h.denominator + h.numerator
        bottom = h.denominator - h.numerator
        base = [0]
        tilted = [0]
        mass = 1
        weighted = top**self.m
        for k in range(self.m, -1, -1):
            base.append(base[-1] + mass)
            tilted.append(tilted[-1] + weighted)
            if k:
                mass, rem = divmod(mass * k, self.m - k + 1)
                weighted, extra = divmod(weighted * k * bottom, (self.m - k + 1) * top)
                if rem or extra:
                    raise ArithmeticError("nonintegral binomial mass")
        if base[-1] != 2**self.m or tilted[-1] != (2 * h.denominator) ** self.m:
            raise ArithmeticError("incomplete binomial law")
        object.__setattr__(self, "_base", tuple(base))
        object.__setattr__(self, "_tilted", tuple(tilted))

    def _map(self, p, source, target):
        p = _probability(p)
        numerator = p.numerator * source[-1]
        denominator = p.denominator
        ceiling = (numerator + denominator - 1) // denominator
        j = max(1, bisect_left(source, ceiling))
        left = source[j - 1]
        gamma = Fraction(numerator - left * denominator, (source[j] - left) * denominator)
        value = (target[j - 1] + gamma * (target[j] - target[j - 1])) / target[-1]
        return Interpolation(self.m - j + 1, gamma, value)

    def segment(self, p: Fraction) -> Interpolation:
        return self._map(p, self._base, self._tilted)

    def forward(self, p: Fraction) -> Fraction:
        """Upper bound on a perturbed event, or an adjusted p-value."""
        return self.segment(p).value

    def inverse(self, q: Fraction) -> Fraction:
        """Largest original p admitted by G(p) <= q, including equality."""
        return self._map(q, self._tilted, self._base).value
