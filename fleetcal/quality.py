"""Reuse whole-period rank calibration with nonnegative model losses."""

from collections import deque
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from fractions import Fraction
from math import isfinite
from operator import index
from statistics import mean
from typing import Literal

from fleetcal.period import PeriodCalibration, PeriodMonitor, PeriodResult

Loss = float | None


@dataclass(frozen=True, slots=True)
class LossPathPolicy:
    """A fixed calendar and coverage rule for mean loss.

    Missing observations use None and still advance the clock. A review can
    use the cumulative mean or the mean within the latest window of scheduled
    ticks, with the minimum applied to the chosen span. Reference
    periods and live periods follow exactly the same rule.

    With closing_mean_bound, each review uses a lower bound on the final
    mean. It assumes at most one completed loss per tick and requires a
    review at the horizon. Calibrate this mode on complete reference paths.
    """

    horizon: int
    review_ticks: tuple[int, ...]
    minimum_targets: int
    loss_upper_bound: float | None
    window_ticks: int | None
    closing_mean_bound: bool

    def __init__(
        self,
        horizon: int,
        review_ticks: Iterable[int],
        *,
        minimum_targets: int = 1,
        loss_upper_bound: float | None = None,
        window_ticks: int | None = None,
        closing_mean_bound: bool = False,
    ):
        horizon = index(horizon)
        minimum_targets = index(minimum_targets)
        ticks = tuple(index(tick) for tick in review_ticks)
        if not ticks or tuple(sorted(set(ticks))) != ticks or not 1 <= ticks[0] <= ticks[-1] <= horizon:
            raise ValueError("review ticks must be unique, increasing and inside the period")
        if not 1 <= minimum_targets <= ticks[-1]:
            raise ValueError("minimum_targets must be attainable at a review tick")
        if closing_mean_bound and (ticks[-1] != horizon or window_ticks is not None):
            raise ValueError("closing_mean_bound requires a review at the horizon and no rolling window")
        if window_ticks is not None:
            window_ticks = index(window_ticks)
            if not minimum_targets <= window_ticks <= horizon:
                raise ValueError("window_ticks must support minimum_targets and fit inside the period")
        if loss_upper_bound is not None:
            loss_upper_bound = float(loss_upper_bound)
            if not isfinite(loss_upper_bound) or loss_upper_bound < 0:
                raise ValueError("loss_upper_bound must be finite and nonnegative")
        object.__setattr__(self, "horizon", horizon)
        object.__setattr__(self, "review_ticks", ticks)
        object.__setattr__(self, "minimum_targets", minimum_targets)
        object.__setattr__(self, "loss_upper_bound", loss_upper_bound)
        object.__setattr__(self, "window_ticks", window_ticks)
        object.__setattr__(self, "closing_mean_bound", closing_mean_bound)

    def scores(self, losses: Iterable[Loss]) -> Iterator[Loss]:
        """Replay one complete reference period, including its unavailable ticks."""
        path = _LossPath(self)
        for loss in losses:
            yield path.observe(loss)
        if path.elapsed != self.horizon:
            raise ValueError("reference path must contain exactly horizon ticks")

    def calibrate(
        self,
        reference_losses: Iterable[Iterable[Loss]],
        *,
        level: float,
        null_basis: Literal["empirical", "exchangeable_maxima"] = "empirical",
    ) -> "LossPathCalibration":
        """Calibrate one model on distinct, comparable reference periods.

        Use exchangeable_maxima only when the complete period rule, including
        its missingness and any upstream filtering, supports that assumption.
        A rank cannot establish its own null basis.
        """
        if null_basis not in ("empirical", "exchangeable_maxima"):
            raise ValueError("unknown loss-path null basis")
        # The adjustment treats every unavailable reference as potentially larger.
        # The finite placeholder keeps its place in the calendar denominator.
        maxima = [
            max((score for score in self.scores(row) if score is not None), default=-1.0) for row in reference_losses
        ]
        usable = sum(maximum >= 0 for maximum in maxima)
        period = PeriodCalibration(
            maxima,
            horizon=self.horizon,
            level=level,
            null_basis=null_basis,
            maximum_replacements=len(maxima) - usable,
            score_upper_bound=self.loss_upper_bound,
        )
        return LossPathCalibration(self, period, len(maxima), usable)


class _LossPath:
    def __init__(self, policy: LossPathPolicy):
        self.policy = policy
        self.review_ticks = frozenset(policy.review_ticks)
        self.elapsed = 0
        self.targets = 0
        self.mean = 0.0
        self.integral_total: int | None = 0
        self.recent: deque[Loss] | None = deque(maxlen=policy.window_ticks) if policy.window_ticks is not None else None
        # Sum the exact binary values so large totals stay finite on division
        # and the closing mean rounds identically for every observation order.
        self.closing_total: Fraction | None = Fraction(0) if policy.closing_mean_bound else None

    def observe(self, loss: Loss) -> Loss:
        if self.elapsed >= self.policy.horizon:
            raise ValueError("loss path exceeds the configured horizon")
        if loss is not None:
            loss = float(loss)
            if not isfinite(loss) or loss < 0:
                raise ValueError("loss must be nonnegative and finite, or None")
            bound = self.policy.loss_upper_bound
            if bound is not None and loss > bound:
                raise ValueError("loss exceeds the declared upper bound")
            self.targets += 1
            if self.closing_total is not None:
                self.closing_total += Fraction.from_float(loss)
            elif self.recent is None:
                self._accumulate(loss)
        self.elapsed += 1
        eligible = self.elapsed in self.review_ticks
        if self.recent is None:
            if eligible and self.targets >= self.policy.minimum_targets:
                if self.closing_total is not None:
                    max_targets = self.targets + self.policy.horizon - self.elapsed
                    return float(self.closing_total / max_targets)
                return self.mean
            return None
        self.recent.append(loss)
        if eligible:
            observed = [value for value in self.recent if value is not None]
            if len(observed) >= self.policy.minimum_targets:
                return mean(observed)
        return None

    def _accumulate(self, loss: float) -> None:
        if self.integral_total is not None and loss.is_integer():
            # Exact totals preserve score ties on quantized losses.
            self.integral_total += int(loss)
            self.mean = self.integral_total / self.targets
        else:
            self.integral_total = None
            self.mean += (loss - self.mean) / self.targets


@dataclass(frozen=True, slots=True)
class LossPathCalibration:
    """A loss scoring policy with its period calibration and bank coverage."""

    policy: LossPathPolicy
    period: PeriodCalibration
    reference_periods: int
    scorable_periods: int

    def start_period(self) -> "LossPathMonitor":
        return LossPathMonitor(self)


class LossPathMonitor:
    """Consume per-target losses and reuse the fitted whole-period threshold."""

    def __init__(self, calibration: LossPathCalibration):
        self.calibration = calibration
        self._path = _LossPath(calibration.policy)
        self._period = PeriodMonitor(calibration.period)

    @property
    def observed_targets(self) -> int:
        return self._path.targets

    def observe(self, loss: Loss) -> bool:
        return self._period.observe(self._path.observe(loss))

    def result(self) -> PeriodResult:
        return self._period.result()
