"""Calibrate one terminal score among full periods in the same fixed context.

A context can use information available at close when applied identically to
every period. Its rule must be frozen before viewing calibration and test
scores. Filtering only one side is invalid. No automatic pooling or retries.
"""

from __future__ import annotations

from bisect import bisect_left
from collections.abc import Iterable, Mapping
from collections.abc import Set as AbstractSet
from dataclasses import dataclass
from fractions import Fraction
from typing import Literal

from fleetcal.panel import _score


def _context(key: str) -> str:
    if type(key) is not str or not key.strip():
        raise ValueError("use a nonempty context label, never a missing value")
    return key


@dataclass(frozen=True)
class ContextRank:
    """One diagnostic rank. With no matches its conservative value is one."""

    context: str
    matches: int
    rank: int
    p_value: Fraction | None

    @property
    def tail(self) -> Fraction:
        return Fraction(self.rank, self.matches + 1)

    @property
    def floor(self) -> Fraction:
        return Fraction(1, self.matches + 1)


class ContextRankCalibration:
    """Single score per closed period, e.g. an address or prespecified fleet max.

    Keep all duplicates. None means a fully observed period without eligible flags. A formal
    p-value requires exchangeability of the healthy scores within the
    selected context conditional on its membership, after training.
    This is a marginal result over the bank and current period. The default
    reports only a diagnostic rank and size, without asserting a null law.
    """

    __slots__ = ("_groups", "_reviewed")

    def __init__(
        self,
        references: Iterable[tuple[str, float | None]],
        *,
        basis: Literal["empirical", "exchangeable_within_context"] = "empirical",
    ):
        if type(basis) is not str or basis not in ("empirical", "exchangeable_within_context"):
            raise ValueError("unknown context assumption")
        if isinstance(references, (Mapping, AbstractSet)):
            raise TypeError("provide all reference periods without deduplication")
        groups: dict[str, list[float]] = {}
        for label, score in references:
            groups.setdefault(_context(label), []).append(_score(score))
        if not groups:
            raise ValueError("at least one full reference period is required")
        self._groups = {name: tuple(sorted(scores)) for name, scores in groups.items()}
        self._reviewed = basis == "exchangeable_within_context"

    def evaluate(self, context: str, score: float | None) -> ContextRank:
        """Return the rank within the query's context, counting ties against rejection."""
        group = self._groups.get(_context(context), ())
        rank = 1 + len(group) - bisect_left(group, _score(score))
        p = Fraction(rank, len(group) + 1) if self._reviewed else None
        return ContextRank(context, len(group), rank, p)
