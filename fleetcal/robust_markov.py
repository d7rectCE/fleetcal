"""Exact relative-error correction of one predeclared Markov test per address.

The reference is random under the guarantee. The bound concerns BOTH
conditional outcome probabilities at every history, including reference
transitions. No check on the realized path can establish that assumption.
"""

from collections.abc import Iterable, Mapping
from collections.abc import Set as AbstractSet
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from itertools import islice
from math import lcm

from ._markov_exact import integer_rows
from ._markov_transfer import BinomialTransfer
from .markov import MarkovMonitor, MarkovReading, _bit, _integer, _labels, _pair, _probability, _text

_INTERNAL = frozenset(("cusum", "zmax"))
_MAX_EDGES = 4096
_MAX_TABLE_BITS = 256_000_000


def _rational(value, name):
    """Bound decimal exponents *before* Fraction builds a power of ten."""
    if isinstance(value, str):
        if len(value) > 4096:
            raise ValueError(f"{name} is too long")
        if "/" not in value:
            try:
                value = Decimal(value)
            except InvalidOperation as exc:
                raise ValueError(f"invalid {name}") from exc
    if isinstance(value, Decimal) and (
        not value.is_finite() or abs(value.as_tuple().exponent) > 4096 or len(value.as_tuple().digits) > 4096
    ):
        raise ValueError(f"unreasonable precision for {name}")
    result = _probability(value, name)
    if result.denominator.bit_length() > 16384:
        raise ValueError(f"unreasonable precision for {name}")
    return result


def _sequence(values, limit, name):
    if (
        isinstance(values, (str, bytes, Mapping, AbstractSet))
        or not isinstance(values, Iterable)
        or hasattr(values, "mask")
    ):
        raise ValueError(f"{name} must be an ordered sequence")
    result = tuple(islice(values, limit + 1))
    if len(result) > limit:
        raise ValueError(f"{name} exceeds length limit {limit}")
    return result


def _matrix(values, name):
    pair = _sequence(values, 2, name)
    return _pair(tuple(_rational(x, name) for x in pair), name)


def _check_size(edges, m, h, p, q, window):
    # Bound cumulative binomial weights, running likelihood integers and
    # the four triangular lists of score powers before allocating any of them.
    if m * (m + 2) * (h.denominator.bit_length() + 2) > _MAX_TABLE_BITS:
        raise ValueError("relative-error table too large for this m and precision")
    base, old, new = integer_rows(p, q)
    if edges * base.bit_length() > 262144:
        raise ValueError("transition probabilities too precise for this period")
    if window:
        common = lcm(*old)
        bits = sum((common // a * b).bit_length() for a, b in zip(old, new, strict=True))
        if bits * window * (window + 1) // 2 > _MAX_TABLE_BITS:
            raise ValueError("planned score table too large for this window and precision")


@dataclass(frozen=True, slots=True)
class _Charts:
    a: int = 0
    b: int = 0
    history: bytes = b""

    def advance(self, bit, enabled):
        """Propose new state. Each chart resets only on its own crossing."""
        a, b, history = self.a, self.b, self.history
        hits = []
        if "cusum" in enabled:
            # C = (a/sqrt(51) - b)/4, allowance 1/4, threshold 5.
            a += 68 if bit else -12
            b += 1
            if a <= 0 or a * a <= 51 * b * b:
                a = b = 0
            elif a * a >= 51 * (b + 20) ** 2:
                hits.append("cusum")
                a = b = 0
        if "zmax" in enabled:
            history += bytes((bit,))
            # A zero cannot lift any positive standardized suffix over 5.
            if bit:
                z = 0
                for length, x in enumerate(reversed(history), 1):
                    z += 20 * x - 3
                    if z > 0 and z * z >= 1275 * length:
                        hits.append("zmax")
                        history = b""
                        break
        return _Charts(a, b, history), tuple(hits)


@dataclass(frozen=True, slots=True)
class RobustMarkovReading(MarkovReading):
    raw_p_now: Fraction
    raw_p_fixed: Fraction | None
    internal_flags: tuple[str, ...]
    external_flags: tuple[str, ...]
    assume_bound: bool
    would_alert: bool
    status: str


def _adjust(table, p):
    if p is None or p == 1 or not table.m:
        return p
    return table.forward(p)


class RobustMarkovMonitor:
    """One exact robust test, sharing its correction tables across addresses.

    h is a relative radius, m a predictable pathwise cap on changed edges
    (including reference edges). Default m covers every transition. Only
    assume_bound=True permits actual alerts. In either case would_alert
    records the first authorized crossing at the corrected threshold.
    """

    def __init__(
        self,
        references: Mapping[str, Iterable[int]],
        *,
        h,
        mode: str,
        m: int | None = None,
        horizon: int = 720,
        alpha=Fraction(1, 20),
        p=(Fraction(3, 50), Fraction(33, 50)),
        q=(Fraction(9, 50), Fraction(39, 50)),
        c: int | None = None,
        T: int | None = None,
        delta=0,
        sources: Iterable[str] = (),
        internal: Iterable[str] = (),
        require_flag: bool = False,
        assume_bound: bool = False,
    ):
        if type(assume_bound) is not bool:
            raise TypeError("assume_bound must be boolean")
        self._assume_bound = assume_bound
        if _rational(delta, "delta"):
            raise ValueError("only delta=0 is supported")
        h = _rational(h, "h")
        if h == 1:
            raise ValueError("h must be strictly below one")
        horizon = _integer(horizon, "horizon")
        if not 1 <= horizon <= _MAX_EDGES:
            raise ValueError(f"horizon must be in [1,{_MAX_EDGES}]")
        if mode == "planned":
            c, T = _integer(c, "c"), _integer(T, "T")
            if not 1 <= c <= T <= horizon:
                raise ValueError("planned mode needs 1 <= c <= T <= horizon")
        elif mode != "continuous" or c is not None or T is not None:
            raise ValueError("expected planned with c,T or continuous without them")
        if not isinstance(references, Mapping) or not references:
            raise ValueError("declare at least one address and reference")
        refs = {}
        length = None
        for address, values in references.items():
            _text(address, "address")
            bits = tuple(_bit(x) for x in _sequence(values, _MAX_EDGES + 1 - horizon, "reference"))
            if not bits or (length is not None and len(bits) != length):
                raise ValueError("references need equal positive lengths")
            length = len(bits)
            refs[address] = bits
        total = length - 1 + horizon
        cap = total if m is None else min(total, _integer(m, "m"))
        if cap < 0:
            raise ValueError("m must be nonnegative")
        self._internal = frozenset(_labels(_sequence(internal, len(_INTERNAL), "internal"), "internal detector"))
        if not self._internal <= _INTERNAL:
            raise ValueError("internal detectors must be cusum or zmax")
        external = _labels(sources, "source")
        if any(s.strip().casefold() in _INTERNAL for s in external):
            raise ValueError("cusum and zmax are reserved internal sources")
        self._external = frozenset(external)
        if type(require_flag) is not bool or (require_flag and not (self._internal or external)):
            raise ValueError("require_flag must be boolean and requires at least one source when enabled")
        self._charts = {address: _Charts() for address in refs}
        self._threshold = _rational(alpha, "alpha") / len(refs)
        p, q = _matrix(p, "p"), _matrix(q, "q")
        if not h:
            cap = 0
        _check_size(total, cap, h, p, q, T - c + 1 if T else 0)
        self._now = BinomialTransfer(cap, h)
        decision_cap = min(cap, length - 1 + T) if T is not None else cap
        self._decision = self._now if decision_cap == cap else BinomialTransfer(decision_cap, h)
        # Spend only at a corrected crossing. Filtering the nominal monitor's
        # first alert afterwards would lose a later, valid crossing.
        raw_limit = self._decision.inverse(self._threshold)
        self._monitor = MarkovMonitor(
            refs,
            horizon=horizon,
            alpha=raw_limit * len(refs),
            mode=mode,
            c=c,
            T=T,
            p=p,
            q=q,
            sources=(*external, *sorted(self._internal)),
            require_flag=require_flag,
        )

    @property
    def assume_bound(self) -> bool:
        return self._assume_bound

    @property
    def threshold(self) -> Fraction:
        return self._threshold

    @property
    def remaining(self) -> dict[str, int]:
        return self._monitor.remaining

    def close(self) -> None:
        self._monitor.close()

    def update(
        self, address: str, tick: int, fact_id: str, error: int, flags: Iterable[str] = ()
    ) -> RobustMarkovReading:
        """Process one fact. Only declared external sources may be supplied."""
        address = _text(address, "address")
        if address not in self._charts:
            raise ValueError(f"undeclared address {address!r}")
        external = _labels(_sequence(flags, len(self._external), "flags"), "flag")
        if not self._external.issuperset(external):
            raise ValueError("flags must be declared external sources")
        bit = _bit(error)
        chart, internal = self._charts[address].advance(bit, self._internal)
        raw = self._monitor.update(address, tick, fact_id, bit, (*external, *internal))
        self._charts[address] = chart
        actual = self._assume_bound and raw.alert
        if raw.alert:
            status = "alert" if actual else "would_alert"
        elif raw.alerted:
            status = "issued" if self._assume_bound else "simulation_used"
        else:
            status = "no_alert"
        return RobustMarkovReading(
            address=address,
            tick=raw.tick,
            fact_id=fact_id,
            error=bit,
            flags=raw.flags,
            mode=raw.mode,
            p_now=_adjust(self._now, raw.p_now),
            p_fixed=_adjust(self._decision, raw.p_fixed),
            threshold=self._threshold,
            decision_source=raw.decision_source,
            eligible=raw.eligible,
            alert=actual,
            alerted=self._assume_bound and raw.alerted,
            raw_p_now=raw.p_now,
            raw_p_fixed=raw.p_fixed,
            internal_flags=internal,
            external_flags=external,
            assume_bound=self._assume_bound,
            would_alert=raw.alert,
            status=status,
        )
