"""Local River observations and one scheduled decision per address, at close.

The fixed-bank scale assumes iid reference endpoints, independent of a
potential null endpoint of the same law. It does not validate these assumptions.
"""

from bisect import bisect_left
from collections.abc import Mapping, Sequence
from copy import copy
from dataclasses import asdict
from fractions import Fraction
from math import isfinite, nextafter

from scipy.stats import beta

from .online import DualBudgetMonitor
from .score_loss import ScoreLoss, detector


class ProtectedRanks:
    """Predeclared simultaneous upper tail bounds for one reference bank."""

    def __init__(self, size: int, ranks: Sequence[int], *, error: float):
        if type(size) is not int or size < 1:
            raise ValueError("positive bank size required")
        self.ranks = tuple(ranks)
        if (
            not self.ranks
            or any(type(r) is not int or not 1 <= r <= size for r in self.ranks)
            or tuple(sorted(set(self.ranks))) != self.ranks
        ):
            raise ValueError("ranks must be strictly increasing positions in the bank")
        if not 0 < error < 1:
            raise ValueError("invalid bank error allocation")
        self.size = size
        tail = error / len(self.ranks)
        values = []
        for r in self.ranks:
            u = float(beta.isf(tail, r, size + 1 - r))
            if not isfinite(u) or tail == 0:
                raise ValueError("unrepresentable confidence bound")
            values.append(min(1.0, nextafter(max(u, r / (size + 1)), 1.0)))
        self.upper = tuple(values)

    def protect(self, rank: Fraction) -> float:
        """Map an exact upper rank including ties to the next protected position."""
        if not isinstance(rank, Fraction) or not 0 < rank <= 1:
            raise ValueError("expected exact positive upper rank")
        place = rank * (self.size + 1)
        if place.denominator != 1:
            raise ValueError("rank does not belong to this bank")
        i = bisect_left(self.ranks, place.numerator)
        return self.upper[i] if i < len(self.ranks) else 1.0


class FleetReview:
    """Reuse fixed ScoreLoss banks; reserve 'alert' for the fleet controller.

    Each entry in banks is a pristine ScoreLoss. Multiple addresses can use
    the same bank by name when justified by their common null distribution.
    Supply a fresh instance only for a new prespecified family.
    """

    def __init__(
        self,
        addresses: Mapping[str, str],
        banks: Mapping[str, ScoreLoss],
        periods: int,
        *,
        ranks: Sequence[int],
        bank_error: float = 0.05,
    ):
        self._plan = dict(addresses)
        self._monitor = DualBudgetMonitor(tuple(self._plan), periods)
        if set(self._plan.values()) != set(banks) or not 0 < bank_error < 1:
            raise ValueError("expected exactly the scheduled banks and valid bank error")
        self._banks = {}
        self._scales = {}
        for key, source in banks.items():
            if not isinstance(source, ScoreLoss) or source.t != 0:
                raise ValueError("use fresh ScoreLoss banks")
            bank = copy(source)
            for attr in ("means", "scores"):
                arr = getattr(source, attr).copy()
                arr.flags.writeable = False
                setattr(bank, attr, arr)
            if bank.q != Fraction(1, 20 * len(self._plan)):
                raise ValueError("construct ScoreLoss with streams equal to fleet size and default quota")
            self._banks[key] = bank
            self._scales[key] = ProtectedRanks(len(bank.means), ranks, error=bank_error / len(banks))
        if len({s.horizon for s in banks.values()}) != 1:
            raise ValueError("all scheduled periods must have the same length")
        self._start()

    def _start(self):
        self._streams = {}
        self._last = {}
        for name, key in self._plan.items():
            stream = copy(self._banks[key])
            stream.ph = detector()
            self._streams[name] = stream

    def _check(self, period):
        if self._monitor.closed_periods == self._monitor.periods:
            raise RuntimeError("plan complete")
        if type(period) is not int or period != self._monitor.closed_periods + 1:
            raise ValueError("expected next scheduled period")

    def update(self, period: int, address: str, t: int, loss: float) -> dict:
        self._check(period)
        stream = self._streams[address]
        if type(t) is not int or t != stream.t + 1:
            raise ValueError("duplicate or missing time step")
        event = stream.update(loss)
        self._last[address] = event
        return {"period": period, "address": address, **event, "scope": "local"}

    def close(self, period: int) -> list[dict]:
        self._check(period)
        if any(s.t != s.horizon for s in self._streams.values()):
            raise ValueError("incomplete period")
        inputs = {}
        for name, key in self._plan.items():
            record = self._last[name]
            rank = Fraction(record["p_mae_period"])
            inputs[name] = self._scales[key].protect(rank) if record["first_flag"] is not None else 1.0
        output = []
        for decision in self._monitor.close(period, inputs):
            name = decision.address
            record = self._last[name]
            scale = self._scales[self._plan[name]]
            output.append(
                {
                    **asdict(decision),
                    "scope": "fleet",
                    "first_flag": record["first_flag"],
                    "first_local_review": record["first_review"],
                    "p_mae_period": record["p_mae_period"],
                    "min_protected_p": scale.upper[0],
                    "reachable_at_level": scale.upper[0] <= decision.level and scale.upper[0] < 1,
                }
            )
        if period < self._monitor.periods:
            self._start()
        return output
