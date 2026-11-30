"""Правила решения по парку на p-значениях моделей за период."""

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from math import inf, isfinite, nextafter
from operator import index
from typing import Literal

import numpy as np

from fleetcal.period import PeriodResult, _rank_at_level

FleetNullBasis = Literal["empirical", "exchangeable_dominating_panels"]


def _budget_weights(weights: Sequence[float | Fraction]) -> tuple[Fraction, ...]:
    try:
        values = tuple(Fraction(str(weight)) for weight in weights)
    except ValueError:
        raise ValueError("budget weights must be finite numbers") from None
    if not values or any(not 0 < value <= 1 for value in values) or sum(values) > 1:
        raise ValueError("budget weights must be positive and sum to at most one")
    return values


@dataclass(frozen=True, slots=True)
class ScheduledFleetResult:
    """Output for the global null and the addressable alerts in one period."""

    p_value: float | None
    model_p_values: tuple[float | None, ...]
    alerts: tuple[int, ...]
    level: float
    scheduled_windows: tuple[int, ...]
    submitted_windows: tuple[int, ...]
    available_windows: tuple[int, ...]


class ScheduledFleetMonitor:
    """Combine fixed model and window weights in one fleet accounting period.

    Each slot accepts one closed-window p-value. A missing p-value spends its
    share without contributing a rejection. Validity under each healthy model
    must hold with the schedule and weights fixed, including when peers drift.
    Addresses count at most once per model. The overall p-value and addresses
    represent the same rejection family, so the former adds no extra alarm.

    Float probabilities and weights are interpreted by their decimal spelling.
    Use Fraction for weights that do not have an exact decimal representation.
    """

    def __init__(
        self,
        *,
        model_weights: Sequence[float | Fraction],
        window_weights: Sequence[Sequence[float | Fraction]],
        level: float = 0.05,
    ):
        self._model_weights = _budget_weights(model_weights)
        self._window_weights = tuple(_budget_weights(weights) for weights in window_weights)
        if len(self._model_weights) != len(self._window_weights):
            raise ValueError("supply one window schedule per model")
        self._level = float(level)
        if not 0.0 < self._level < 1.0:
            raise ValueError("level must be strictly between zero and one")
        self._level_ratio = Fraction(str(self._level))
        self._submitted = [set() for _ in self._model_weights]
        self._available = [0 for _ in self._model_weights]
        self._model_p: list[Fraction | None] = [None for _ in self._model_weights]
        self._alerts: set[int] = set()

    def _slot(self, model: int, window: int) -> tuple[int, int]:
        model, window = index(model), index(window)
        if not 0 <= model < len(self._model_weights) or not 0 <= window < len(self._window_weights[model]):
            raise ValueError("model or window is outside the schedule")
        return model, window

    def window_level(self, model: int, window: int) -> float:
        """Return the fixed local cutoff, rounded down if needed."""
        model, window = self._slot(model, window)
        exact = self._level_ratio * self._model_weights[model] * self._window_weights[model][window]
        cutoff = float(exact)
        return nextafter(cutoff, 0.0) if Fraction(str(cutoff)) > exact else cutoff

    def submit(self, model: int, window: int, *, p_value: float | None) -> bool:
        """Return True on the first addressable alert for a zero-based model."""
        model, window = self._slot(model, window)
        submitted = self._submitted[model]
        if window in submitted:
            raise ValueError("window is already submitted")
        if p_value is not None:
            p_value = float(p_value)
            if not 0.0 <= p_value <= 1.0:
                raise ValueError("p_value must be between zero and one")
        submitted.add(window)
        if p_value is None:
            return False

        self._available[model] += 1
        adjusted = min(Fraction(1), Fraction(str(p_value)) / self._window_weights[model][window])
        previous = self._model_p[model]
        self._model_p[model] = adjusted if previous is None else min(previous, adjusted)
        if adjusted <= self._level_ratio * self._model_weights[model] and model not in self._alerts:
            self._alerts.add(model)
            return True
        return False

    def submit_period(self, model: int, window: int, result: PeriodResult) -> bool:
        """Use the calibrated p-value of a closed PeriodMonitor window."""
        if result.elapsed != result.horizon:
            raise ValueError("submit a result only after its window closes")
        return self.submit(model, window, p_value=result.p_value)

    def result(self) -> ScheduledFleetResult:
        """Return a snapshot without redistributing unspent weights."""

        def reported(p_value: Fraction | None) -> float | None:
            if p_value is None:
                return None
            if p_value >= 1:
                return 1.0
            rounded = float(p_value)
            return nextafter(rounded, 1.0) if Fraction(str(rounded)) < p_value else rounded

        adjusted = (
            p_value / weight for p_value, weight in zip(self._model_p, self._model_weights) if p_value is not None
        )
        smallest = min(adjusted, default=None)
        return ScheduledFleetResult(
            p_value=reported(smallest),
            model_p_values=tuple(map(reported, self._model_p)),
            alerts=tuple(sorted(self._alerts)),
            level=self._level,
            scheduled_windows=tuple(map(len, self._window_weights)),
            submitted_windows=tuple(map(len, self._submitted)),
            available_windows=tuple(self._available),
        )


@dataclass(frozen=True, slots=True)
class CappedFleetCalibration:
    """Calibrate a threshold for the total number of alerts in a fixed panel.

    Supply one row of comparable maxima per complete reference period, with
    a fixed column per model. A score of -inf represents an unavailable path.
    The default basis denotes an empirical threshold. The marginal risk bound
    requires an exchangeable all-null test panel whose maxima dominate those
    of the truly healthy members in the observed panel, conditional on fitting.
    That condition includes the detector, scaling and availability policy.
    The threshold is a decision rule and does not return local p-values.
    """

    threshold: float
    members: int
    reference_periods: int
    max_alerts: int
    budget: float
    null_basis: FleetNullBasis

    def __init__(
        self,
        reference_maxima,
        *,
        max_alerts: int,
        budget: float = 0.05,
        null_basis: FleetNullBasis = "empirical",
    ):
        if isinstance(reference_maxima, np.ma.MaskedArray) and np.any(reference_maxima.mask):
            raise ValueError("represent unavailable calibration paths explicitly as -inf")
        maxima = np.asarray(reference_maxima, dtype=float)
        if maxima.ndim != 2 or maxima.shape[1] < 1:
            raise ValueError("reference_maxima must have one column per model")
        if np.any(np.isnan(maxima) | np.isposinf(maxima)):
            raise ValueError("reference maxima must be finite or -inf for unavailable periods")
        periods, members = maxima.shape
        cap, budget = index(max_alerts), float(budget)
        if not 1 <= cap <= members:
            raise ValueError("max_alerts must be between one and the number of models")
        if not 0.0 < budget < 1.0:
            raise ValueError("budget must be strictly between zero and one")
        if null_basis not in ("empirical", "exchangeable_dominating_panels"):
            raise ValueError("unknown fleet null basis")
        rank = _rank_at_level(budget, periods + 1) - cap + 1
        threshold = inf
        if rank > 0:
            largest = np.partition(maxima, members - cap, axis=1)[:, -cap:].ravel()
            chosen = float(np.partition(largest, len(largest) - rank)[-rank])
            if isfinite(chosen):
                threshold = chosen
        object.__setattr__(self, "threshold", threshold)
        object.__setattr__(self, "members", members)
        object.__setattr__(self, "reference_periods", periods)
        object.__setattr__(self, "max_alerts", cap)
        object.__setattr__(self, "budget", budget)
        object.__setattr__(self, "null_basis", null_basis)

    @property
    def ready(self) -> bool:
        return isfinite(self.threshold)

    def _input(self, values: Sequence[float | None]) -> np.ndarray:
        if isinstance(values, np.ma.MaskedArray) and np.any(values.mask):
            raise ValueError("represent unavailable scores explicitly as None or -inf")
        if isinstance(values, np.ndarray) and values.dtype.kind in "fiu":
            scores = np.asarray(values, dtype=float)
        else:
            scores = np.asarray([-inf if value is None else value for value in values], dtype=float)
        if scores.shape != (self.members,) or not np.all(scores < inf):
            raise ValueError("supply one finite score, None or -inf per model")
        return scores

    def _select(self, scores: np.ndarray, remaining: int) -> tuple[int, ...]:
        passing = np.flatnonzero(scores > self.threshold)
        if not passing.size:
            return ()
        order = np.argsort(-scores[passing], kind="stable")
        return tuple(int(i) for i in passing[order[:remaining]])

    def select(self, maxima: Sequence[float | None]) -> tuple[int, ...]:
        """Select models once at period close. Ties use the fixed column order."""
        return self._select(self._input(maxima), self.max_alerts)


class CappedFleetMonitor:
    """Emit at most the calibrated number of distinct alerts in one period."""

    def __init__(self, calibration: CappedFleetCalibration, *, horizon: int):
        self.calibration = calibration
        self.horizon = index(horizon)
        if self.horizon < 1:
            raise ValueError("horizon must be positive")
        self._emitted = np.zeros(calibration.members, dtype=bool)
        self.reset()

    def reset(self) -> None:
        self.elapsed = 0
        self._remaining = self.calibration.max_alerts
        self._emitted.fill(False)

    def observe(self, scores: Sequence[float | None]) -> tuple[int, ...]:
        """Accept one scheduled tick, with None for scores ineligible now."""
        if self.elapsed >= self.horizon:
            raise ValueError("period is already closed")
        current = self.calibration._input(scores)
        self.elapsed += 1
        if not self._remaining:
            return ()
        current = np.where(self._emitted, -inf, current)
        chosen = self.calibration._select(current, self._remaining)
        self._emitted[list(chosen)] = True
        self._remaining -= len(chosen)
        return chosen


def bonferroni(p: np.ndarray, alpha: float) -> np.ndarray:
    return p <= alpha / len(p)


def holm(p: np.ndarray, alpha: float) -> np.ndarray:
    k = len(p)
    order = np.argsort(p)
    reject = np.zeros(k, bool)
    for i, j in enumerate(order):
        if p[j] > alpha / (k - i):
            break
        reject[j] = True
    return reject


def bh(p: np.ndarray, alpha: float, dependent: bool = False) -> np.ndarray:
    """Бенджамини–Хохберг; dependent=True даёт поправку Бенджамини–Йекутиели."""
    k = len(p)
    q = alpha / np.sum(1.0 / np.arange(1, k + 1)) if dependent else alpha
    order = np.argsort(p)
    passed = np.nonzero(p[order] <= q * np.arange(1, k + 1) / k)[0]
    reject = np.zeros(k, bool)
    if passed.size:
        reject[order[: passed[-1] + 1]] = True
    return reject


RULES = {
    "bonferroni": bonferroni,
    "holm": holm,
    "bh": bh,
    "by": lambda p, a: bh(p, a, dependent=True),
}
