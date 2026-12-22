"""One fixed-window MAE hypothesis shared by any number of external flags.

The rank is marginal under the shifted exchangeable endpoint model in
docs/research/architecture-720/t5.md. A missing slot is final. No backfill.
"""

from bisect import bisect_left
from fractions import Fraction


def _number(value):
    if isinstance(value, bool):
        raise TypeError("expected a nonnegative finite number")
    try:
        x = Fraction(str(value))
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError("expected a nonnegative finite number") from exc
    if x < 0:
        raise ValueError("negative loss or tolerance")
    return x


class MAETolerance:
    """One stream, one period, fixed banks, one action at most.

    Give every required regime a bank of final healthy MAEs. Use one instance
    per address with a quota chosen before monitoring. A period of H positions
    includes all missing positions explicitly as None. Feed the union of flags
    for this single hypothesis as one boolean at each position.
    """

    def __init__(self, banks, *, horizon, minimum, quota, tolerance):
        if type(horizon) is not int or type(minimum) is not int or not 1 <= minimum <= horizon:
            raise ValueError("require 1 <= minimum <= horizon")
        self.q = _number(quota)
        if not 0 < self.q < 1:
            raise ValueError("quota must be in (0,1)")
        self.delta = _number(tolerance)
        if not isinstance(banks, dict) or not banks or not all(isinstance(k, str) and k for k in banks):
            raise ValueError("name every required regime")
        self._banks = {}
        for name, rows in banks.items():
            if isinstance(rows, (str, bytes, dict)):
                raise TypeError("expected a sequence of reference MAEs")
            self._banks[name] = sorted(_number(x) for x in rows)
        self.insufficient = tuple(k for k, a in self._banks.items() if (len(a) + 1) * self.q < 1)
        self.h = horizon
        self.minimum = minimum
        self.position = self.count = 0
        self.total = Fraction()
        self.issued = False

    def update(self, loss, *, flag):
        if self.position >= self.h:
            raise ValueError("period closed")
        if type(flag) is not bool:
            raise ValueError("flag must be boolean")
        if loss is not None:
            self.total += _number(loss)
            self.count += 1
        self.position += 1
        ready = self.count >= self.minimum
        bound = self.total / (self.count + self.h - self.position) if self.count else Fraction()
        p = (
            max(Fraction(len(a) + 1 - bisect_left(a, bound - self.delta), len(a) + 1) for a in self._banks.values())
            if ready
            else Fraction(1)
        )
        crossed = ready and not self.insufficient and p <= self.q
        alert = crossed and flag and not self.issued
        self.issued |= alert
        return {
            "position": self.position,
            "observations": self.count,
            "lower_mae": str(bound) if self.count else None,
            "quota": str(self.q),
            "p_period": str(p),
            "flag": flag,
            "confirmed": bool(crossed and flag),
            "alert": bool(alert),
            "status": "insufficient_reference"
            if self.insufficient
            else "insufficient_observations"
            if not ready
            else "issued"
            if alert
            else "already_issued"
            if self.issued
            else "no_flag"
            if not flag
            else "not_confirmed",
            "insufficient_regimes": list(self.insufficient),
        }
