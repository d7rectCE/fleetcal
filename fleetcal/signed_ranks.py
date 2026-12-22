"""One-sided sums of signed ranks for a prespecified, symmetric null."""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from collections.abc import Set as AbstractSet
from dataclasses import dataclass, field
from fractions import Fraction
from math import isfinite
from typing import Literal

from fleetcal.phases import _path
from fleetcal.ranksums import SumRankCalibration


def _observed(rows, k):
    period = _path(rows, k)
    if any(not isfinite(x) for row in period for x in row):
        raise ValueError("require a signed value for every block, without flag selection")
    return period


def _augment(reference, k):
    # For query x, comparing against zero has the same outcome as comparing
    # against -x. A synthetic all-zero row represents that one comparison.
    zeros = None
    for rows in reference:
        period = _observed(rows, k)
        if zeros is None:
            zeros = ((0.0,) * k,) * len(period)
        yield period
        yield tuple(tuple(-x for x in row) for row in period)
    if zeros is not None:
        yield zeros


@dataclass(frozen=True, init=False)
class SymmetricRankCalibration:
    """Upper-tail rank against both signs of each reference and the query's mirror.

    After training, assume exchangeable magnitudes for each block. The test
    sign must be fair given all those magnitudes when nonzero, and the signed
    ranks across blocks must be mutually independent for every healthy address.
    Finite complete scores centered on a fixed null zero only. No flag censoring.
    The exact marginal rank grid has 2*(m+1) points, not twice as many samples.
    """

    _cal: SumRankCalibration = field(repr=False)
    basis: Literal["empirical", "independent_symmetric_ranks"]

    def __init__(
        self,
        addresses: Sequence[str],
        reference_maxima: Iterable[Iterable[Sequence[float]]],
        *,
        bins: int | None = None,
        basis: Literal["empirical", "independent_symmetric_ranks"] = "empirical",
    ):
        if type(basis) is not str or basis not in ("empirical", "independent_symmetric_ranks"):
            raise ValueError("use empirical or justify independent_symmetric_ranks")
        if isinstance(reference_maxima, (Mapping, AbstractSet)):
            raise TypeError("provide all reference periods without deduplication")
        if not isinstance(addresses, Sequence):
            raise TypeError("provide an ordered sequence of addresses")
        cal = SumRankCalibration(addresses, _augment(reference_maxima, len(addresses)), bins=bins)
        object.__setattr__(self, "_cal", cal)
        object.__setattr__(self, "basis", basis)

    @property
    def addresses(self) -> tuple[str, ...]:
        return self._cal.addresses

    @property
    def periods(self) -> int:
        return (self._cal.periods - 1) // 2

    @property
    def blocks(self) -> int:
        return self._cal.blocks

    @property
    def bins(self) -> int:
        return self._cal.bins

    def score_at_rank(self, rank: int) -> int:
        return self._cal.score_at_rank(rank)

    def tail_at_score(self, score: int) -> Fraction:
        return self._cal.tail_at_score(score)

    def scores(self, maxima: Iterable[Sequence[float]]) -> dict[str, int]:
        return self._cal.scores(_observed(maxima, len(self.addresses)))

    def tails(self, maxima: Iterable[Sequence[float]]) -> dict[str, Fraction]:
        return {name: self.tail_at_score(value) for name, value in self.scores(maxima).items()}

    def p_values(self, maxima: Iterable[Sequence[float]]) -> dict[str, Fraction]:
        if self.basis != "independent_symmetric_ranks":
            raise ValueError("formal p-values require justified independent symmetric ranks")
        return self.tails(maxima)
