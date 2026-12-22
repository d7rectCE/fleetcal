"""RiskMonitor with paired stakes chosen before the reference is collected."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Literal

import numpy as np

from .risk import RiskMonitor, _count, _Stream, _unit

DEFAULT_P0 = 0.15
DEFAULT_P1 = (0.25, 0.45)
TARGET_LENGTHS = (72, 192, 480)


def _planned_stakes(m: int, p0: float, p1: tuple[float, ...]) -> tuple[np.ndarray, np.ndarray]:
    alternative = np.repeat(p1, len(TARGET_LENGTHS))
    length = np.tile(TARGET_LENGTHS, len(p1))
    pooled = (m * p0 + length * alternative) / (m + length)
    reference_gap = pooled - p0
    live_gap = alternative - pooled
    a = reference_gap / (pooled * (1 - p0))
    b = live_gap / (pooled * (1 - alternative))

    precision = np.finfo(float)
    close = (np.minimum(reference_gap, live_gap) / alternative <= math.sqrt(precision.eps)) | (pooled < precision.tiny)
    if np.any(close):
        # A rounded pooled risk can lose one of the gaps. Split the original
        # span by the design weights, scaling by p1 to keep subnormal risks usable.
        upper = alternative[close]
        total = m + length[close]
        reference_weight = m / total
        live_weight = length[close] / total
        scaled_pool = reference_weight * (p0 / upper) + live_weight
        span_over_pool = ((upper - p0) / upper) / scaled_pool
        a[close] = live_weight * span_over_pool / (1 - p0)
        b[close] = reference_weight * span_over_pool / (1 - upper)
    if not (np.all((0 < a) & (a < 1)) and np.all((0 < b) & np.isfinite(b))):
        raise ValueError("the planned probabilities do not give representable positive stakes")
    return a, b


class PlannedRiskMonitor(RiskMonitor):
    """Compare bounded losses to an earlier reference, with delta fixed to zero.

    Set p0 and both p1 values before observing the reference. They set the
    stakes, with three target lengths for each p1, and are not null parameters.
    The horizon, start grid, flag policy and one-release budget are identical
    to RiskMonitor. See experiments/E204-planned-risk/README.md for the design.
    """

    def __init__(
        self,
        references: Mapping[str, Sequence[float] | np.ndarray],
        *,
        horizon: int = 720,
        stride: int = 24,
        delta: float = 0.0,
        alpha: float = 0.05,
        mode: Literal["flags", "standalone"] = "flags",
        followup: int = 0,
        p0: float = DEFAULT_P0,
        p1: Sequence[float] = DEFAULT_P1,
    ):
        p0 = _unit("p0", p0)
        if not isinstance(p1, (Sequence, np.ndarray)) or (isinstance(p1, np.ndarray) and p1.ndim != 1):
            raise ValueError("p1 must contain two distinct probabilities between p0 and 1")
        probabilities = tuple(_unit("p1", value) for value in p1)
        if not (
            0 < p0 < 1
            and len(probabilities) == 2
            and len(set(probabilities)) == 2
            and all(p0 < value < 1 for value in probabilities)
        ):
            raise ValueError("require 0 < p0 < p1 < 1 and two distinct p1 probabilities")

        if not isinstance(references, Mapping) or not references:
            raise ValueError("references must be a nonempty address mapping")
        self._horizon = _count("horizon", horizon)
        self._stride = _count("stride", stride)
        self._followup = _count("followup", followup, 0)
        self._delta = _unit("delta", delta)
        self._alpha = _unit("alpha", alpha)
        if self._delta != 0 or not 0 < self._alpha < 1:
            raise ValueError("delta must be zero and alpha in (0,1)")
        if mode not in ("flags", "standalone") or (mode == "standalone" and self._followup):
            raise ValueError("choose flags or standalone, followup is only for flags")
        self._mode = mode
        self._starts = 1 + (self._horizon - 1) // self._stride
        self._streams: dict[str, _Stream] = {}
        self._m = 0
        for address, values in references.items():
            if not isinstance(address, str) or not address.strip():
                raise ValueError("addresses must be nonempty strings")
            if (
                not isinstance(values, (Sequence, np.ndarray))
                or isinstance(values, (str, bytes))
                or (isinstance(values, np.ndarray) and values.ndim != 1)
                or not len(values)
            ):
                raise ValueError("each reference must be a nonempty ordered vector")
            if not self._m:
                self._m = len(values)
                self._a, self._b = _planned_stakes(self._m, p0, probabilities)
            if len(values) != self._m:
                raise ValueError("all references must have the same length")
            losses = np.fromiter((_unit("reference loss", x) for x in values), dtype=float, count=self._m)
            log_reference = np.log1p(-losses[:, None] * self._a).sum(axis=0)
            self._streams[address] = _Stream(float(losses.mean()), log_reference, log_total=np.zeros_like(self._b))
        self._log_cost = math.log(self._starts) + math.log(len(self._a))
        self._bounds = self._bound(np.arange(1, min(self._horizon, 4096) + 1))

    def _bound(self, n: np.ndarray) -> np.ndarray:
        # RiskMonitor.update mixes over a two-axis grid. +inf excludes
        # off-diagonal entries from that sum and keeps the shared state machine.
        bound = np.full((len(n), len(self._a), len(self._b)), np.inf)
        length = n[:, None]
        x = np.clip((length / self._a - self._m / self._b) / (length + self._m), 0.0, 1.0)
        pair = np.arange(len(self._a))
        bound[:, pair, pair] = self._m * np.log1p(-self._a * x) + length * np.log1p(self._b * x)
        return bound
