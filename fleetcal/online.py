"""Online fleet decisions on one valid p-value per model and complete period.

The bound assumes P(null and P_i <= x) <= x for every scheduled test.
No independence between addresses or periods is needed. A positive drift flag
alone, a score, or a bootstrap percentile is not evidence that this holds.
"""

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction
from numbers import Integral, Rational, Real


def _probability(value: Real, name: str, *, positive: bool = False) -> Fraction:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise TypeError(f"{name} must be a real probability")
    if isinstance(value, Rational):
        probability = Fraction(int(value.numerator), int(value.denominator))
    elif hasattr(value, "as_integer_ratio"):
        try:
            probability = Fraction(*value.as_integer_ratio())
        except (OverflowError, ValueError) as error:
            raise ValueError(f"{name} must be finite") from error
    else:
        raise TypeError(f"{name} must have an exact integer ratio")
    if probability > 1 or probability < 0 or (positive and probability == 0):
        raise ValueError(f"{name} must be in {'(0, 1]' if positive else '[0, 1]'}")
    if positive and isinstance(value, float):
        # A binary64 budget should not exceed either its exact or displayed value.
        return min(probability, Fraction(str(float(value))))
    return probability


def _integer(value: int, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, Integral):
        raise TypeError(f"{name} must be a positive integer")
    if value <= 0:
        raise ValueError(f"{name} must be a positive integer")
    return int(value)


def _down(value: Fraction) -> float:
    result = float(value)
    return math.nextafter(result, 0.0) if result > value else result


def _up(value: Fraction) -> float:
    result = float(value)
    return math.nextafter(result, 1.0) if result < value else result


@dataclass(frozen=True)
class FleetDecision:
    """One address at period close. The cumulative total includes this decision."""

    period: int
    address: str
    p_value: float
    level: float
    alert: bool
    cumulative_alerts: int


class DualBudgetMonitor:
    """Capped reshaped LOND with equal spending weights and a finite schedule.

    fleet_budget bounds the expected number of false alerts per period.
    fdr bounds the expected maximum cumulative FDP over all scheduled prefixes.
    Both apply only with valid p-values and the prespecified order. One instance
    owns a single horizon; restarting creates a different statistical family.

    The slope grid uses units of 1 / (rank_denominator * 2**20), as in E159B.
    rank_denominator is a numerical resolution, not a way to improve p-values.
    Provide a full mapping at each close; use 1 for a prespecified abstention.
    """

    def __init__(
        self,
        addresses: Sequence[str],
        periods: int,
        *,
        fleet_budget: float = 0.05,
        fdr: float = 0.05,
        rank_denominator: int = 10_000_000,
    ):
        if isinstance(addresses, (str, bytes)) or not isinstance(addresses, Sequence):
            raise TypeError("addresses must be an ordered sequence of names")
        names = tuple(addresses)
        if not names or any(not isinstance(s, str) or not s.strip() for s in names) or len(set(names)) != len(names):
            raise ValueError("provide distinct, nonempty address names")
        self._names = names
        self._periods = _integer(periods, "periods")
        self._units = _integer(rank_denominator, "rank_denominator") * (1 << 20)
        budget = _probability(fleet_budget, "fleet_budget", positive=True)
        alpha = _probability(fdr, "fdr", positive=True)
        total = len(names) * self._periods
        self._cap = math.floor(budget * self._units / len(names))
        self._scale = 1 << 34
        self._allowed = math.floor(alpha * self._units * self._scale / total)
        self._prefix = [0]
        self._closed = 0
        self._alerts = 0

    @property
    def addresses(self) -> tuple[str, ...]:
        return self._names

    @property
    def periods(self) -> int:
        return self._periods

    @property
    def closed_periods(self) -> int:
        return self._closed

    @property
    def cumulative_alerts(self) -> int:
        return self._alerts

    def _slope(self, i: int) -> int:
        # Rounded-up reciprocals yield a conservative integer charge.
        while len(self._prefix) <= i:
            j = len(self._prefix)
            self._prefix.append(self._prefix[-1] + (self._scale + j - 1) // j)
        lo = 0
        hi = self._cap + 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            k = min(self._cap // mid, i)
            price = mid * self._prefix[k]
            if k < i:
                price += (self._cap - k * mid) * (self._prefix[k + 1] - self._prefix[k])
            if price <= self._allowed:
                lo = mid
            else:
                hi = mid
        return lo

    def close(self, period: int, p_values: Mapping[str, float]) -> tuple[FleetDecision, ...]:
        """Validate one complete, sequentially numbered batch, then advance once."""
        if self._closed == self._periods:
            raise RuntimeError("the prespecified monitoring horizon is complete")
        if _integer(period, "period") != self._closed + 1:
            raise ValueError("period must be the next scheduled period, counting from 1")
        if not isinstance(p_values, Mapping) or set(p_values) != set(self._names):
            raise ValueError("expected exactly one p-value per registered address")
        values = [_up(_probability(p_values[name], "p_value")) for name in self._names]
        issued = self._alerts
        decisions = []
        for j, (name, p) in enumerate(zip(self._names, values, strict=True), start=1):
            i = self._closed * len(values) + j
            units = min(self._cap, self._slope(i) * (1 + issued))
            level = _down(Fraction(units, self._units))
            alert = p < 1 and p <= level and level > 0
            issued += int(alert)
            decisions.append(FleetDecision(self._closed + 1, name, p, level, alert, issued))
        self._closed += 1
        self._alerts = issued
        return tuple(decisions)
