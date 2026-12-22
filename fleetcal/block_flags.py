"""Exact block permutation ranks at River flags. See docs/one-method.md."""

from __future__ import annotations

from fractions import Fraction
from math import comb

from fleetcal.block_tail import best_tail
from fleetcal.live import DETECTOR_NAMES, _harmonic_upper, _vector
from fleetcal.native import _river_detector
from fleetcal.online import _integer, _up


def _plan(horizon, block):
    h = _integer(horizon, "horizon")
    length = _integer(block, "block")
    m, remainder = divmod(h, length)
    if remainder:
        raise ValueError("длина блока должна делить горизонт без остатка")
    return m, m * (m + 1) // 2


def resolution(*, horizon=720, block=1, models=100, periods=1, deadline=192):
    """Best possible resolution by a deadline in the first period, ignoring the flag gate."""
    m, windows = _plan(horizon, block)
    k = _integer(models, "models")
    periods = _integer(periods, "periods")
    d = _integer(deadline, "deadline")
    if d > horizon:
        raise ValueError("срок должен быть не больше горизонта")
    level = Fraction(1, 20 * k * periods)

    # Any width w<=n<=m has at most C(m+n,n) labelled subsets.
    def floor(n):
        return min(Fraction(1), Fraction(windows, comb(m + n, n)))

    lo, hi = 0, m + 1
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if floor(mid) <= level:
            hi = mid
        else:
            lo = mid
    current = floor(d // int(block))
    return {
        "block": int(block),
        "windows": windows,
        "earliest_tick": hi * int(block) if hi <= m else None,
        "reachable": current <= level,
        "p_floor": _up(current),
        "level": _up(level),
    }


class BlockFlags:
    """One frozen reference and T prescheduled periods of the same length.

    Exchangeability of the reference and null test block sums, separately for
    each model-period pair, is a model assumption, never estimated by the API.
    Calls contain one entire synchronous observation vector in reference order.
    """

    def __init__(self, references, *, block=1, periods=1, confirm_every=None):
        if (
            not isinstance(references, dict)
            or not references
            or any(not isinstance(k, str) or not k.strip() for k in references)
        ):
            raise ValueError("нужна опора для каждого адреса")
        self._names = tuple(references)
        columns = [_vector(col, "reference") for col in references.values()]
        self._horizon = len(columns[0])
        if any(len(col) != self._horizon for col in columns):
            raise ValueError("опоры должны иметь одну длину")
        self._m, self._windows = _plan(self._horizon, block)
        self._block = int(block)
        self._confirm = None if confirm_every is None else _integer(confirm_every, "confirm_every")
        if self._confirm and (self._confirm > self._horizon or self._confirm % self._block):
            raise ValueError("шаг подтверждения должен быть кратен блоку и не превышать период")
        self._periods = _integer(periods, "periods")
        self._refs = [
            tuple(sum(col[i : i + self._block]) for i in range(0, self._horizon, self._block)) for col in columns
        ]
        self._issued = 0
        self._period = 0
        self._open()

    @property
    def addresses(self):
        return self._names

    @property
    def complete(self):
        return self._period == self._periods and self._tick == self._horizon

    @property
    def level(self):
        return self._level

    def _open(self):
        self._period += 1
        self._tick = 0
        k = len(self._names)
        j = 1 + k * (self._period - 1)
        harmonic = sum(Fraction(1, i) for i in range(1, j + 1)) if j <= 4096 else _harmonic_upper(j)
        self._level = min(Fraction(1, 20 * k), Fraction(1 + self._issued, 20 * k * self._periods) / harmonic)
        self._used = set()
        self._last = {}
        self._totals = [list(r) for r in self._refs]
        self._pending = [0] * k
        self._detectors = [{d: _river_detector(d) for d in DETECTOR_NAMES} for _ in self._names]

    def _reading(self, i, flags):
        n = self._tick // self._block
        values = self._totals[i]
        raw, width = best_tail(values, n) if n else (Fraction(1), 0)
        p = min(Fraction(1), self._windows * raw)
        if i in self._used:
            reason = "model_slot_used"
        elif not n:
            reason = "no_completed_block"
        elif p > self._level:
            reason = "above_level"
        else:
            reason = "review"
            self._issued += 1
            self._used.add(i)
        end = n * self._block
        return {
            "period": self._period,
            "tick": self._tick,
            "address": self._names[i],
            "flags": flags,
            "trigger": "flag" if flags else "confirmation",
            "last_flag_tick": self._last[i][0],
            "last_detectors": list(self._last[i][1]),
            "basis": "exchangeable_block_error_totals",
            "block": self._block,
            "windows": self._windows,
            "start": end - width * self._block + 1 if width else None,
            "end": end if width else None,
            "recent_errors": sum(values[-width:]) if width else None,
            "previous_errors": sum(values[:-width]) if width else None,
            "previous_observations": (len(values) - width) * self._block if width else None,
            "raw_tail": str(raw) if width else None,
            "p_value": _up(p),
            "exact_p": str(p),
            "level": _up(self._level),
            "exact_level": str(self._level),
            "alert": reason == "review",
            "reason": reason,
        }

    def update(self, losses, *, period, tick):
        """Return every flag and any scheduled check of an unconfirmed flag.

        A flag permits checks on the fixed grid up to period close. A later
        flag updates attribution only. All checks use the same period budget.
        """
        if self.complete:
            raise ValueError("план уже завершён")
        if _integer(period, "period") != self._period or _integer(tick, "tick") != self._tick + 1:
            raise ValueError(f"ожидается период {self._period}, такт {self._tick + 1}")
        bits = _vector(losses, "losses")
        if len(bits) != len(self._names):
            raise ValueError("ожидается один факт на каждую модель")
        self._tick += 1
        result = []
        for i, bit in enumerate(bits):
            self._pending[i] += bit
            if self._tick % self._block == 0:
                self._totals[i].append(self._pending[i])
                self._pending[i] = 0
            flags = []
            for name, detector in self._detectors[i].items():
                detector.update(bit)
                if detector.drift_detected:
                    flags.append(name)
            if flags:
                self._last[i] = (self._tick, tuple(flags))
            if flags or (self._confirm and self._tick % self._confirm == 0 and i in self._last and i not in self._used):
                result.append(self._reading(i, flags))
        if self._tick == self._horizon and not self.complete:
            self._open()
        return result
