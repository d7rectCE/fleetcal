"""One exact-rank test per address and complete period of scheduled blocks.

The independent option is only valid if the healthy address's phase ranks
are mutually independent, including calibration randomness, after training.
Disjoint timestamps, marginal exchangeability or a detector reset alone
do not establish this. Dependence across addresses and periods is allowed.
"""

from __future__ import annotations

from bisect import bisect_left
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from fractions import Fraction
from functools import lru_cache
from math import comb
from typing import Literal

from fleetcal.panel import _positive, _row

PhaseBasis = Literal["empirical", "exchangeable_phases", "independent_ranks"]


@lru_cache(maxsize=4096)
def _tail(rank: int, n: int, blocks: int, required: int, independent: bool) -> Fraction:
    if not independent:
        return min(Fraction(1), Fraction(blocks * rank, required * n))
    numerator = sum(comb(blocks, j) * rank**j * (n - rank) ** (blocks - j) for j in range(required, blocks + 1))
    return Fraction(numerator, n**blocks)


def _path(rows, k: int) -> tuple[tuple[float, ...], ...]:
    if isinstance(rows, (Mapping, set, frozenset)):
        raise TypeError("provide ordered phase rows")
    return tuple(_row(row, k) for row in rows)


@dataclass(frozen=True, init=False)
class PhaseCalibration:
    """Reference input order: periods, phases, addresses. Query: phases, addresses.

    Use the same frozen detector and observation rule in calibration and
    evaluation. Each entry is a complete phase maximum, or None for a
    fully observed phase with no eligible signal. Never omit empty phases.
    For either formal mode, every healthy address must have valid ranks in
    each phase, even in the presence of drift elsewhere in the fleet.
    """

    addresses: tuple[str, ...]
    periods: int
    blocks: int
    required: int
    basis: PhaseBasis
    _ordered: tuple = field(repr=False)

    def __init__(
        self,
        addresses: Sequence[str],
        reference_maxima: Iterable[Iterable[Sequence[float | None]]],
        *,
        required: int,
        basis: PhaseBasis = "empirical",
    ):
        if isinstance(addresses, (str, bytes)) or not isinstance(addresses, Sequence):
            raise TypeError("provide an ordered sequence of addresses")
        names = tuple(addresses)
        if not names or any(not isinstance(s, str) or not s.strip() for s in names) or len(set(names)) != len(names):
            raise ValueError("provide distinct nonempty addresses")
        if type(basis) is not str or basis not in ("empirical", "exchangeable_phases", "independent_ranks"):
            raise ValueError("unknown phase assumption")
        if isinstance(reference_maxima, Mapping):
            raise TypeError("provide complete reference periods")
        required = _positive(required, "required")
        paths = [_path(path, len(names)) for path in reference_maxima]
        if not paths or required > len(paths[0]) or any(len(p) != len(paths[0]) for p in paths):
            raise ValueError("need matching nonempty periods with at least the required number of phases")
        ordered = tuple(
            tuple(tuple(sorted(col)) for col in zip(*phase, strict=True)) for phase in zip(*paths, strict=True)
        )
        object.__setattr__(self, "addresses", names)
        object.__setattr__(self, "periods", len(paths))
        object.__setattr__(self, "blocks", len(paths[0]))
        object.__setattr__(self, "required", required)
        object.__setattr__(self, "basis", basis)
        object.__setattr__(self, "_ordered", ordered)

    def tail_at_rank(self, rank: int) -> Fraction:
        """Map a one-based order statistic of phase ranks to its exact upper tail."""
        r = _positive(rank, "rank")
        if r > self.periods + 1:
            raise ValueError("rank outside the calibration grid")
        return _tail(r, self.periods + 1, self.blocks, self.required, self.basis == "independent_ranks")

    def tails(self, maxima: Iterable[Sequence[float | None]]) -> dict[str, Fraction]:
        """Diagnostic tails, using the dependence-robust rule by default."""
        query = _path(maxima, len(self.addresses))
        if len(query) != self.blocks:
            raise ValueError("submit exactly one complete period with all scheduled phases")
        result = {}
        for j, name in enumerate(self.addresses):
            ranks = sorted(
                self.periods + 1 - bisect_left(col[j], row[j]) for col, row in zip(self._ordered, query, strict=True)
            )
            result[name] = self.tail_at_rank(ranks[self.required - 1])
        return result

    def p_values(self, maxima: Iterable[Sequence[float | None]]) -> dict[str, Fraction]:
        """Exact inputs for one close of a separately prespecified DualBudgetMonitor."""
        if self.basis == "empirical":
            raise ValueError("formal p-values require justified phase assumptions")
        return self.tails(maxima)
