"""One exact sum-of-rank-scores test on prescheduled blocks of a period.

The block ranks of a healthy address must be mutually independent, including
the reference sample, and marginally superuniform after training. Time blocks
alone cannot establish these assumptions. The result is a marginal p-value,
not a conditional guarantee for the particular observed reference sample.
"""

from __future__ import annotations

from bisect import bisect_left
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from collections.abc import Set as AbstractSet
from dataclasses import dataclass, field
from fractions import Fraction
from functools import lru_cache
from numbers import Integral
from statistics import NormalDist
from typing import Literal

from fleetcal.panel import _positive
from fleetcal.phases import PhaseCalibration, _path


@lru_cache(maxsize=32)
def _points(bins: int) -> tuple[int, ...]:
    normal = NormalDist()
    return tuple(round(-4 * normal.inv_cdf((r + 0.5) / bins)) for r in range(bins))


@lru_cache(maxsize=16)
def _law(bins: int, blocks: int) -> tuple[int, tuple[int, ...]]:
    """Smallest sum and exact inclusive tail counts, including gaps in support."""
    points = _points(bins)
    low = min(points)
    counts = Counter(p - low for p in points)
    distribution = [1]
    width = max(counts)
    for _ in range(blocks):
        combined = [0] * (len(distribution) + width)
        for offset, weight in counts.items():
            for i, count in enumerate(distribution):
                combined[i + offset] += count * weight
        distribution = combined
    for i in range(len(distribution) - 2, -1, -1):
        distribution[i] += distribution[i + 1]
    return blocks * low, tuple(distribution)


@dataclass(frozen=True, init=False)
class SumRankCalibration:
    """Combine fixed block maxima at one close, using a discrete null law.

    Reference order is period, block, address. Keep all duplicate periods.
    Only fully observed empty
    blocks may be None. The number of bins must divide the number of ranks.
    Adjacent ranks are grouped before assigning integer normal scores.
    In empirical mode only tails() diagnostics are available.
    """

    _reference: PhaseCalibration = field(repr=False)
    bins: int
    basis: Literal["empirical", "independent_ranks"]

    def __init__(
        self,
        addresses: Sequence[str],
        reference_maxima: Iterable[Iterable[Sequence[float | None]]],
        *,
        bins: int | None = None,
        basis: Literal["empirical", "independent_ranks"] = "empirical",
    ):
        if type(basis) is not str or basis not in ("empirical", "independent_ranks"):
            raise ValueError("use empirical or justify independent_ranks")
        if isinstance(reference_maxima, (Mapping, AbstractSet)):
            raise TypeError("provide all reference periods without deduplication")
        ref = PhaseCalibration(addresses, reference_maxima, required=1)
        n = ref.periods + 1
        size = n if bins is None else _positive(bins, "bins")
        if size < 2 or n % size:
            raise ValueError("bins must divide the number of ranks and be at least two")
        object.__setattr__(self, "_reference", ref)
        object.__setattr__(self, "bins", size)
        object.__setattr__(self, "basis", basis)

    @property
    def addresses(self) -> tuple[str, ...]:
        return self._reference.addresses

    @property
    def blocks(self) -> int:
        return self._reference.blocks

    @property
    def periods(self) -> int:
        return self._reference.periods

    def score_at_rank(self, rank: int) -> int:
        """Point value at the original one-based upper-tail rank."""
        rank = _positive(rank, "rank")
        n = self.periods + 1
        if rank > n:
            raise ValueError("rank outside the calibration grid")
        return _points(self.bins)[(rank - 1) // (n // self.bins)]

    def tail_at_score(self, score: int) -> Fraction:
        """Exact probability of reaching at least score under independent uniform ranks."""
        if isinstance(score, bool) or not isinstance(score, Integral):
            raise TypeError("score must be an integer")
        lo, counts = _law(self.bins, self.blocks)
        i = int(score) - lo
        if i >= len(counts):
            return Fraction(0)
        return Fraction(counts[max(i, 0)], counts[0])

    def scores(self, maxima: Iterable[Sequence[float | None]]) -> dict[str, int]:
        query = _path(maxima, len(self.addresses))
        if len(query) != self.blocks:
            raise ValueError("provide all scheduled blocks of one complete period")
        return {
            name: sum(
                self.score_at_rank(self.periods + 1 - bisect_left(col[j], row[j]))
                for col, row in zip(self._reference._ordered, query, strict=True)
            )
            for j, name in enumerate(self.addresses)
        }

    def tails(self, maxima: Iterable[Sequence[float | None]]) -> dict[str, Fraction]:
        """Diagnostic tail areas under the independent-ranks reference law."""
        return {name: self.tail_at_score(score) for name, score in self.scores(maxima).items()}

    def p_values(self, maxima: Iterable[Sequence[float | None]]) -> dict[str, Fraction]:
        if self.basis != "independent_ranks":
            raise ValueError("formal p-values require justified independent phase ranks")
        return self.tails(maxima)
