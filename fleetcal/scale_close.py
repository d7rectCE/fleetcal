"""Calibrate only the terminal state of an existing CUSUM (E198, close)."""

from bisect import bisect_left
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

from fleetcal.scale_cusum import ScaleBank, _vector


@dataclass(frozen=True)
class CloseResult:
    tick: int | None
    tail: Fraction
    p_value: Fraction | None
    terminal: float | None


@dataclass(frozen=True, init=False)
class CloseBank:
    """One terminal state per full null period, with its own reference.

    Use -inf for an observed period with no measurements. Keep the final
    state across trailing gaps. Never supply within-period maxima here.
    Opt into a formal p-value only for jointly exchangeable terminal states
    (including the random calibration sample, reference fit and masks).
    A frozen bank still needs its own null validation.
    """

    ordered: tuple[float, ...]
    horizon: int
    exchangeable: bool

    def __init__(self, terminals, *, horizon, exchangeable=False):
        validated = ScaleBank(terminals, horizon=horizon, exchangeable=exchangeable)
        object.__setattr__(self, "ordered", validated.ordered)
        object.__setattr__(self, "horizon", validated.horizon)
        object.__setattr__(self, "exchangeable", validated.exchangeable)

    def threshold(self, level: Fraction) -> float:
        """Strict crossing of the E198 terminal cutoff, with safety factor 7/10."""
        if not isinstance(level, Fraction) or not 0 < level < 1:
            raise ValueError("use an exact Fraction strictly between 0 and 1")
        k = int(Fraction(7, 10) * level * (len(self.ordered) + 1))
        return self.ordered[-k] if k else float("inf")

    def evaluate(self, scores, *, level: Fraction) -> CloseResult:
        """Decide once, at horizon. Earlier peaks cannot trigger an alarm."""
        cutoff = self.threshold(level)
        path = _vector(scores)
        if len(path) != self.horizon or np.any(path < 0):
            raise ValueError("supply a full nonnegative CUSUM path with explicit NaN gaps")
        valid = np.flatnonzero(np.isfinite(path))
        last = float(path[valid[-1]]) if valid.size else None
        n = len(self.ordered) + 1
        rank = n - (bisect_left(self.ordered, last) if last is not None else 0)
        tail = min(Fraction(1), Fraction(10 * rank, 7 * n))
        tick = self.horizon if last is not None and last > cutoff else None
        return CloseResult(tick, tail, tail if self.exchangeable else None, last)
