"""Synchronized score aggregation for a fixed group of detectors."""

from collections.abc import Sequence
from typing import Literal

import numpy as np

Aggregation = Literal["max", "mean_positive"]


class JointScore:
    """Combine oriented detector scores using a separate training bank.

    Each row in training_maxima is one synchronous period and each column
    belongs to a fixed member. Use a disjoint set of synchronous normal periods
    to calibrate this joint score with PeriodCalibration. A member peak may occur
    at a different time from the other peaks. Keep each external detector's
    missing-data behavior the same in training, calibration and monitoring.
    """

    def __init__(self, training_maxima, *, aggregation: Aggregation):
        maxima = np.asarray(training_maxima, dtype=float)
        if maxima.ndim != 2 or not all(maxima.shape) or not np.isfinite(maxima).all():
            raise ValueError("training_maxima must be a finite periods-by-members matrix")
        if aggregation not in ("max", "mean_positive"):
            raise ValueError("aggregation must be max or mean_positive")
        median, upper = np.quantile(maxima, [0.5, 0.9], axis=0)
        self._centers = median
        self._scales = np.maximum(upper - median, np.maximum(0.1 * np.abs(median), 1e-12))
        self._aggregation = aggregation
        self._maxima = np.full(len(median), -np.inf)

    def reset(self) -> None:
        """Start a new synchronous period with the same member order."""
        self._maxima.fill(-np.inf)

    def observe(self, member_scores: Sequence[float | None]) -> float | None:
        """Return the joint score or skip this tick for all members if one is missing."""
        if len(member_scores) != len(self._maxima):
            raise ValueError("Each synchronous tick must contain a score slot for each member")
        if any(value is None for value in member_scores):
            return None
        values = np.asarray(member_scores, dtype=float)
        if values.shape != self._maxima.shape or not np.isfinite(values).all():
            raise ValueError("Each member score must be a finite scalar or None")
        np.maximum(self._maxima, values, out=self._maxima)
        severity = (self._maxima - self._centers) / self._scales
        if self._aggregation == "max":
            return float(severity.max())
        return float(np.maximum(severity, 0).mean())
