"""Experimental E249/E251 confirmation of binary error flags in a single period.

The raw scores are not p-values. Read experiments/E251-shared-null/README.md
before interpreting any alarm. The input is ordered and has no calendar gaps
in fact numbers. No automatic retraining, fallback between designs or reset.
"""

import itertools
import math
from collections.abc import Mapping
from dataclasses import dataclass
from importlib.metadata import version
from typing import Literal

from .markov import _bit, _integer, _labels, _text
from .robust_markov import _Charts

_A = (0.06, 0.66)
_RATIO = (41 / 47, 3.0, 11 / 17, 39 / 33)
_SIZE = (56500, 9000)
_SIGMA = tuple(math.sqrt(p * (1 - p) / m) for p, m in zip(_A, _SIZE, strict=True))
_CHARTS = frozenset(("cusum", "zmax"))
_DECAY = tuple(math.exp(-i / 10) for i in range(721))


@dataclass(frozen=True, slots=True)
class DeadlineReading:
    address: str
    tick: int
    flags: tuple[str, ...]
    threshold: float | None
    score: float
    mixture: float
    guard: float | None
    alert: bool
    first_alert: int | None


def _bank(histories, reference_count=99):
    tapes = {}
    for address, path in histories.items():
        rows = bytearray(), bytearray()
        for state, out in itertools.pairwise(path):
            rows[state].append(out)
        tapes[address] = rows
    thresholds = {}
    for target in histories:
        peers = list(itertools.islice((rows for name, rows in tapes.items() if name != target), reference_count))
        z = []
        for i, size in enumerate(_SIZE):
            data = b"".join(rows[i] for rows in peers)
            if len(data) < size:
                break
            z.append((sum(data[:size]) / size - _A[i]) / _SIGMA[i])
        if len(z) < 2 or max(map(abs, z)) > 3.8:
            thresholds[target] = None
        else:
            x, y = z
            k = round(10 * (0.22 * x + 0.205 * y + 0.013 * (x * x + y * y - 2)))
            thresholds[target] = 91 * math.exp(k / 10)
    return thresholds


def _guard(counts, mixture):
    value = 0.0
    for i, base in enumerate(_A):
        a, b = counts[2 * i : 2 * i + 2]
        if a + b:
            p = min(base + 8 * _SIGMA[i], max(base - 8 * _SIGMA[i], b / (a + b)))
            value += a * math.log((1 - p) / (1 - base)) + b * math.log(p / base)
    return 1.3 * math.exp(value) / mixture


class _FlagStream:
    def __init__(self):
        from river import drift

        self.detectors = (
            ("adwin", drift.ADWIN()),
            ("ddm", drift.binary.DDM()),
            ("ph", drift.PageHinkley(mode="up", threshold=8, delta=0.01)),
        )
        self.charts = _Charts()

    def flags(self, bit):
        flags = []
        for name, detector in self.detectors:
            detector.update(bit)
            if detector.drift_detected:
                flags.append(name)
        self.charts, hits = self.charts.advance(bit, _CHARTS)
        return tuple(flags) + hits


class _Stream(_FlagStream):
    def __init__(self, last):
        super().__init__()
        self.prev = last
        self.tick = 0
        self.first = None
        self.counts = [0] * 4
        self.lr = 1.0
        self.past = 0.0
        self.front = []
        self.back = []
        self.back_sum = 0.0

    def advance(self, bit):
        # A two-stack queue avoids subtracting two almost equal prefix sums.
        j = self.tick
        if j >= 192:
            if not self.front:
                total = 0.0
                while self.back:
                    total += self.back.pop()
                    self.front.append(total)
                self.back_sum = 0.0
            self.front.pop()
        if j < 529:
            self.past += 1 / self.lr
            term = _DECAY[j] / self.lr
            self.back.append(term)
            self.back_sum += term
        edge = 2 * self.prev + bit
        self.lr *= _RATIO[edge]
        self.counts[edge] += 1
        self.prev = bit
        self.tick += 1
        mix = (self.past * self.lr + max(0, 529 - self.tick)) / 529
        active = self.back_sum + (self.front[-1] if self.front else 0.0)
        score = active * self.lr * (_DECAY[191] / _DECAY[j]) / 529
        return self.flags(bit), score, mix


class DeadlineMonitor:
    """One history per address, in a fixed order chosen before observing bits.

    shared uses the first reference_count other histories (99 by default),
    allowing an unknown common Markov null with independent histories.
    E256 studies the effect of taking a fixed prefix. No data-based selection.
    known_A assumes the E249 local null.
    A None threshold means the address abstains for the whole period.
    Pass all observations exactly once, in order from tick 1 to 720.
    """

    def __init__(self, histories: Mapping, *, design: Literal["known_A", "shared"], reference_count: int = 99):
        if design not in ("known_A", "shared"):
            raise ValueError("choose known_A or shared before the period")
        reference_count = _integer(reference_count, "reference_count")
        if not 1 <= reference_count <= 99 or (design == "known_A" and reference_count != 99):
            raise ValueError("only shared accepts a fixed prefix of 1..99 peers")
        if not isinstance(histories, Mapping) or len(histories) != 100:
            raise ValueError("expected 100 ordered histories")
        names = _labels(tuple(histories), "address")
        data = {name: bytes(_bit(x) for x in histories[name]) for name in names}
        if any(len(x) != 720 for x in data.values()):
            raise ValueError("expected 720 history bits per address")
        if version("river") != "0.26.1":
            raise ValueError("E249/E251 require river==0.26.1")
        self._shared = design == "shared"
        self._thresholds = _bank(data, reference_count) if self._shared else dict.fromkeys(names, 90.0)
        self._streams = {name: _Stream(bits[-1]) for name, bits in data.items()}

    @property
    def thresholds(self) -> dict[str, float | None]:
        return self._thresholds.copy()

    def update(self, address: str, tick: int, error: int) -> DeadlineReading:
        """Observe a single new bit. Only the first accepted crossing emits alert=True."""
        _text(address, "address")
        if address not in self._streams:
            raise ValueError("unknown address")
        stream = self._streams[address]
        tick = _integer(tick, "tick")
        if tick > 720 or tick != stream.tick + 1:
            raise ValueError("expected the next tick within 1..720")
        flags, score, mix = stream.advance(_bit(error))
        threshold = self._thresholds[address]
        guard = _guard(stream.counts, mix) if self._shared else None
        alert = (
            stream.first is None
            and bool(flags)
            and threshold is not None
            and score >= threshold
            and (guard is None or guard <= 0.07)
        )
        if alert:
            stream.first = tick
        return DeadlineReading(address, tick, flags, threshold, score, mix, guard, alert, stream.first)
