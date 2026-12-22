"""Conservative full-period calibration of a score observed at River flags."""

from bisect import bisect_left
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from itertools import accumulate
from math import inf, isfinite, nextafter, sqrt
from numbers import Real

from numpy import bool_, timedelta64
from numpy.ma import MaskedArray
from river import drift

_WINDOWS = (8, 16, 32, 64, 128)
_MIN_PRIOR = 8
_DETECTORS = ("adwin", "ddm", "ph")


def _is_real_scalar(value: object) -> bool:
    return isinstance(value, (int, float, bool_, Decimal, Real)) and not isinstance(value, timedelta64)


def _bits(path: Iterable[int]) -> list[int]:
    if isinstance(path, MaskedArray):
        raise TypeError("a period or prefix cannot be a masked array")
    bits = list(path)
    if not bits or any(not _is_real_scalar(bit) or bit not in (0, 1) for bit in bits):
        raise ValueError("a period or prefix must contain at least one bit and only 0 or 1")
    return list(map(int, bits))


def _prefix_score(totals: Sequence[int]) -> float:
    tick = len(totals) - 1
    score = 0.0
    for window in _WINDOWS:
        prior = tick - window
        if prior < _MIN_PRIOR:
            break
        previous = totals[prior]
        recent = totals[-1] - previous
        difference = recent * prior - previous * window
        if difference > 0:
            score = max(score, 2 * difference / sqrt(prior * window * tick))
    return score


def flag_score(history: Iterable[int]) -> float:
    """Score excess recent losses against the disjoint preceding prefix.

    Take the maximum positive standardized mean difference across the last
    8, 16, 32, 64 and 128 bits, using at least eight preceding bits and the
    Bernoulli variance bound 1/4. The score is zero before any window fits.
    """
    return _prefix_score(list(accumulate(_bits(history), initial=0)))


def _river_detector(detector: str):
    if detector == "adwin":
        return drift.ADWIN()
    if detector == "ddm":
        return drift.binary.DDM()
    if detector == "ph":
        return drift.PageHinkley(mode="up", threshold=8, delta=0.01)
    raise ValueError(f"detector must be one of {_DETECTORS}")


def _flag_events(bits: Sequence[int], detector: str) -> Iterator[tuple[int, float]]:
    """Yield one-based flag times and scores for a validated complete path."""
    state = _river_detector(detector)
    update = state.update
    totals = [0]
    for tick, bit in enumerate(bits, 1):
        update(bit)
        if state.drift_detected:
            for value in bits[len(totals) - 1 : tick]:
                totals.append(totals[-1] + value)
            yield tick, _prefix_score(totals)


@dataclass(frozen=True, slots=True)
class NativeBank:
    """Frozen bank of maxima over real flags from equally long binary periods.

    A rank is marginally valid for the period under joint exchangeability of
    the complete null query and bank periods. A bank supplied without this
    assumption gives an empirical tail estimate.
    """

    detector: str
    horizon: int
    _maxima: tuple[float, ...]

    @classmethod
    def fit(cls, paths: Iterable[Iterable[int]], detector: str) -> "NativeBank":
        """Replay a fresh, unmodified River detector on each reference period."""
        if detector not in _DETECTORS:
            raise ValueError(f"detector must be one of {_DETECTORS}")
        if isinstance(paths, MaskedArray):
            raise TypeError("reference periods cannot be a masked array")
        maxima = []
        horizon = 0
        for path in paths:
            bits = _bits(path)
            if not horizon:
                horizon = len(bits)
            if len(bits) != horizon:
                raise ValueError("all reference periods must have the same horizon")
            maxima.append(max((score for _, score in _flag_events(bits, detector)), default=-inf))
        if not maxima:
            raise ValueError("provide at least one reference period")
        return cls(detector, horizon, tuple(sorted(maxima)))

    @property
    def size(self) -> int:
        """The number of reference periods, including those with no flags."""
        return len(self._maxima)

    def _tail_count(self, score: float) -> int:
        if not _is_real_scalar(score):
            raise ValueError("a query flag score must be a finite real scalar")
        try:
            score = float(score)
        except (OverflowError, ValueError) as error:
            raise ValueError("a query flag score must be finite") from error
        if not isfinite(score):
            raise ValueError("a query flag score must be finite")
        return 1 + self.size - bisect_left(self._maxima, score)

    def tail_fraction(self, score: float) -> Fraction:
        """Return the exact plus-one upper rank of a finite flag score."""
        return Fraction(self._tail_count(score), self.size + 1)

    def tail(self, score: float) -> float:
        """Return the plus-one upper rank of a finite flag score, rounded up."""
        numerator = self._tail_count(score)
        denominator = self.size + 1
        tail = numerator / denominator
        float_numerator, float_denominator = tail.as_integer_ratio()
        if float_numerator * denominator < numerator * float_denominator:
            return nextafter(tail, 1.0)
        return tail
