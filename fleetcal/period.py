"""A fixed-horizon decision for a stream of scores from any frozen detector."""

from bisect import bisect_left, bisect_right
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from functools import lru_cache
from itertools import accumulate
from math import expm1, inf, isfinite, log, log1p, nextafter
from numbers import Real
from operator import index
from typing import Literal

PeriodState = Literal[
    "observing",
    "alarm",
    "no_alarm",
    "insufficient_reference",
    "insufficient_observations",
    "unsupported_regime",
    "unreachable_threshold",
]
NullBasis = Literal["empirical", "exchangeable_maxima", "iid_maxima", "weighted_exchangeable_maxima"]
CalibrationScope = Literal["empirical", "marginal", "calibration_conditional"]


def empirical_tail(ordered_maxima: Sequence[float], maximum: float) -> float:
    """Upper rank of a sorted bank; +inf may be used to probe the rank floor."""
    return (1 + len(ordered_maxima) - bisect_left(ordered_maxima, maximum)) / (len(ordered_maxima) + 1)


def _rank_at_level(level: float, denominator: int) -> int:
    rank = int(level * denominator)
    # Match the floating-point comparison performed by empirical_tail.
    if (rank + 1) / denominator <= level:
        rank += 1
    if rank / denominator > level:
        rank -= 1
    return rank


def strict_threshold(ordered_maxima: Sequence[float], level: float, *, maximum_replacements: int = 0) -> float:
    """Convert rank <= level into score > threshold, including at tied maxima."""
    rank = _rank_at_level(level, len(ordered_maxima) + 1)
    rank = max(0, rank - maximum_replacements)
    return ordered_maxima[-rank] if rank else inf


@lru_cache(maxsize=32)
def conditional_rank_bounds(size: int, delta: float) -> tuple[float, ...]:
    """Bates–Simes upper bounds indexed by the number of reference exceedances.

    Count all complete reference periods in size, including periods with an
    empty maximum. An exceedance includes equality. With probability at least
    1 - delta over an IID bank, these bounds give simultaneous conditional
    control for future null maxima drawn independently from the same law.
    """
    if size < 0:
        raise ValueError("size must be nonnegative")
    if not 0.0 < delta < 1.0:
        raise ValueError("calibration_delta must be strictly between zero and one")
    bounds = [1.0] * (size + 1)
    k = max(1, size // 2)
    log_product = log(delta)
    for offset in range(size - k + 1):
        upper = -expm1(log_product / k)
        # Keep the marginal rank as a lower bound for any admissible delta.
        bounds[offset] = max((offset + 1) / (size + 1), upper)
        i = size - offset
        if i > k:
            log_product += log1p(-k / i)
    return tuple(bounds)


def _weighted_ranks(weights: Sequence[float], test_weight: float) -> tuple[float, ...]:
    """Accumulate exact weight mass and round tails conservatively."""
    ratios = [weight.as_integer_ratio() for weight in (test_weight, *reversed(weights))]
    denominator = max(d for _, d in ratios)
    masses = tuple(accumulate(n * (denominator // d) for n, d in ratios))
    total = masses[-1]
    tails = []
    for mass in masses:
        tail = mass / total
        n, d = tail.as_integer_ratio()
        tails.append(nextafter(tail, 1.0) if n * total < mass * d else tail)
    return tuple(tails)


@dataclass(frozen=True, slots=True)
class PeriodCalibration:
    """Immutable calibration for one score definition and fixed observation policy.

    Supply maxima from distinct, comparable reference periods. The ordinary
    rank requires exchangeable periods for marginal validity. Passing
    calibration_delta requests the Bates–Simes adjustment, whose simultaneous
    conditional guarantee assumes i.i.d. calibration and test maxima.
    Set null_basis only after establishing the corresponding assumption.
    A finite score_upper_bound describes the detector's mathematical limit,
    not the largest score observed in training.
    maximum_replacements bounds the number of replaced reference maxima
    before monitoring. The null assumption then concerns the original clean
    maxima and an unchanged detector fit and test score. This adjustment
    applies to marginal ranks and is separate from calibration_delta.
    reference_weights and test_weight must be fixed before scoring a period.
    The weighted rank is marginally valid when the conditional test role has
    probability proportional to these weights given the unordered set of
    candidate periods. Estimated weights alone do not establish this basis.
    """

    maxima: tuple[float, ...]
    horizon: int
    level: float
    minimum_observations: int = 1
    calibration_delta: float | None = None
    null_basis: NullBasis = "empirical"
    score_upper_bound: float | None = None
    maximum_replacements: int = 0
    reference_weights: tuple[float, ...] | None = field(default=None, repr=False)
    test_weight: float | None = None
    threshold: float = field(init=False)
    _adjustment: tuple[float, ...] | None = field(init=False, repr=False)

    def __init__(
        self,
        maxima: Iterable[float],
        *,
        horizon: int,
        level: float,
        minimum_observations: int = 1,
        calibration_delta: float | None = None,
        null_basis: NullBasis = "empirical",
        score_upper_bound: float | None = None,
        maximum_replacements: int = 0,
        reference_weights: Iterable[float] | None = None,
        test_weight: float | None = None,
    ):
        horizon = index(horizon)
        minimum_observations = index(minimum_observations)
        level = float(level)
        if not 1 <= minimum_observations <= horizon:
            raise ValueError("minimum_observations must be between 1 and horizon")
        if not 0.0 < level < 1.0:
            raise ValueError("level must be strictly between zero and one")
        if null_basis not in ("empirical", "exchangeable_maxima", "iid_maxima", "weighted_exchangeable_maxima"):
            raise ValueError("unknown null_basis")
        if (reference_weights is None) != (test_weight is None):
            raise ValueError("reference_weights and test_weight must be supplied together")
        if null_basis == "weighted_exchangeable_maxima" and reference_weights is None:
            raise ValueError("weighted_exchangeable_maxima requires reference_weights and test_weight")
        values = tuple(map(float, maxima))
        maximum_replacements = index(maximum_replacements)
        if not 0 <= maximum_replacements <= len(values):
            raise ValueError("maximum_replacements must be between zero and the reference size")
        if maximum_replacements and calibration_delta is not None:
            raise ValueError("maximum_replacements is only supported without calibration_delta")
        if not all(map(isfinite, values)):
            raise ValueError("calibration maxima must be finite")
        adjustment = None
        ordered_weights = None
        if reference_weights is None:
            ordered = tuple(sorted(values))
        else:
            if maximum_replacements or calibration_delta is not None:
                raise ValueError("weighted ranks cannot be combined with maximum_replacements or calibration_delta")
            if null_basis not in ("empirical", "weighted_exchangeable_maxima"):
                raise ValueError("weighted ranks require an empirical or weighted_exchangeable_maxima null_basis")
            ordered_pairs = sorted(zip(values, map(float, reference_weights), strict=True))
            ordered = tuple(value for value, _ in ordered_pairs)
            ordered_weights = tuple(weight for _, weight in ordered_pairs)
            test_weight = float(test_weight)
            if not isfinite(test_weight) or test_weight <= 0:
                raise ValueError("test_weight must be finite and positive")
            if not all(isfinite(weight) and weight >= 0 for weight in ordered_weights):
                raise ValueError("reference_weights must be finite and nonnegative")
            adjustment = _weighted_ranks(ordered_weights, test_weight)
        if score_upper_bound is not None:
            score_upper_bound = float(score_upper_bound)
            if not isfinite(score_upper_bound) or (ordered and ordered[-1] > score_upper_bound):
                raise ValueError("score_upper_bound must be finite and at least every calibration maximum")
        if calibration_delta is not None:
            calibration_delta = float(calibration_delta)
            if not 0.0 < calibration_delta < 1.0:
                raise ValueError("calibration_delta must be strictly between zero and one")
            adjustment = conditional_rank_bounds(len(ordered), calibration_delta)
        if adjustment is not None:
            ranks_under_level = bisect_right(adjustment, level)
            threshold = ordered[-ranks_under_level] if ranks_under_level else inf
        else:
            threshold = strict_threshold(ordered, level, maximum_replacements=maximum_replacements)
        object.__setattr__(self, "maxima", ordered)
        object.__setattr__(self, "horizon", horizon)
        object.__setattr__(self, "level", level)
        object.__setattr__(self, "minimum_observations", minimum_observations)
        object.__setattr__(self, "calibration_delta", calibration_delta)
        object.__setattr__(self, "null_basis", null_basis)
        object.__setattr__(self, "score_upper_bound", score_upper_bound)
        object.__setattr__(self, "maximum_replacements", maximum_replacements)
        object.__setattr__(self, "reference_weights", ordered_weights)
        object.__setattr__(self, "test_weight", test_weight)
        object.__setattr__(self, "_adjustment", adjustment)
        object.__setattr__(self, "threshold", threshold)

    @property
    def rank_floor(self) -> float:
        """Smallest rank before accounting for a physical score limit."""
        if self._adjustment is not None:
            return self._adjustment[0]
        return (1 + self.maximum_replacements) / (len(self.maxima) + 1)

    @property
    def minimum_tail(self) -> float:
        """Smallest attainable tail respecting the declared score limit."""
        return self.rank_floor if self.score_upper_bound is None else self.tails(self.score_upper_bound)[0]

    @property
    def scope(self) -> CalibrationScope:
        if self.null_basis == "empirical":
            return "empirical"
        if self.null_basis == "iid_maxima" and self.calibration_delta is not None:
            return "calibration_conditional"
        return "marginal"

    def tails(self, maximum: float) -> tuple[float, float]:
        """Return both tails for a finite maximum or -inf for a complete empty period."""
        if not isinstance(maximum, Real) or not maximum < inf:
            raise ValueError("maximum must be finite or -inf for an empty period")
        if self.score_upper_bound is not None and maximum > self.score_upper_bound:
            raise ValueError("maximum exceeds calibration.score_upper_bound")
        rank_index = len(self.maxima) - bisect_left(self.maxima, maximum)
        rank_tail = (rank_index + 1) / (len(self.maxima) + 1)
        if self._adjustment is not None:
            return self._adjustment[rank_index], rank_tail
        tail = min(1.0, (rank_index + 1 + self.maximum_replacements) / (len(self.maxima) + 1))
        return tail, rank_tail


@dataclass(frozen=True, slots=True)
class PeriodResult:
    status: PeriodState
    horizon: int
    elapsed: int
    observations: int
    calibration_periods: int
    level: float
    tail: float | None
    crossing_at: int | None
    alarm_at: int | None
    rank_tail: float | None
    calibration_delta: float | None
    calibration_scope: CalibrationScope
    p_value: float | None
    regime: str | None = None
    maximum_replacements: int = 0


class PeriodMonitor:
    """Consume one detector score per scheduled tick.

    Use None for a missing observation. The caller owns detector initialization
    and missing-input behavior. Ticks in the public result are one-based.
    """

    __slots__ = ("_calibration", "alarm_at", "crossing_at", "elapsed", "maximum", "observations")

    def __init__(self, calibration: PeriodCalibration):
        self._calibration = calibration
        self.reset()

    @property
    def calibration(self) -> PeriodCalibration:
        return self._calibration

    def reset(self) -> None:
        """Start a fresh period with the same calibration."""
        self.elapsed = 0
        self.observations = 0
        self.maximum = -inf
        self.crossing_at = None
        self.alarm_at = None

    def observe(self, score: float | None) -> bool:
        """Return True once, when crossing and observed coverage are both satisfied."""
        calibration = self.calibration
        if self.elapsed == calibration.horizon:
            raise RuntimeError("period is closed; reset before supplying the next tick")
        if score is not None:
            score = float(score)
            if not isfinite(score):
                raise ValueError("score must be finite; use None for a missing observation")
            if calibration.score_upper_bound is not None and score > calibration.score_upper_bound:
                raise ValueError("score exceeds calibration.score_upper_bound")
        self.elapsed += 1
        if score is not None:
            self.observations += 1
            if score > self.maximum:
                self.maximum = score
                if self.crossing_at is None and score > calibration.threshold:
                    self.crossing_at = self.elapsed
        if (
            self.crossing_at is not None
            and self.alarm_at is None
            and self.observations >= calibration.minimum_observations
        ):
            self.alarm_at = self.elapsed
            return True
        return False

    def result(self) -> PeriodResult:
        """Return the shared result. The running tail is descriptive before a decision."""
        calibration = self.calibration
        if self.alarm_at is not None:
            status = "alarm"
        elif calibration.level < calibration.rank_floor:
            status = "insufficient_reference"
        elif calibration.score_upper_bound is not None and calibration.threshold >= calibration.score_upper_bound:
            status = "unreachable_threshold"
        elif self.elapsed < calibration.horizon:
            status = "observing"
        elif self.observations < calibration.minimum_observations:
            status = "insufficient_observations"
        else:
            status = "no_alarm"
        tail, rank_tail = calibration.tails(self.maximum) if self.observations and calibration.maxima else (None, None)
        scope = calibration.scope
        return PeriodResult(
            status,
            calibration.horizon,
            self.elapsed,
            self.observations,
            len(calibration.maxima),
            calibration.level,
            tail,
            self.crossing_at,
            self.alarm_at,
            rank_tail,
            calibration.calibration_delta,
            scope,
            tail if scope != "empirical" and self.observations >= calibration.minimum_observations else None,
            maximum_replacements=calibration.maximum_replacements,
        )
