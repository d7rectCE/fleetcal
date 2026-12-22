"""One capped proposal using symmetric relative records of detector maxima."""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from collections.abc import Set as AbstractSet
from dataclasses import dataclass
from fractions import Fraction
from typing import Literal

import numpy as np

from fleetcal.panel import _positive, _row


@dataclass(frozen=True)
class RelativeEvidence:
    tail: Fraction
    p_value: Fraction | None


@dataclass(frozen=True)
class RelativeProposal:
    address: str
    record_tick: int
    decision_tick: int
    original_score: float
    adjusted: RelativeEvidence


class RelativeRecordCalibration:
    """Reference rows are complete aligned panels of upper-score maxima.

    Fix positive units outside the bank. None is observed with no eligible
    signal. Formal mode requires joint exchangeability of the full vectors
    of all healthy maxima across roles, including in mixed periods. There
    is no independence requirement within a period. The default yields
    empirical tails only. A single proposal is permitted per entire panel.
    """

    def __init__(
        self,
        addresses: Sequence[str],
        reference: Iterable[Sequence[float | None]],
        *,
        horizon: int,
        units: Sequence[float] | None = None,
        basis: Literal["empirical", "exchangeable_healthy_vectors"] = "empirical",
    ):
        if isinstance(addresses, (str, bytes)) or not isinstance(addresses, Sequence):
            raise TypeError("provide an ordered sequence of addresses")
        names = tuple(addresses)
        if not names or any(not isinstance(n, str) or not n.strip() for n in names) or len(set(names)) != len(names):
            raise ValueError("use distinct nonempty addresses")
        if type(basis) is not str or basis not in ("empirical", "exchangeable_healthy_vectors"):
            raise ValueError("unknown relative-record assumptions")
        if isinstance(reference, (Mapping, AbstractSet)):
            raise TypeError("supply every panel and retain duplicates")
        self._horizon = _positive(horizon, "horizon")
        self._names = names
        self._formal = basis == "exchangeable_healthy_vectors"
        self._units = np.ones(len(names)) if units is None else np.array(_row(units, len(names)))
        if np.any(self._units <= 0):
            raise ValueError("units must be positive")
        rows = [_row(row, len(names)) for row in reference]
        if not rows:
            raise ValueError("supply at least one complete reference panel")
        self._base = self._transform(np.asarray(rows))
        self._max = self._base.max(axis=0)
        # Exclude each historical role; its peers include the live maximum
        # when the test arrives. Duplicate maxima remain in the denominator.
        order = np.sort(self._base, axis=0)
        second = order[-2] if len(rows) > 1 else self._units
        self._rest = np.where(self._base == self._max, second, self._max)
        self._den = len(rows) + 1
        self._ratio(self._base, self._rest)

    @property
    def addresses(self) -> tuple[str, ...]:
        return self._names

    @property
    def horizon(self) -> int:
        return self._horizon

    def _transform(self, values):
        with np.errstate(over="raise"):
            return self._units + np.maximum(values, 0.0)

    @staticmethod
    def _ratio(x, y):
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            return x / y

    def _compare(self, maxima):
        current = self._transform(maxima)
        ratios = self._ratio(current, self._max)
        other = self._ratio(self._base, np.maximum(self._rest, current)).max(axis=1)
        return ratios, other

    def _evidence(self, rank):
        tail = Fraction(int(rank), self._den)
        return RelativeEvidence(tail, tail if self._formal else None)

    def evaluate(self, maxima: Sequence[float | None]) -> dict[str, RelativeEvidence]:
        """Simultaneously adjusted upper tails, one per address at this prefix."""
        raw = np.array(_row(maxima, len(self._names)))
        ratios, other = self._compare(raw)
        ranks = self._den - np.searchsorted(np.sort(other), ratios, side="left")
        return {
            name: self._evidence(r if x > 0 else self._den) for name, x, r in zip(self._names, raw, ranks, strict=True)
        }

    def monitor(self) -> RelativeRecordMonitor:
        return RelativeRecordMonitor(self)


class RelativeRecordMonitor:
    """Evaluate every observed tick at level 0.05. Never issue a second proposal."""

    def __init__(self, calibration: RelativeRecordCalibration):
        self._cal = calibration
        self._maxima = np.full(len(calibration.addresses), -np.inf)
        self._ticks = np.zeros(len(calibration.addresses), dtype=int)
        self._elapsed = 0
        self._proposal = None

    @property
    def proposal(self) -> RelativeProposal | None:
        return self._proposal

    def observe(self, scores: Sequence[float | None]) -> RelativeProposal | None:
        c = self._cal
        if self._elapsed >= c.horizon:
            raise RuntimeError("period already closed")
        row = np.array(_row(scores, len(c.addresses)))
        updated = np.maximum(row, self._maxima)
        ratios, other = c._compare(updated)
        self._elapsed += 1
        self._ticks[row > self._maxima] = self._elapsed
        self._maxima = updated
        if self._proposal is not None or not np.any(updated > 0):
            return None
        j = int(np.argmax(np.where(updated > 0, ratios, -np.inf)))
        rank = 1 + int(np.sum(other >= ratios[j]))
        if 20 * rank > c._den:
            return None
        self._proposal = RelativeProposal(
            c.addresses[j], int(self._ticks[j]), self._elapsed, float(updated[j]), c._evidence(rank)
        )
        return self._proposal

    def evidence(self) -> dict[str, RelativeEvidence]:
        if not self._elapsed:
            raise RuntimeError("no observed ticks")
        return self._cal.evaluate([None if np.isneginf(x) else x for x in self._maxima])
