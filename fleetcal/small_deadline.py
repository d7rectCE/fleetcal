"""One period of E260. Fix groups before data and draw one independent calibration.

See docs/research/hidden-onset/small.md for the model and scope of the guarantee.
"""

import itertools
import math
from bisect import bisect_right
from dataclasses import dataclass
from importlib.metadata import version

from fleetcal.deadline import _FlagStream
from fleetcal.markov import _bit, _integer, _labels, _text

_EDGES = (1.0, 1.005, 1.01, 1.02, 1.04, 1.08, 1.16, 1.32, 1.64, 2.28, 3.56, 6.12, 11.24, 21.48, 41.96, 82.92)
_RATIO = (41 / 47, 3.0, 11 / 17, 39 / 33)
_LOG = tuple(math.log(v) for v in (0.939 / 0.94, 0.061 / 0.06, 0.336 / 0.34, 0.664 / 0.66))
_DECAY = tuple(math.exp(-i / 13) for i in range(721))


@dataclass(frozen=True)
class Decision:
    address: str
    tick: int
    flags: tuple[str, ...]
    p: float
    strength: float | None
    candidate: bool
    alert: bool


class _Target:
    def __init__(self, last, bank):
        self.prev = last
        self.counts = bank[:]
        self.detectors = _FlagStream()
        self.tick = 0
        self.lr = 1.0
        self.weights = []
        self.mass = 0.0
        self.strength = None
        self.p = 1.0

    def observe(self, x, pvalues):
        edge = 2 * self.prev + x
        j = self.tick
        if j < 529:
            self.mass += 1 / self.lr
            self.weights.append(_DECAY[j] / self.lr)
        self.lr *= _RATIO[edge]
        self.prev = x
        self.counts[edge] += 1
        self.tick += 1
        flags = self.detectors.flags(x)
        if not flags or self.strength is not None:
            return flags, False
        a, b, c, d = self.counts
        if not c + d or not a + b or c + d > 0.3 * sum(self.counts):
            return flags, False
        u, v = b / (a + b), d / (c + d)
        if not (0.03 <= u <= 0.10 and 0.50 <= v <= 0.80):
            return flags, False
        prof = math.fsum(
            n * math.log(r)
            for n, r in zip(self.counts, ((1 - u) / 0.94, u / 0.06, (1 - v) / 0.34, v / 0.66), strict=True)
        )
        mix = (self.mass * self.lr + max(529 - self.tick, 0)) / 529
        if math.exp(prof) / mix > 0.08:
            return flags, False
        dscore = math.fsum(self.weights[max(j - 191, 0) :]) * self.lr * _DECAY[191] / _DECAY[j] / 529
        linear = math.fsum(n * l for n, l in zip(self.counts, _LOG, strict=True))
        z = dscore * math.exp(-linear - 0.045 * prof) / 106.5
        if z < 1:
            return flags, False
        self.strength = z
        self.p = pvalues[bisect_right(_EDGES, z) - 1]
        return flags, True


class SmallDeadlineMonitor:
    """Require an independently generated pre-period table. No retry after veto."""

    def __init__(self, histories, groups, calibration):
        names = _labels(tuple(histories), "address")
        pool = tuple(tuple(g) for g in groups)
        if (
            len(names) != 100
            or len(pool) != 5
            or any(len(g) != 20 for g in pool)
            or set(itertools.chain.from_iterable(pool)) != set(names)
        ):
            raise ValueError("fixed partition of 100 addresses into groups of 20 required")
        if version("river") != "0.26.1":
            raise ValueError("requires River 0.26.1")
        try:
            p = tuple(calibration["tail"])
            valid = (
                calibration["design"] == "E260"
                and calibration["n"] == 800000
                and type(calibration["seed"]) is int
                and calibration["seed"] >= 0
                and calibration["seed"] not in (26021, 26022)
                and len(p) == len(_EDGES)
                and all(type(v) is float and 0.08 / 800001 <= v <= 1 for v in p)
                and tuple(sorted(p, reverse=True)) == p
            )
        except (TypeError, KeyError):
            valid = False
        if not valid:
            raise ValueError("expected one independent fresh E260 calibration")
        self.table = p
        self.targets = {}
        for group in pool:
            total = [0] * 4
            lasts = {}
            for name in group:
                path = bytes(_bit(x) for x in histories[name])
                if len(path) != 720:
                    raise ValueError("need 720 history bits")
                for a, b in itertools.pairwise(path):
                    total[2 * a + b] += 1
                lasts[name] = path[-1]
            for name in group:
                self.targets[name] = _Target(lasts[name], total)

    def update(self, address, tick, error):
        name = _text(address, "address")
        if name not in self.targets:
            raise ValueError("unknown address")
        obj = self.targets[name]
        t = _integer(tick, "tick")
        if t != obj.tick + 1 or t > 720:
            raise ValueError("expected next tick in 1..720")
        flags, first = obj.observe(_bit(error), self.table)
        return Decision(name, t, flags, obj.p, obj.strength, first, first and obj.p <= 0.0005)
