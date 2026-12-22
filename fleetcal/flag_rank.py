"""Rank a real River flag against complete, aligned periods of the whole fleet."""

from __future__ import annotations

from bisect import bisect_left
from fractions import Fraction
from math import inf

from fleetcal.live import DETECTOR_NAMES, _harmonic_upper, _vector
from fleetcal.native import _flag_events, _river_detector, flag_score
from fleetcal.online import _integer, _up


def _peak(bits):
    # All detectors share one external measure of growth at the time of a flag.
    return max((s for name in DETECTOR_NAMES for _, s in _flag_events(bits, name)), default=-inf)


def _rank(bank, score):
    return Fraction(1 + len(bank) - bisect_left(bank, score), 1 + len(bank))


class FlagRank:
    """One fleet slot per period, with an optional assertion of exchangeability.

    history maps each address to B consecutive full periods. Order defines the
    final tiebreaker. In a mixed fleet, the whole subvector of healthy maxima
    must remain exchangeable across the history and each queried period.
    An empirical rank alone never opens a slot. See docs/quick.md.
    """

    def __init__(self, history, *, horizon=720, periods=1, assume_exchangeable=False):
        self._horizon = _integer(horizon, "horizon")
        self._periods = _integer(periods, "periods")
        if type(assume_exchangeable) is not bool:
            raise TypeError("assume_exchangeable must be boolean")
        self._formal = assume_exchangeable
        if (
            not isinstance(history, dict)
            or not history
            or any(not isinstance(a, str) or not a.strip() for a in history)
        ):
            raise ValueError("history must map nonempty addresses to observations")
        self._addresses = tuple(history)
        columns = [_vector(col, "history") for col in history.values()]
        size = len(columns[0])
        if size % self.horizon or any(len(col) != size for col in columns):
            raise ValueError("provide complete, equally long histories for all addresses")
        self._size = size // self.horizon
        peaks = [[_peak(col[t : t + self.horizon]) for t in range(0, size, self.horizon)] for col in columns]
        self._local = list(map(sorted, peaks))
        self._fleet = sorted(map(max, zip(*peaks, strict=True)))
        self._harmonic = Fraction()
        self._issued = 0
        self._period = 0
        self._open()

    @property
    def horizon(self):
        return self._horizon

    @property
    def periods(self):
        return self._periods

    @property
    def formal(self):
        return self._formal

    @property
    def size(self):
        return self._size

    @property
    def addresses(self):
        return self._addresses

    def _open(self):
        self._period += 1
        self._tick = 0
        self._used = False
        # At most t-1 slots before period t. No credit for the current period.
        if self._period <= 4096:
            self._harmonic += Fraction(1, self._period)
        else:
            self._harmonic = _harmonic_upper(self._period)
        self._level = min(Fraction(1, 20), Fraction(1 + self._issued, 20 * self.periods) / self._harmonic)
        self._detectors = [{d: _river_detector(d) for d in DETECTOR_NAMES} for _ in self.addresses]
        self._prefix = [[] for _ in self.addresses]

    @property
    def required_history(self):
        """Least B at this period's frozen cutoff, ignoring ties and power."""
        return (self._level.denominator - 1) // self._level.numerator

    @property
    def complete(self):
        return self._period == self.periods and self._tick == self.horizon

    def update(self, losses, *, period, tick):
        """One synchronous vector. Validate the entire vector before advancing."""
        if self.complete:
            raise ValueError("plan exhausted")
        if _integer(period, "period") != self._period or _integer(tick, "tick") != self._tick + 1:
            raise ValueError(f"expected period {self._period}, tick {self._tick + 1}")
        bits = _vector(losses, "losses")
        if len(bits) != len(self.addresses):
            raise ValueError("one observation required for every address")
        self._tick += 1
        readings = []
        for i, bit in enumerate(bits):
            self._prefix[i].append(bit)
            flags = []
            for name, state in self._detectors[i].items():
                state.update(bit)
                if state.drift_detected:
                    flags.append(name)
            if not flags:
                continue
            score = flag_score(self._prefix[i])
            local = _rank(self._local[i], score)
            fleet = _rank(self._fleet, score)
            if not self.formal:
                reason = "empirical_only"
            elif self.size < self.required_history:
                reason = "insufficient_history"
            elif self._used:
                reason = "fleet_slot_used"
            elif fleet > self._level:
                reason = "above_level"
            else:
                reason = "eligible"
            readings.append(
                {
                    "address": self.addresses[i],
                    "period": self._period,
                    "tick": self._tick,
                    "flags": flags,
                    "score": score,
                    "local_rank": str(local),
                    "fleet_rank": str(fleet),
                    "local_p": _up(local) if self.formal else None,
                    "p_value": _up(fleet) if self.formal else None,
                    "level": _up(self._level),
                    "exact_level": str(self._level),
                    "reason": reason,
                    "alert": False,
                }
            )
        eligible = [r for r in readings if r["reason"] == "eligible"]
        if eligible:
            selected = max(eligible, key=lambda r: r["score"])
            for r in eligible:
                r["alert"] = r is selected
                r["reason"] = "review" if r is selected else "fleet_slot_used"
            self._issued += 1
            self._used = True
        if self._tick == self.horizon and not self.complete:
            self._open()
        return readings
