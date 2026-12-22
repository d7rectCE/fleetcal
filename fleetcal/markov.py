"""A single, preassigned period of binary-error monitoring for a fixed fleet.

One decision at a planned split or one sequential decision per address. The
reference is part of the random path. No validity conditional on a realized
reference, or conditional on detector selection, is claimed.
"""

from collections.abc import Iterable, Mapping
from collections.abc import Set as AbstractSet
from dataclasses import dataclass, field
from decimal import Decimal
from fractions import Fraction
from itertools import pairwise
from math import prod
from numbers import Integral, Rational
from operator import index

from ._markov_exact import fixed_rank, integer_rows, p_now, row_max, score_powers


def _integer(value, name):
    if isinstance(value, bool) or not isinstance(value, Integral):
        raise TypeError(f"{name} must be an integer")
    return index(value)


def _bit(value):
    bit = _integer(value, "error")
    if bit not in (0, 1):
        raise ValueError("expected an integer error bit 0 or 1")
    return bit


def _text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a nonempty string")
    value.encode("utf-8")
    return value


def _items(values, name):
    if (
        isinstance(values, (str, bytes, Mapping, AbstractSet))
        or not isinstance(values, Iterable)
        or hasattr(values, "mask")
    ):
        raise ValueError(f"{name} must be an ordered sequence")
    return tuple(values)


def _labels(values, name):
    labels = tuple(_text(v, name) for v in _items(values, name))
    if len(set(labels)) != len(labels):
        raise ValueError(f"duplicate {name}")
    return labels


def _probability(value, name):
    if isinstance(value, Rational) and not isinstance(value, bool):
        result = Fraction(index(value.numerator), index(value.denominator))
    elif isinstance(value, Decimal):
        if not value.is_finite() or not 0 <= value <= 1:
            raise ValueError(f"{name} must be a finite probability")
        result = Fraction(value)
    elif isinstance(value, str):
        try:
            result = Fraction(value)
        except (ValueError, ZeroDivisionError) as exc:
            raise ValueError(f"{name} must be an exact probability") from exc
    else:
        raise TypeError(f"{name} must be an exact probability (Fraction, decimal, string or integer)")
    if not 0 <= result <= 1:
        raise ValueError(f"{name} must lie in [0,1]")
    return result


def _pair(values, name):
    row = tuple(_probability(v, name) for v in _items(values, name))
    if len(row) != 2 or not all(0 < x < 1 for x in row):
        raise ValueError(f"{name} must contain two strictly interior probabilities")
    return row


@dataclass(frozen=True, slots=True)
class MarkovReading:
    address: str
    tick: int
    fact_id: str
    error: int
    flags: tuple[str, ...]
    mode: str
    p_now: Fraction
    p_fixed: Fraction | None
    threshold: Fraction
    decision_source: str | None
    eligible: bool
    alert: bool
    alerted: bool


@dataclass(slots=True)
class _State:
    first: int
    last: int
    counts: list[int]
    rows: list[tuple[int, int]]
    power: int
    a: int
    mixture_sum: int = 0
    tick: int = 0
    suffix: list[int] = field(default_factory=lambda: [0] * 4)
    seen_flag: bool = False
    alerted: bool = False
    ids: set[str] = field(default_factory=set)


class MarkovMonitor:
    """Fix all addresses, references, score matrices and the decision rule before use.

    references maps each address to the same positive number of reference
    bits. p and q are the (01,11) probabilities of the two score matrices.
    Use Fraction, Decimal, strings or integers for probabilities, not float.
    Use local ticks 1..horizon in arrival order, with a unique string fact_id
    per address. Call close() at end of input to detect a partial period.
    """

    def __init__(
        self,
        references: Mapping[str, Iterable[int]],
        *,
        horizon: int,
        alpha,
        p,
        q,
        mode: str,
        c: int | None = None,
        T: int | None = None,
        delta=0,
        sources: Iterable[str] = (),
        require_flag: bool = False,
    ):
        if not isinstance(references, Mapping) or not references:
            raise ValueError("references must map every declared address to a nonempty array")
        self._horizon = _integer(horizon, "horizon")
        if self._horizon < 1:
            raise ValueError("horizon must be positive")
        if mode not in ("continuous", "planned"):
            raise ValueError("mode must be continuous or planned")
        self._mode = mode
        self._delta = _probability(delta, "delta")
        self._sources = frozenset(_labels(sources, "source"))
        if type(require_flag) is not bool or (require_flag and not self._sources):
            raise ValueError("require_flag must be boolean and requires declared sources when enabled")
        self._require = require_flag
        self._threshold = _probability(alpha, "alpha") / len(references)
        self._base, self._p, self._q = integer_rows(_pair(p, "p"), _pair(q, "q"))
        self._powers = None
        if mode == "planned":
            c, T = _integer(c, "c"), _integer(T, "T")
            if not 1 <= c <= T <= self._horizon or self._delta:
                raise ValueError("planned mode needs 1 <= c <= T <= horizon and delta = 0")
            self._powers = score_powers(self._p, self._q, T - c + 1)
        elif c is not None or T is not None:
            raise ValueError("continuous mode has no c or T")
        self._start, self._deadline = c, T
        self._closed = False
        self._states = {}
        length = None
        for address, reference in references.items():
            _text(address, "address")
            bits = tuple(_bit(v) for v in _items(reference, "reference"))
            if not bits or (length is not None and len(bits) != length):
                raise ValueError("all references need the same positive length")
            length = len(bits)
            counts = [0] * 4
            for i, j in pairwise(bits):
                counts[2 * i + j] += 1
            rows = [row_max(counts[j], counts[j + 1], self._delta) for j in (0, 2)]
            a = prod(x**n for x, n in zip(self._p, counts, strict=True))
            self._states[address] = _State(bits[0], bits[-1], counts, rows, self._base ** (length - 1), a)

    @property
    def threshold(self) -> Fraction:
        return self._threshold

    @property
    def remaining(self) -> dict[str, int]:
        """Unreceived facts, including those of addresses not yet seen."""
        return {name: self._horizon - st.tick for name, st in self._states.items() if st.tick < self._horizon}

    def close(self) -> None:
        """A failed close leaves the monitor open for the missing facts."""
        if missing := self.remaining:
            raise ValueError(f"incomplete period, remaining facts by address {missing!r}")
        self._closed = True

    def update(self, address: str, tick: int, fact_id: str, error: int, flags: Iterable[str] = ()) -> MarkovReading:
        """Consume exactly one next bit. Flags authorize at most one fleet decision per address."""
        if self._closed:
            raise ValueError("period is closed")
        address = _text(address, "address")
        if address not in self._states:
            raise ValueError(f"undeclared address {address!r}")
        state = self._states[address]
        tick = _integer(tick, "tick")
        if tick != state.tick + 1 or tick > self._horizon:
            raise ValueError(f"tick for {address!r} must follow {state.tick} and not exceed {self._horizon}")
        fact_id = _text(fact_id, "fact_id")
        if fact_id in state.ids:
            raise ValueError(f"duplicate fact_id for {address!r}")
        bit = _bit(error)
        flags = _labels(flags, "flag")
        if not self._sources.issuperset(flags):
            raise ValueError("flag from an undeclared source")

        # Compute new values on local copies. Neither rejection of input nor
        # an arithmetic error can advance counters or consume a fact ID.
        j = 2 * state.last
        edge = j + bit
        counts = state.counts.copy()
        counts[edge] += 1
        rows = state.rows.copy()
        rows[state.last] = row_max(counts[j], counts[j + 1], self._delta)
        a = state.a * self._p[edge]
        mixture = (state.mixture_sum + state.a) * self._q[edge]
        power = state.power * self._base
        current = p_now(rows, power, self._horizon, tick, a, mixture)
        suffix = state.suffix
        seen = state.seen_flag
        fixed = None
        if self._mode == "planned":
            if self._start <= tick <= self._deadline:
                suffix = suffix.copy()
                suffix[edge] += 1
                seen = seen or bool(flags)
            if tick == self._deadline:
                fixed = fixed_rank(state.first, bit, counts, suffix, self._powers)
            source = "p_fixed" if fixed is not None else None
            value = fixed
            gate = seen
        else:
            source = "p_now"
            value = current
            gate = bool(flags)
        eligible = value is not None and not state.alerted and (not self._require or gate)
        alert = eligible and value <= self._threshold
        result = MarkovReading(
            address,
            tick,
            fact_id,
            bit,
            flags,
            self._mode,
            current,
            fixed,
            self._threshold,
            source,
            eligible,
            alert,
            state.alerted or alert,
        )
        state.ids.add(fact_id)
        state.tick, state.last = tick, bit
        state.counts, state.rows, state.suffix = counts, rows, suffix
        state.a, state.mixture_sum, state.power = a, mixture, power
        state.seen_flag, state.alerted = seen, result.alerted
        return result
