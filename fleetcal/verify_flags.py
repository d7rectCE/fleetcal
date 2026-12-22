"""Verify pre-existing external flags against maxima of complete null periods."""

from bisect import bisect_left
from dataclasses import dataclass
from fractions import Fraction
from math import inf, isfinite


def _positive(x):
    if type(x) is not int or x < 1:
        raise ValueError("expected a positive integer")
    return x


def _score(x):
    if type(x) not in (int, float) or not isfinite(x) or float(x) != x:
        raise ValueError("expected a finite float or exactly representable integer")
    return float(x)


def _risk(x):
    if not isinstance(x, Fraction) or not 0 < x < 1:
        raise ValueError("use a Fraction strictly between zero and one")
    return x


def certified_rank(size: int, q: Fraction, failure: Fraction) -> int:
    """Largest r with P(Bin(size,q)<r) <= failure, using integer arithmetic."""
    n = _positive(size)
    a, d = _risk(q).as_integer_ratio()
    b = d - a
    limit = _risk(failure).numerator * d**n // failure.denominator
    term = b**n
    cumulative = 0
    for i in range(n + 1):
        cumulative += term
        if cumulative > limit:
            return i
        term = term * (n - i) * a // ((i + 1) * b)
    raise ArithmeticError("invalid binomial total")


@dataclass(frozen=True, init=False)
class FlagCalibration:
    """One maximum per full period across ALL enabled flags. None denotes silence."""

    maxima: tuple[float, ...]
    horizon: int
    addresses: int
    budget: Fraction
    basis: str
    failure: Fraction | None
    cutoff: int

    def __init__(self, maxima, *, horizon, addresses, budget=Fraction(1, 20), basis="diagnostic", failure=None):
        if isinstance(maxima, (set, frozenset, dict, str, bytes)):
            raise TypeError("preserve period multiplicities")
        ordered = tuple(sorted(-inf if x is None else _score(x) for x in maxima))
        n = _positive(len(ordered))
        q = _risk(budget) / _positive(addresses)
        if basis not in ("diagnostic", "exchangeable", "iid_fixed"):
            raise ValueError("unsupported calibration basis")
        if basis == "iid_fixed":
            cutoff = min(certified_rank(n, q, _risk(failure)), int(q * (n + 1)))
        elif failure is not None:
            raise ValueError("failure is only defined for iid_fixed")
        else:
            cutoff = 0 if basis == "diagnostic" else int(q * (n + 1))
        for key, value in (
            ("maxima", ordered),
            ("addresses", addresses),
            ("horizon", _positive(horizon)),
            ("budget", budget),
            ("basis", basis),
            ("failure", failure),
            ("cutoff", cutoff),
        ):
            object.__setattr__(self, key, value)

    def start(self):
        """Start one address once per period. Caller owns the address roster."""
        return FlagVerifier(self)


def _ratio(x):
    return [x.numerator, x.denominator]


class FlagVerifier:
    """Consume one complete tick of flags or skip silent ticks. No detector inside."""

    def __init__(self, calibration: FlagCalibration):
        self.calibration = calibration
        self.last = 0
        self.issued = False

    def update(self, tick: int, flags, score=None):
        c = self.calibration
        if not self.last < _positive(tick) <= c.horizon:
            raise ValueError("ticks must increase within the planned period")
        if (
            not isinstance(flags, (list, tuple))
            or any(not isinstance(f, str) or not f.strip() for f in flags)
            or len(set(flags)) != len(flags)
        ):
            raise ValueError("provide all distinct detector names for this tick together")
        if not flags:
            if score is not None:
                raise ValueError("no score expected on a silent tick")
            self.last = tick
            return None
        value = _score(score)
        n = len(c.maxima)
        rank = 1 + n - bisect_left(c.maxima, value)
        p = Fraction(rank, n + 1)
        adjusted = min(Fraction(1), p * c.addresses)
        passes = rank <= c.cutoff
        alert = passes and not self.issued
        if c.basis == "diagnostic":
            reason = "unverified_bank"
        elif not c.cutoff:
            reason = "insufficient_history"
        elif not passes:
            reason = "not_confirmed"
        elif self.issued:
            reason = "already_issued"
        else:
            reason = "confirmed"
        self.last = tick
        self.issued |= alert
        return {
            "tick": tick,
            "flags": list(flags),
            "score": value,
            "basis": c.basis,
            "p_basis": "marginal" if c.basis != "diagnostic" else None,
            "rank": rank,
            "bank_size": n,
            "cutoff_rank": c.cutoff,
            "p_period": _ratio(p) if c.basis != "diagnostic" else None,
            "p_fleet": _ratio(adjusted) if c.basis != "diagnostic" else None,
            "passes": passes,
            "alert": alert,
            "reason": reason,
        }
