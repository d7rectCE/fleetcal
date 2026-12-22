"""Prefix tests for E[|A-Y|-|B-Y|] with two pre-reveal forecasts.

The null at a given prefix concerns the sum of conditional means up to
that prefix. Monitor one ordered pair of policies. Positive S means that A
lost more. See docs/research/mae-factor.md for the model and the proof.

    monitor = MAEFactorMonitor(horizon=720, quota="1/2000", mode="full")
    reading = monitor.update(candidate="4", control="0", actual="1", tick=1)

There is no release state. A caller must enforce the same target, pre-reveal
availability, unique ordered facts, the fixed start, the fleet budget and any
one-issue limit. Never carry a crossing forward to a different prefix.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, replace
from decimal import Context, Decimal, DecimalException, Rounded
from fractions import Fraction
from functools import lru_cache
from math import isqrt, lcm

_QUANTUM = 10**24
_PRECISIONS = (128, 256, 512, 1024, 2048, 4096)
_DECIMAL = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]{1,4})?")
_RATIO = re.compile(r"[+-]?[0-9]+/[0-9]+")
_PAIR = tuple[int, int]
Exact = int | str | Decimal | Fraction


def _size(x: Fraction) -> int:
    return max(x.numerator.bit_length(), x.denominator.bit_length())


def _exact(value: Exact, name: str) -> Fraction:
    """Bound syntax and exponents before any large power-of-ten conversion."""
    if type(value) is str:
        if len(value) > 256:
            raise ValueError(f"{name} has more than 256 characters")
        if _RATIO.fullmatch(value):
            a, b = map(int, value.split("/"))
            if not b:
                raise ValueError(f"{name} has a zero denominator")
            return Fraction(a, b)
        if not _DECIMAL.fullmatch(value):
            raise ValueError(f"{name} is not a decimal or fraction")
        value = Decimal(value)
    if type(value) is Decimal and value.is_finite():
        if not value:
            return Fraction()
        if abs(value.adjusted()) > 1152:
            raise ValueError(f"{name} is outside the decimal range")
        try:
            # Even discarded trailing zeros are disallowed. No caller context.
            checked = Context(prec=128, Emin=-2048, Emax=2048, traps=[Rounded]).create_decimal(value)
        except DecimalException as exc:
            raise ValueError(f"{name} has too many digits") from exc
        if abs(checked.as_tuple().exponent) > 1024:
            raise ValueError(f"{name} exponent exceeds 1024")
        return Fraction(checked)
    if type(value) is int and value.bit_length() <= 4096:
        return Fraction(value)
    if type(value) is Fraction and _size(value) <= 4096:
        return value
    raise ValueError(f"{name} must be a bounded finite exact number (no floats)")


def _p_squared(s: Fraction, v: Fraction, rho: Fraction) -> _PAIR:
    """Unreduced square of min(1,1/B). T_48 includes j=0 through j=48."""
    if s <= 0:
        return 1, 1
    total = rho + v
    x = s * s / (2 * total)
    a, b = x.as_integer_ratio()
    term = num = den = 1
    for j in range(1, 49):
        term *= a
        num = num * (j * b) + term
        den *= j * b
    c, d = (total / rho).as_integer_ratio()
    top, bottom = c * den**2, d * (2 * num - den) ** 2
    return (top, bottom) if top < bottom else (1, 1)


def _reached(square: _PAIR, q: Fraction) -> bool:
    a, b = square
    return a * q.denominator**2 <= b * q.numerator**2


def _display(square: _PAIR, lower: Fraction | None) -> Decimal:
    """Ceiling to 24 decimal places after taking the smaller certified p."""
    a, b = square
    k = 1 + isqrt((_QUANTUM**2 * a - 1) // b)
    if lower is not None and lower > 1:
        k = min(k, 1 + (_QUANTUM * lower.denominator - 1) // lower.numerator)
    return Decimal(f"{k}e-24")


def _multiply(poly: tuple[int, ...], z: Fraction, d2: Fraction, weight: int) -> tuple[tuple[int, ...], int]:
    """Integer coefficients over the positive common denominator poly[0]."""
    c = d2 / 3
    a = lcm(z.denominator, c.denominator)
    b = z.numerator * (a // z.denominator)
    c = c.numerator * (a // c.denominator)
    # The coefficient 1-norm of a product is bounded by the product of norms.
    weight += (a + abs(b) + c).bit_length()
    if weight * (len(poly) + 2) > 2**28:
        raise ValueError("polynomial exceeds the coefficient storage budget")
    new = [0] * (len(poly) + 2)
    for i, v in enumerate(poly):
        new[i] += a * v
        new[i + 1] += b * v
        new[i + 2] += c * v
    return tuple(new), weight


def _moments(poly: tuple[int, ...], D: Fraction) -> tuple[int, int, int]:
    """Return e, o, h with E=(e sqrt(rho/D)+o sqrt(2 rho/pi)/D)/h.

    At each Horner step the two multipliers are (2j+1)/D and (2j+2)/D.
    Incorporate all factorials implicitly. The extra leading odd term is zero.
    """
    top, bottom = D.as_integer_ratio()
    power, even, odd = 1, poly[-1], 0
    for i in range(len(poly) - 3, -1, -2):
        power *= top
        even = poly[i] * power + (i + 1) * bottom * even
        odd = poly[i + 1] * power + (i + 2) * bottom * odd
    return even, odd, poly[0] * power


def _atan_reciprocal(x: int, unit: int) -> _PAIR:
    """Enclose unit*atan(1/x) by signed integer divisions and the next term."""
    lo = hi = 0
    power, k, sign = x, 1, 1
    while True:
        t = unit // (power * k)
        if not t:
            return lo - int(sign < 0), hi + int(sign > 0)
        lo += sign * t - int(sign < 0)
        hi += sign * t + int(sign > 0)
        k += 2
        power *= x * x
        sign = -sign


@lru_cache(maxsize=6)
def _pi(bits: int) -> _PAIR:
    """Dyadic enclosure of pi by Machin's identity, scaled by 2**bits."""
    unit = 1 << (bits + 24)
    a, b = _atan_reciprocal(5, unit)
    c, d = _atan_reciprocal(239, unit)
    return (16 * a - 4 * d) >> 24, -((4 * c - 16 * b) >> 24)


def _enclose(e: int, o: int, h: int, rho: Fraction, D: Fraction, bits: int) -> _PAIR:
    """Enclose scaled E. Round each root outwards before signed addition."""
    extra = max(0, e.bit_length() - h.bit_length(), o.bit_length() - h.bit_length()) + 2
    shift = 2 * (bits + extra)
    a, b = (rho / D).as_integer_ratio()
    al = isqrt((a << shift) // b)
    ah = al + 1
    pl, ph = _pi(bits)
    c, d = (2 * rho / D**2).as_integer_ratio()
    top = c << (shift + bits)
    bl = isqrt(top // (d * ph))
    bh = isqrt(top // (d * pl)) + 1
    if e < 0:
        al, ah = ah, al
    if o < 0:
        bl, bh = bh, bl
    scale = h << extra
    lo = (e * al + o * bl) // scale
    hi = -((-e * ah - o * bh) // scale)
    return max(0, lo), hi


def _full(
    poly: tuple[int, ...], D: Fraction, rho: Fraction, quota: Fraction, s: Fraction, bound: bool
) -> tuple[Fraction, Fraction, bool | None, int]:
    """Enclose E and classify the clipped p. An undecided comparison fails closed."""
    e, o, h = _moments(poly, D)
    reached = None
    if bound:  # Includes q=1 by the clipped-p convention.
        reached = True
    elif not quota or s <= 0:
        reached = False
    elif o == 0:
        # A purely algebraic equality need not separate under interval refinement.
        ratio = rho / D
        reached = (
            e > 0 and (e * quota.numerator) ** 2 * ratio.numerator >= (h * quota.denominator) ** 2 * ratio.denominator
        )
    for bits in _PRECISIONS:
        unit = 1 << bits
        lo, hi = _enclose(e, o, h, rho, D, bits)
        if s <= 0:
            hi = min(hi, unit)
        if reached is None:
            if lo * quota.numerator >= unit * quota.denominator:
                reached = True
            elif hi * quota.numerator < unit * quota.denominator:
                reached = False
        # Refine after cancellation even when the decision is already certain.
        if reached is not None and (hi - lo) << 96 <= max(unit, lo):
            break
    return Fraction(lo, unit), Fraction(hi, unit), reached, bits


@dataclass(frozen=True, slots=True)
class MAEFactorReading:
    """One current-prefix comparison. No flag, running minimum or issue slot.

    p_now is an upper decimal display only. crossing uses exact comparisons,
    including equality. bound_crossing is the B rule and e242_crossing uses
    the old variance (the original E242 constants apply at horizon=720 and
    quota=1/2000). In full mode mixture_lower and mixture_upper enclose E.
    full_crossing=None means disabled or inconclusive, distinguished by
    unresolved. Inconclusive evidence can never authorize a crossing.
    """

    tick: int
    scale: Fraction | None
    nonzero_gaps: int
    S: Fraction
    V: Fraction
    R: Fraction
    p_now: Decimal
    bound_crossing: bool
    e242_crossing: bool
    full_crossing: bool | None
    crossing: bool
    unresolved: bool
    mixture_lower: Fraction | None
    mixture_upper: Fraction | None
    precision_bits: int | None
    _bound: _PAIR = field(repr=False)
    _old: _PAIR = field(repr=False)

    @property
    def p_bound_squared(self) -> Fraction:
        """Exact squared p for B, reduced only on request."""
        return Fraction(*self._bound)

    @property
    def p_e242_squared(self) -> Fraction:
        return Fraction(*self._old)


class MAEFactorMonitor:
    """One stream of A, B and Y with rho=horizon/16 fixed before the stream.

    Accept int, Fraction (components <=4096 bits), finite Decimal (<=128
    coefficient digits, exponent magnitude <=1024), or decimal or rational
    strings (<=256 characters). Floats and booleans are rejected. The quota
    is compared to p clipped to [0,1], so zero never crosses and one always
    crosses. When S<=0, p is one. Choose 'cheap' for exact B only, 'full'
    for the half-normal mixture with B as a guaranteed fallback.

    Work limits reject oversized inputs before committing the tick. Both
    modes bound the sizes of prefix rationals. Full additionally limits
    polynomial storage and the accumulated Horner denominator. Do not skip
    rejected facts or start a fresh test on the remainder of the period.
    """

    def __init__(self, *, horizon: int = 720, quota: Exact = Fraction(1, 2000), mode: str = "cheap"):
        if type(horizon) is not int or not 1 <= horizon <= 2**31 - 1:
            raise ValueError("horizon must be a positive 31-bit integer")
        if type(mode) is not str or mode not in ("cheap", "full"):
            raise ValueError("unknown mode")
        q = _exact(quota, "quota")
        if not 0 <= q <= 1:
            raise ValueError("quota must be in [0,1]")
        self._rho = Fraction(horizon, 16)
        self._quota = q
        self._mode = mode
        self._horizon = horizon
        self._state: tuple[MAEFactorReading | None, tuple[int, ...], int] = (None, (1,), 0)

    @property
    def current(self) -> MAEFactorReading | None:
        return self._state[0]

    @property
    def horizon(self) -> int:
        return self._horizon

    @property
    def quota(self) -> Fraction:
        return self._quota

    @property
    def mode(self) -> str:
        return self._mode

    def update(self, candidate: Exact, control: Exact, actual: Exact, *, tick: int | None = None) -> MAEFactorReading:
        """Consume one complete pair on a common fact, in reveal order.

        If tick is given, require consecutive integers from one. Validation,
        polynomial updates and the current decision precede the single commit.
        """
        prev, poly, weight = self._state
        t = 1 if prev is None else prev.tick + 1
        if t > self._horizon or (tick is not None and (type(tick) is not int or tick != t)):
            raise ValueError("expected next tick within horizon")
        a, b = _exact(candidate, "candidate"), _exact(control, "control")
        g = abs(a - b)
        u = prev.scale if prev and prev.scale is not None else g or None
        y = _exact(actual, "actual")
        if prev is not None and not g:
            reading = replace(prev, tick=t)
            self._state = reading, poly, weight
            return reading

        z = (abs(a - y) - abs(b - y)) / u if u else Fraction()
        d2 = (g / u) ** 2 if u else Fraction()
        s = prev.S + z if prev else z
        v = prev.V + d2 if prev else d2
        r = prev.R + z * z if prev else z * z
        n = (prev.nonzero_gaps if prev else 0) + int(bool(g))
        effective = (2 * v + r) / 3
        if max(map(_size, (s, v, r, effective))) > 32768:
            raise ValueError("prefix exceeds rational size budget")
        D = self._rho + 2 * v / 3
        if self._mode == "full" and g:
            if n * _size(D) > 262144:
                raise ValueError("prefix exceeds Horner size budget")
            poly, weight = _multiply(poly, z, d2, weight)

        square = _p_squared(s, effective, self._rho)
        old = square if v == effective else _p_squared(s, v, self._rho)
        bound = _reached(square, self._quota)
        lower = upper = full = bits = None
        if self._mode == "full":
            if n:
                lower, upper, full, bits = _full(poly, D, self._rho, self._quota, s, bound)
            else:
                lower = upper = Fraction(1)
                full = bound
                bits = 0

        reading = MAEFactorReading(
            tick=t,
            scale=u,
            nonzero_gaps=n,
            S=s,
            V=v,
            R=r,
            p_now=_display(square, lower),
            bound_crossing=bound,
            e242_crossing=_reached(old, self._quota),
            full_crossing=full,
            crossing=bound or full is True,
            unresolved=self._mode == "full" and full is None,
            mixture_lower=lower,
            mixture_upper=upper,
            precision_bits=bits,
            _bound=square,
            _old=old,
        )
        self._state = reading, poly, weight
        return reading
