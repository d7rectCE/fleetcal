"""One full-horizon p-value from interleaved runs of extreme detector scores."""

from __future__ import annotations

from bisect import bisect_left
from collections.abc import Iterable, Mapping, Sequence
from collections.abc import Set as AbstractSet
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from numbers import Integral
from typing import Literal

from fleetcal.panel import _positive
from fleetcal.phases import PhaseCalibration, _path


@lru_cache(maxsize=2048)
def _run(n: int, length: int, hit: int, size: int) -> Fraction:
    """Exact probability of a run of length or longer in n Bernoulli trials."""
    if length <= 0:
        return Fraction(1)
    if length > n:
        return Fraction(0)
    # Counts of no-run paths. A first run ending here follows a failure
    # then exactly length successes, except at the first possible endpoint.
    no = [size**i for i in range(length)]
    weight = hit**length
    no.append(size**length - weight)
    for t in range(length + 1, n + 1):
        no.append(size * no[-1] - (size - hit) * weight * no[t - length - 1])
    return 1 - Fraction(no[n], size**n)


@dataclass(frozen=True)
class RunEvidence:
    longest: int
    tail: Fraction
    p_value: Fraction | None


class InterleavedRunCalibration:
    """One local test per period. Data order: period, scheduled block, address.

    For a healthy address the null ranks at a given block must be valid.
    Ranks in each stride class must be mutually independent, accounting for
    the random bank. Other classes and addresses need not be independent.
    Freeze stride and hit rank before calibration. A missing log is invalid.
    None denotes an observed block without a qualifying score. Repeated
    prefix checks use the same full horizon. Report just one p per address.
    """

    __slots__ = ("_formal", "_hit", "_ref", "_stride")

    def __init__(
        self,
        addresses: Sequence[str],
        reference: Iterable[Iterable[Sequence[float | None]]],
        *,
        stride: int,
        hit_rank: int = 1,
        basis: Literal["empirical", "independent_within_stride"] = "empirical",
    ):
        if isinstance(reference, (Mapping, AbstractSet)):
            raise TypeError("preserve reference periods and their multiplicities")
        if type(basis) is not str or basis not in ("empirical", "independent_within_stride"):
            raise ValueError("use empirical or justify independent_within_stride")
        self._stride = _positive(stride, "stride")
        self._hit = _positive(hit_rank, "hit_rank")
        self._ref = PhaseCalibration(addresses, reference, required=1)
        if self._stride > self.blocks or self._hit > self.periods:
            raise ValueError("stride or hit rank exceeds the available grid")
        self._formal = basis == "independent_within_stride"

    @property
    def addresses(self) -> tuple[str, ...]:
        return self._ref.addresses

    @property
    def blocks(self) -> int:
        return self._ref.blocks

    @property
    def periods(self) -> int:
        return self._ref.periods

    def tail_at_length(self, length: int) -> Fraction:
        """Full-horizon upper tail, also used for preliminary prefix evidence."""
        if isinstance(length, bool):
            raise TypeError("require an integer length")
        if isinstance(length, Integral) and length == 0:
            return Fraction(1)
        length = _positive(length, "length")
        n, extra = divmod(self.blocks, self._stride)
        if length > n + bool(extra):
            raise ValueError("length unattainable on this grid")
        bound = (self._stride - extra) * _run(n, length, self._hit, self.periods + 1)
        if extra:
            bound += extra * _run(n + 1, length, self._hit, self.periods + 1)
        return min(Fraction(1), bound)

    def evaluate(self, scores: Iterable[Sequence[float | None]], *, prefix: bool = False) -> dict[str, RunEvidence]:
        if type(prefix) is not bool:
            raise TypeError("prefix must be boolean")
        path = _path(scores, len(self.addresses))
        if not 1 <= len(path) <= self.blocks or (not prefix and len(path) != self.blocks):
            raise ValueError("need a complete period or an explicitly marked nonempty prefix")
        result = {}
        for j, name in enumerate(self.addresses):
            runs = [0] * self._stride
            best = 0
            for i, row in enumerate(path):
                rank = self.periods + 1 - bisect_left(self._ref._ordered[i][j], row[j])
                group = i % self._stride
                runs[group] = runs[group] + 1 if rank <= self._hit else 0
                best = max(best, runs[group])
            tail = self.tail_at_length(best)
            result[name] = RunEvidence(best, tail, tail if self._formal else None)
        return result

    def p_values(self, scores: Iterable[Sequence[float | None]]) -> dict[str, Fraction]:
        """One close in the preregistered plan. Only available in the justified mode."""
        if not self._formal:
            raise ValueError("formal p-values require justified within-stride independence")
        return {key: value.tail for key, value in self.evaluate(scores).items()}
