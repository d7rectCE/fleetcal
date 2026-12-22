"""Two-sided evidence for a change in a homogeneous binary Markov chain.

Both transition matrices are integrated out. The reference is random under
the null. The validity statement is conditional only on the initial bit,
not on the realized reference, a detector flag, or a selected time.
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import pairwise

from ._adaptive_exact import Counts, advance, planned, weight
from ._markov_exact import p_now, row_max
from .markov import MarkovReading, _bit, _integer, _items, _labels, _probability, _text


@dataclass(slots=True)
class _State:
    first: int
    last: int
    counts: Counts
    rows: list[tuple[int, int]]
    full: int
    prefixes: list[Counts] = field(default_factory=list)
    active: list[int] = field(default_factory=list)
    ids: set[str] = field(default_factory=set)
    seen_flag: bool = False
    alerted: bool = False


class AdaptiveMarkovMonitor:
    """Predeclare references and one policy for a complete period of H facts.

    continuous uses the current mixture p-value. planned uses only the
    corrected rank at T, for an externally supplied cut c. Both modes
    report p_now at every tick and allow one alert per address.
    """

    def __init__(
        self,
        references: Mapping[str, Iterable[int]],
        *,
        horizon: int,
        alpha,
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
        if _probability(delta, "delta"):
            raise ValueError("adaptive monitoring requires delta = 0")
        if mode == "planned":
            c, T = _integer(c, "c"), _integer(T, "T")
            if not 1 <= c <= T <= self._horizon:
                raise ValueError("planned mode needs 1 <= c <= T <= horizon")
        elif mode == "continuous":
            if c is not None or T is not None:
                raise ValueError("continuous mode has no c or T")
        else:
            raise ValueError("choose continuous or planned")
        self._mode = mode
        self._start, self._deadline = c, T
        self._sources = frozenset(_labels(sources, "source"))
        if type(require_flag) is not bool or (require_flag and not self._sources):
            raise ValueError("require_flag must be boolean and requires declared sources when enabled")
        self._require = require_flag
        self._threshold = _probability(alpha, "alpha") / len(references)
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
            rows = [row_max(counts[j], counts[j + 1], 0) for j in (0, 2)]
            total = tuple(counts)
            self._states[address] = _State(bits[0], bits[-1], total, rows, weight(total))

    @property
    def threshold(self) -> Fraction:
        return self._threshold

    @property
    def remaining(self) -> dict[str, int]:
        return {k: self._horizon - len(s.active) for k, s in self._states.items() if len(s.active) < self._horizon}

    def close(self) -> None:
        if missing := self.remaining:
            raise ValueError(f"incomplete period, remaining facts by address {missing!r}")
        self._closed = True

    def update(self, address: str, tick: int, fact_id: str, error: int, flags: Iterable[str] = ()) -> MarkovReading:
        """Consume the next local bit, including the edge from the reference."""
        if self._closed:
            raise ValueError("period is closed")
        address = _text(address, "address")
        if address not in self._states:
            raise ValueError(f"undeclared address {address!r}")
        state = self._states[address]
        tick = _integer(tick, "tick")
        if tick != len(state.active) + 1 or tick > self._horizon:
            raise ValueError(f"tick for {address!r} must follow {len(state.active)} and not exceed {self._horizon}")
        fact_id = _text(fact_id, "fact_id")
        if fact_id in state.ids:
            raise ValueError(f"duplicate fact_id for {address!r}")
        bit = _bit(error)
        flags = _labels(flags, "flag")
        if not self._sources.issuperset(flags):
            raise ValueError("flag from an undeclared source")

        # Keep the state unchanged until the reading and both exact tests succeed.
        j = 2 * state.last
        edge = j + bit
        full, active = advance(state.counts, state.full, state.prefixes, state.active, edge)
        counts = list(state.counts)
        counts[edge] += 1
        total = tuple(counts)
        rows = state.rows.copy()
        rows[state.last] = row_max(counts[j], counts[j + 1], 0)
        current = p_now(rows, 1 << (2 * sum(total)), self._horizon, tick, full, sum(active))
        fixed = None
        seen = state.seen_flag
        if self._mode == "planned":
            if self._start <= tick <= self._deadline:
                seen = seen or bool(flags)
            if tick == self._deadline:
                before = state.counts if tick == self._start else state.prefixes[self._start - 1]
                fixed = planned(state.first, bit, total, before)
            source = "p_fixed" if fixed is not None else None
            value = fixed
            gate = seen
        else:
            source = "p_now"
            value = current
            gate = bool(flags)
        eligible = value is not None and not state.alerted and (not self._require or gate)
        alert = eligible and value <= self._threshold
        reading = MarkovReading(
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
        state.prefixes.append(state.counts)
        state.last, state.counts, state.rows = bit, total, rows
        state.full, state.active = full, active
        state.seen_flag, state.alerted = seen, reading.alerted
        return reading
