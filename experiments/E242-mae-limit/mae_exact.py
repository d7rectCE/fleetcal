"""E242 exact comparisons. The envelope is not a test and gets no release state."""

from dataclasses import dataclass
from fractions import Fraction as F
from math import isqrt

RHO = 45
INVERSE_Q = 2000
SCALE = 10**24
MODES = ("flags", "standalone")


def require(ok, why):
    if not ok:
        raise ValueError(why)


def taylor(x, n):
    """Integer pair for T_n(a/b) on denominator n! b^n."""
    a, b = x.numerator, x.denominator
    total = den = term = 1
    for j in range(1, n + 1):
        term *= a
        den *= b * j
        total = total * b * j + term
    return total, den


def exp_bound(x):
    """Return exp(x)>=2000 and a certificate order (-1 denotes the cutoff x>=8).

    For x=a/b, T_n has numerator total and denominator den=n! b^n.
    The remainder times den is at most
    a^(n+1)*(n+2)/((n+1)*((n+2)*b-a)) if x<n+2.
    An unresolved comparison stops all processing, never excludes a tick.
    """
    require(x >= 0, "negative exponent")
    if x >= 8:
        return True, -1
    a, b = x.numerator, x.denominator
    total = den = term = 1
    for n in range(1025):
        distance = INVERSE_Q * den - total
        if distance <= 0:
            return True, n
        term *= a
        margin = (n + 2) * b - a
        if margin > 0 and term * (n + 2) < distance * (n + 1) * margin:
            return False, n
        den *= b * (n + 1)
        total = total * b * (n + 1) + term
    raise ArithmeticError("unresolved exponential comparison")


_num, _den = taylor(F(8), 48)
require(_num > INVERSE_Q * _den, "invalid cut at eight")


def exponent(total_z, total_g2):
    if total_g2 == 0 or total_z <= 0:
        return F()
    return F(total_z * total_z, 2 * total_g2)


def probability_squared(s, v):
    """The rational pair p² (not reduced) is used for exact comparisons and minima."""
    if s <= 0:
        return 1, 1
    rv = RHO + v
    x = F(s * s, 2 * rv)
    value, den = taylor(x, 48)
    numerator = rv.numerator * den**2
    denominator = RHO * rv.denominator * (2 * value - den) ** 2
    return (numerator, denominator) if numerator < denominator else (1, 1)


def crossing(pair):
    num, den = pair
    return num * INVERSE_Q**2 <= den


def smaller(pair, other):
    return pair[0] * other[1] < pair[1] * other[0]


def upper_p(pair):
    num, den = pair
    require(0 < num <= den, "probability range")
    exact = SCALE**2 * num
    k = 1 + isqrt((exact - 1) // den)
    require((k - 1) ** 2 * den < exact <= k * k * den, "upper rounding")
    return "1" if k == SCALE else f"0.{k:024d}"


@dataclass
class Prefix:
    """Only the fixed rule needs u. Capture it before observing the fact."""

    total_z: F = F()
    total_g2: F = F()
    different: int = 0
    u: F | None = None
    sigma: int | None = None
    tick: int = 0

    def add(self, a, b, y):
        self.tick += 1
        g = abs(a - b)
        if g:
            self.different += 1
            if self.u is None:
                self.u = g
                self.sigma = self.tick
        z = abs(a - y) - abs(b - y)
        require(abs(z) <= g, "triangle inequality")
        self.total_z += z
        self.total_g2 += g * g
        return z, g

    def fixed(self):
        if self.u is None:
            return (1, 1)
        return probability_squared(self.total_z / self.u, self.total_g2 / self.u**2)


def envelope(events):
    """First pass on the whole path, with no transfer of the maximizing lambda."""
    state = Prefix()
    out = []
    for e in events:
        z, g = state.add(e["a"], e["b"], e["y"])
        require(e["tick"] == state.tick and z == e["z"], "order or Z mismatch")
        x = exponent(state.total_z, state.total_g2)
        possible, order = exp_bound(x)
        out.append(
            {
                "tick": state.tick,
                "Z": str(z),
                "g": str(g),
                "sum_Z": str(state.total_z),
                "sum_g2": str(state.total_g2),
                "exponent": str(x),
                "possible": possible,
                "order": order,
                "flags": e["flags"],
                "start": e["start"],
                "published": e["published"],
                "reveal": e["reveal"],
            }
        )
    return out


def fixed(events, out):
    """Second pass on the same prefix. A crossing after the first issue is logged only."""
    first = dict.fromkeys(MODES)
    state = Prefix()
    squares = []
    for event, item in zip(events, out, strict=True):
        state.add(event["a"], event["b"], event["y"])
        require(str(state.total_z) == item["sum_Z"] and str(state.total_g2) == item["sum_g2"], "prefix mismatch")
        pair = state.fixed()
        squares.append(pair)
        reached = crossing(pair)
        require(not reached or item["possible"], "envelope violation")
        item["p_upper"] = upper_p(pair)
        item["crossing"] = reached
        item["issued"] = []
        for mode in MODES:
            if reached and first[mode] is None and (mode == "standalone" or item["flags"]):
                first[mode] = state.tick
                item["issued"].append(mode)
    return state, squares, first
