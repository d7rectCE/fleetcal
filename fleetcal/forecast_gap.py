"""Time-uniform paired forecast comparison, one fixed start per address.

Conditional on the information before each reveal, the null at t is that
the sum of conditional expectations of the normalized differences through
t is nonpositive. See docs/research/forecast-gap.md for the proof.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction

_RATES = (25, 50, 75, 99)  # hundredths
_WEIGHTS = (1, 2, 3, 4)  # tenths
_DECIMAL = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]{1,3})?")
_TIME = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(?::[0-9]{2}(?:\.[0-9]{1,6})?)?"
    r"(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"
)


def _decimal_token(token: str) -> Decimal:
    # Bound length and exponent syntax before passing user input to Decimal.
    if len(token) > 96 or not _DECIMAL.fullmatch(token):
        raise ValueError("invalid or oversized decimal")
    try:
        return Decimal(token)
    except InvalidOperation as exc:
        raise ValueError("invalid decimal") from exc


def _number(value, name: str) -> Fraction:
    if type(value) is int:
        if abs(value) >= 10**36:
            raise ValueError(f"{name} exceeds 36 digits")
        return Fraction(value)
    if type(value) is Fraction:
        if max(value.numerator.bit_length(), value.denominator.bit_length()) > 256:
            raise ValueError(f"{name} exceeds 256 bits")
        return value
    if isinstance(value, str):
        value = _decimal_token(value)
    if type(value) is not Decimal or not value.is_finite():
        raise ValueError(f"{name} must be a finite exact number (no floats)")
    if abs(value.adjusted()) > 72:
        raise ValueError(f"{name} outside decimal range")
    parts = value.as_tuple()
    if len(parts.digits) > 36 or abs(parts.exponent) > 36:
        raise ValueError(f"{name} exceeds 36 coefficient digits or absolute exponent 36")
    return Fraction(value)


def _label(value, name: str) -> str:
    if type(value) is not str or not value.strip():
        raise ValueError(f"{name} must be a nonempty string")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError(f"invalid Unicode in {name}") from exc
    return value


def _labels(values, name: str) -> tuple[str, ...]:
    if not isinstance(values, (list, tuple)):
        raise ValueError(f"{name} must be a list or tuple")  # noqa: TRY004 - invalid JSON field
    result = tuple(_label(v, name) for v in values)
    if len(set(result)) != len(result):
        raise ValueError(f"duplicate {name}")
    return result


def _instant(value, name: str) -> datetime:
    # fromisoformat alone silently truncates extra fractional second digits.
    if type(value) is not str or not _TIME.fullmatch(value) or value.endswith("-00:00"):
        raise ValueError(f"{name} requires an ISO timestamp with explicit offset or Z")
    try:
        return datetime.fromisoformat(value).astimezone(UTC)
    except (ValueError, OverflowError) as exc:
        raise ValueError(f"invalid {name}") from exc


@dataclass(frozen=True, slots=True)
class GapReading:
    """One full-prefix comparison. Only alert authorizes a new issue."""

    address: str
    tick: int
    fact_id: str
    candidate_time: str
    control_time: str
    reveal_time: str
    mode: str
    flags: tuple[str, ...]
    gap: Fraction
    difference: Fraction
    normalized: Fraction
    direction: str
    mean_difference: Fraction
    mean_normalized: Fraction
    nonzero_gaps: int
    p_now: Fraction
    p_adjusted: Fraction
    threshold: Fraction
    crossing: bool
    eligible: bool
    alert: bool
    first_alert: int | None


@dataclass(slots=True)
class _State:
    ids: set[str] = field(default_factory=set)
    last_reveal: datetime | None = None
    numerators: tuple[int, ...] = (1, 1, 1, 1)
    denominator: int = 1
    total: Fraction = Fraction()
    normalized_total: Fraction = Fraction()
    count: int = 0
    first: int | None = None


class ForecastGapMonitor:
    """Compare two forecasts for each ordered fact at each predeclared address.

    Use exact numeric inputs, e.g. decimal strings. Times must be ISO strings
    with offsets. The caller must enforce genuine pre-reveal forecasts,
    unique event identity, a fixed pair of versions and an isolated reveal
    order. Metadata alone cannot establish those assumptions.
    """

    def __init__(self, addresses, *, horizon: int = 720, alpha="0.05", mode: str = "standalone"):
        keys = _labels(addresses, "addresses")
        if not keys:
            raise ValueError("at least one address is required")
        if type(horizon) is not int or horizon < 1:
            raise ValueError("horizon must be a positive integer")
        if type(mode) is not str or mode not in ("standalone", "flags"):
            raise ValueError("mode must be standalone or flags")
        budget = _number(alpha, "alpha")
        if not 0 < budget < 1:
            raise ValueError("alpha must be strictly between zero and one")
        self._states = {key: _State() for key in keys}
        self._threshold = budget / len(keys)
        self._horizon = horizon
        self._mode = mode
        self._closed = False

    @property
    def threshold(self) -> Fraction:
        return self._threshold

    @property
    def remaining(self) -> dict[str, int]:
        return {k: self._horizon - len(s.ids) for k, s in self._states.items() if len(s.ids) < self._horizon}

    def close(self) -> None:
        if missing := self.remaining:
            raise ValueError(f"incomplete period, remaining facts by address {missing!r}")
        self._closed = True

    def update(
        self,
        address: str,
        tick: int,
        fact_id: str,
        *,
        candidate_fact_id: str,
        control_fact_id: str,
        candidate,
        control,
        actual,
        candidate_time: str,
        control_time: str,
        reveal_time: str,
        flags=(),
    ) -> GapReading:
        if self._closed:
            raise ValueError("period is closed")
        state = self._states.get(_label(address, "address"))
        if state is None:
            raise ValueError("undeclared address")
        if type(tick) is not int or tick != len(state.ids) + 1 or tick > self._horizon:
            raise ValueError("expected next tick within the horizon")
        ids = (
            _label(fact_id, "fact_id"),
            _label(candidate_fact_id, "candidate_fact_id"),
            _label(control_fact_id, "control_fact_id"),
        )
        if len(set(ids)) != 1 or fact_id in state.ids:
            raise ValueError("fact identifiers must match and be new at this address")
        names = _labels(flags, "flags")
        reveal = _instant(reveal_time, "reveal_time")
        if max(_instant(candidate_time, "candidate_time"), _instant(control_time, "control_time")) >= reveal:
            raise ValueError("both forecasts must strictly precede reveal_time")
        if state.last_reveal is not None and reveal <= state.last_reveal:
            raise ValueError("reveal_time must strictly increase at this address")

        a, b, y = _number(candidate, "candidate"), _number(control, "control"), _number(actual, "actual")
        gap = abs(a - b)
        difference = abs(a - y) - abs(b - y)
        d = difference / gap if gap else Fraction()
        total = state.total + difference
        normalized_total = state.normalized_total + d
        count = state.count + bool(gap)
        products, den = state.numerators, state.denominator
        if d:
            base = 100 * d.denominator
            products = tuple(p * (base + rate * d.numerator) for p, rate in zip(products, _RATES, strict=True))
            den *= base
        # The four products share den. Skip neutral ticks, preserving their
        # place in both means. Only the mixture needs a reciprocal and gcd.
        mass = sum(w * p for w, p in zip(_WEIGHTS, products, strict=True))
        p_now = Fraction(10 * den, mass) if mass > 10 * den else Fraction(1)
        p_adjusted = min(Fraction(1), p_now * len(self._states))
        crossing = p_now <= self._threshold
        eligible = self._mode == "standalone" or bool(names)
        alert = eligible and crossing and state.first is None
        first = tick if alert else state.first
        reading = GapReading(
            address=address,
            tick=tick,
            fact_id=fact_id,
            candidate_time=candidate_time,
            control_time=control_time,
            reveal_time=reveal_time,
            mode=self._mode,
            flags=names,
            gap=gap,
            difference=difference,
            normalized=d,
            direction="candidate_worse" if d > 0 else "candidate_better" if d < 0 else "tie",
            mean_difference=total / tick,
            mean_normalized=normalized_total / tick,
            nonzero_gaps=count,
            p_now=p_now,
            p_adjusted=p_adjusted,
            threshold=self._threshold,
            crossing=crossing,
            eligible=eligible,
            alert=alert,
            first_alert=first,
        )
        # No state is changed before all validation and arithmetic have succeeded.
        state.ids.add(fact_id)
        state.last_reveal = reveal
        state.numerators, state.denominator = products, den
        state.total, state.normalized_total = total, normalized_total
        state.count, state.first = count, first
        return reading
