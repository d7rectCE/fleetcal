"""One preassigned experiment per fleet. See E255, E258 and E259 for assumptions."""

import math
from collections.abc import Mapping
from dataclasses import dataclass
from importlib.metadata import version
from itertools import pairwise
from numbers import Real
from typing import Literal

from .deadline import DeadlineMonitor, _FlagStream
from .markov import _bit, _integer, _items, _labels

_Q = 1 / 2000


@dataclass(frozen=True, slots=True)
class PeerReading:
    address: str
    tick: int
    flags: tuple[str, ...]
    p: float
    p_min: float
    available: bool
    alert: bool
    first_alert: int | None


def _log_sum(a, b):
    hi, lo = max(a, b), min(a, b)
    return hi + math.log1p(math.exp(lo - hi))


class _Account:
    def __init__(self, path, capacity):
        self.prev = path[-1]
        self.detectors = _FlagStream()
        self.rows = tuple(bytes(y for x, y in pairwise(path) if x == i) for i in range(2))
        n = [len(row) for row in self.rows]
        p = [(sum(row) + 0.5) / (len(row) + 1) for row in self.rows]
        shift = 0.3 * (1 - p[1] + p[0])
        q = [min(0.9 + 0.1 * a, a + shift) for a in p]
        self.stakes = [(b / (1 - b)) * ((1 - a) / a) for a, b in zip(p, q, strict=True)]
        self.count = [
            max(1, math.floor(0.95 * capacity * max(0.005, v - 0.05) / (720 * min(1.0, v + 0.28))))
            for v in (k / 719 for k in n)
        ]
        self.tapes = None
        self.used = [0, 0]
        self.available = True
        self.log_z = -math.inf
        self.minimum = 1.0
        self.first = None

    def observe(self, name, t, bit, total, size, gamma, c):
        row = self.prev
        flags = self.detectors.flags(bit)
        self.prev = bit
        if self.tapes is not None and self.available:
            start = self.used[row]
            stop = start + self.count[row]
            tape = self.tapes[row]
            if stop > len(tape):
                self.available = False
            else:
                self.used[row] = stop
                total = bit + sum(tape[start:stop])
                size = stop - start + 1
        p = 1.0
        if self.available:
            zeros = max(0, size - total - c)
            upper = 1.0 if not zeros else total / (total + zeros / gamma)
            lam = self.stakes[row]
            if t <= 529:
                self.log_z = _log_sum(self.log_z, 0.0)
            self.log_z += bit * math.log(lam) - math.log1p((lam - 1) * upper)
            log_e = (_log_sum(self.log_z, math.log(529 - t)) if t < 529 else self.log_z) - math.log(529)
            # Round towards silence and never return zero, even on very long runs.
            p = math.exp(max(-700.0, min(0.0, 1.0e-10 - log_e)))
            self.minimum = min(self.minimum, p)
        alert = self.first is None and bool(flags) and p <= _Q
        if alert:
            self.first = t
        return PeerReading(name, t, flags, p, self.minimum, self.available, alert, self.first)


class PeerMonitor:
    """E255 (history) or E258 (synchronous), with groups fixed before data.

    Give a partition of the 100 addresses in a fixed order, or omit it to use
    the entire fleet. History mode requires mutually independent peer histories
    independent of the full null path, with a common Markov law per group.
    It stops permanently on shortage. Synchronous mode requires conditional
    exchangeability or conditional independence with the E258 odds bound
    at every tick. contamination bounds the rogue peers per stratum.
    Do not use data-dependent grouping, fallback or multiple designs per period.
    """

    def __init__(
        self,
        histories: Mapping,
        *,
        design: Literal["history", "synchronous"],
        groups=None,
        gamma: float = 1.0,
        contamination: int = 0,
    ):
        if design not in ("history", "synchronous"):
            raise ValueError("choose history or synchronous")
        if not isinstance(histories, Mapping) or len(histories) != 100:
            raise ValueError("expected 100 ordered histories")
        names = _labels(tuple(histories), "address")
        if groups is None:
            groups = (names,)
        self._groups = tuple(_labels(g, "address") for g in _items(groups, "groups"))
        if any(len(g) < 2 for g in self._groups) or set(
            _labels(tuple(x for g in self._groups for x in g), "address")
        ) != set(names):
            raise ValueError("groups must partition the fleet with at least two members each")
        c = _integer(contamination, "contamination")
        if c < 0 or c >= 100 or (design == "history" and c):
            raise ValueError("only synchronous mode handles 0..99 contaminated peers")
        if isinstance(gamma, bool) or not isinstance(gamma, Real) or not math.isfinite(gamma) or gamma < 1:
            raise ValueError("gamma must be finite and at least one")
        self._gamma = float(gamma)
        self._c = c
        self._sync = design == "synchronous"
        if version("river") != "0.26.1":
            raise ValueError("requires river==0.26.1")
        self._state = {}
        for group in self._groups:
            for name in group:
                path = bytes(_bit(x) for x in _items(histories[name], "history"))
                if len(path) != 720:
                    raise ValueError("each history must have 720 observations")
                self._state[name] = _Account(path, (len(group) - 1) * 719)
            if not self._sync:
                for name in group:
                    self._state[name].tapes = tuple(
                        b"".join(self._state[j].rows[i] for j in group if j != name) for i in range(2)
                    )
        self._tick = 0

    def update(self, tick: int, errors: Mapping) -> dict[str, PeerReading]:
        """Validate a complete tick before advancing any address."""
        t = _integer(tick, "tick")
        if t != self._tick + 1 or t > 720:
            raise ValueError("expected next tick in 1..720")
        if not isinstance(errors, Mapping) or set(errors) != self._state.keys():
            raise ValueError("expected one bit per address")
        bits = {j: _bit(errors[j]) for j in self._state}
        readings = {}
        for group in self._groups:
            totals = [0, 0]
            sizes = [0, 0]
            if self._sync:
                for j in group:
                    row = self._state[j].prev
                    totals[row] += bits[j]
                    sizes[row] += 1
            for j in group:
                a = self._state[j]
                readings[j] = a.observe(j, t, bits[j], totals[a.prev], sizes[a.prev], self._gamma, self._c)
        self._tick = t
        return readings


class CalibratedDeadlineMonitor:
    """E259, initialized once with an independent E259 --fresh JSON record.

    Randomness of calibration is part of the test. The record must be drawn
    before the period, without retries or selection. Super-uniformity is
    marginal over this draw and over the null fleet. The example is invalid
    as a reusable calibration. Structural checks cannot verify independence.
    """

    def __init__(self, histories: Mapping, *, calibration: Mapping, reference_count: int = 99):
        try:
            p = calibration["p_if_release"]
            streams = calibration["streams"]
            seeds = [s["seed"] for s in streams]
            valid = (
                calibration["n"] == 2_000_000
                and len(seeds) == 2
                and len(set(seeds)) == 2
                and all(s["n"] == 1_000_000 for s in streams)
                and not set(seeds).intersection((25911, 25912))
                and type(p) is float
                and 0 < p <= 1
                and calibration["active"] is (p <= _Q)
                and p == min(1.0, max(3.183628656513583e-05, calibration["grid"]["upper"] + 0.08 / 2_000_001))
            )
        except (TypeError, KeyError, IndexError):
            valid = False
        if not valid:
            raise ValueError("expected a fresh E259 calibration record")
        self._p = p
        self._raw = DeadlineMonitor(histories, design="shared", reference_count=reference_count)

    def update(self, address: str, tick: int, error: int) -> PeerReading:
        """p remains at the first crossing value even if calibration vetoed release."""
        reading = self._raw.update(address, tick, error)
        p = self._p if reading.first_alert is not None else 1.0
        active = self._p <= _Q
        return PeerReading(
            address,
            reading.tick,
            reading.flags,
            p,
            p,
            active and reading.threshold is not None,
            active and reading.alert,
            reading.first_alert if active else None,
        )
