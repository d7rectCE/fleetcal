"""Adaptive issue count for exchangeable panels. This research rule is opt-in."""

from bisect import bisect_left
from collections.abc import Mapping, Sequence
from fractions import Fraction
from math import isfinite
from numbers import Integral, Real

import numpy as np


def _positive(value):
    if isinstance(value, (bool, np.timedelta64)) or not isinstance(value, Integral) or value < 1:
        raise ValueError("use a positive integer")
    return int(value)


def _score(value):
    if isinstance(value, (bool, np.timedelta64)) or not isinstance(value, Real):
        raise TypeError("flag scores must be real scalars")
    try:
        x = float(value)
    except OverflowError as exc:
        raise ValueError("score out of range") from exc
    if not isfinite(x) or (isinstance(value, Integral) and int(x) != int(value)) or x != value:
        raise ValueError("use a finite score exactly representable in binary64")
    return x


def _sequence(items):
    if isinstance(items, (str, bytes, bytearray, np.ma.MaskedArray)) or not isinstance(items, (Sequence, np.ndarray)):
        raise TypeError("use an ordered, complete, unmasked sequence")
    return tuple(items)


def _count(ordered, x):
    return len(ordered) - bisect_left(ordered, x)


class Panel:
    """One finite period of aligned native flags, with joint ranks and a separate issue rule.

    Each reference entry must be a complete period maximum or None for a
    fully observed address with no flag. In empirical mode the gate simulates
    the same choices, but issued is always false and p-values are withheld.
    """

    def __init__(self, addresses, history, *, horizon, basis="empirical"):
        self.horizon = _positive(horizon)
        names = _sequence(addresses)
        if not names or not all(isinstance(s, str) and s.strip() for s in names) or len(set(names)) != len(names):
            raise ValueError("provide a nonempty ordered set of named addresses")
        if basis not in ("empirical", "exchangeable_dominating_panels"):
            raise ValueError("unknown calibration basis")
        self.reviewed = basis == "exchangeable_dominating_panels"
        self.order = {a: i for i, a in enumerate(names)}
        local = {a: [] for a in names}
        fleet = []
        all_scores = []
        rows = _sequence(history)
        if not rows:
            raise ValueError("no complete historical panels")
        for raw in rows:
            row = _sequence(raw)
            if len(row) != len(names):
                raise ValueError("one maximum per address is required")
            seen = []
            for a, x in zip(names, row, strict=True):
                if x is not None:
                    score = _score(x)
                    local[a].append(score)
                    seen.append(score)
            if seen:
                fleet.append(max(seen))
                all_scores.extend(seen)
        self.denominator = len(rows) + 1
        self.units = self.denominator // 20
        self._local = {a: tuple(sorted(values)) for a, values in local.items()}
        self._fleet = tuple(sorted(fleet))
        self._all = tuple(sorted(all_scores))
        self._peaks = {}
        self.tick = 0

    def observe(self, tick, flags):
        """One mapping per tick. No missing ticks and no re-issue of earlier applications."""
        if _positive(tick) != self.tick + 1 or tick > self.horizon:
            raise ValueError("missing, repeated or out-of-period tick")
        if not isinstance(flags, Mapping) or any(a not in self.order for a in flags):
            raise ValueError("provide a mapping of known addresses to flag scores")
        scores = {a: _score(x) for a, x in flags.items()}
        for a, s in scores.items():
            if a in self._peaks:
                self._peaks[a] = max(self._peaks[a], s)
        events = []
        for a in sorted(scores, key=lambda a: (-scores[a], self.order[a])):
            s = scores[a]
            local_rank = Fraction(1 + _count(self._local[a], s), self.denominator)
            fleet_rank = Fraction(1 + _count(self._fleet, s), self.denominator)
            minimum = min(self._peaks.values(), default=s)
            charge = None
            candidate = a not in self._peaks
            if candidate:
                minimum = min(minimum, s)
                charge = len(self._peaks) + 1 + _count(self._all, minimum)
            accepted = candidate and charge <= self.units
            if accepted:
                self._peaks[a] = s
            events.append(
                {
                    "address": a,
                    "score": s,
                    "local_rank": local_rank,
                    "fleet_rank": fleet_rank,
                    "p_fleet": fleet_rank if self.reviewed else None,
                    "issued": self.reviewed and accepted,
                    "would_issue": accepted,
                    "reason": "repeat" if not candidate else ("admitted" if accepted else "budget"),
                    "charge": charge,
                    "budget_units": self.units,
                    "minimum": minimum,
                }
            )
        self.tick += 1
        return events
