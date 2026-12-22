"""Two different questions for a fixed-horizon Page–Hinkley monitor.

The caller supplies disjoint, complete reference trajectories of nonnegative loss.
Exchangeability is an assumption on paths, never inferred from the data.
"""

from fractions import Fraction
from math import isfinite
from numbers import Real

import numpy as np
import river
from river import drift

from fleetcal.river_score import _native

PH_ARGS = {"min_instances": 10, "delta": 0.005, "threshold": 8.0, "alpha": 0.9999, "mode": "up"}


def checked(x):
    if isinstance(x, bool) or not isinstance(x, Real) or not isfinite(x) or not 0 <= x <= 1e100:
        raise ValueError("loss must be finite and nonnegative")
    return float(x)


def detector():
    if river.__version__ != "0.26.1":
        raise RuntimeError("verified for River 0.26.1")
    return drift.PageHinkley(**PH_ARGS)


def upper_rank(sorted_bank, x):
    return Fraction(1 + len(sorted_bank) - int(np.searchsorted(sorted_bank, x, side="left")), 1 + len(sorted_bank))


def mae_cut(lower, delta, horizon):
    """Keep ambiguous equality on the conservative side for binary64 sums.

    Both averages use sequential sums of nonnegative inputs and a division.
    Pad both rounding errors plus subtraction. A tiny scale floor covers
    gradual underflow. The downward shift can only increase the upper rank.
    """
    factor = 8.0 * (horizon + 2) * 2.0**-52
    return lower - delta - factor * np.maximum(lower, max(delta, 1e-280))


class ScoreLoss:
    """One stream and one fixed period. All River flags remain visible.

    'review' is the first conjunction of a flag and sufficient MAE evidence.
    The score rank is contextual. No automatic suppression or intervention.
    """

    def __init__(self, reference, *, streams=1, delta=0.0, scale=1.0, quota=None):
        if type(streams) is not int or streams < 1:
            raise ValueError("invalid number of streams")
        self.delta = checked(delta)
        self.scale = checked(scale)
        if self.scale < 1e-100:
            raise ValueError("invalid scale")
        limit = Fraction(1, 20 * streams)
        self.q = limit if quota is None else Fraction(str(quota))
        if not 0 < self.q <= limit:
            raise ValueError("quota exceeds the allocated budget")
        data = np.asarray(reference)
        if data.ndim != 2 or len(data) == 0 or data.shape[1] < 10 or data.dtype.kind not in "iuf":
            raise ValueError("expected complete numeric reference paths, H >= 10")
        self.horizon = data.shape[1]
        scores = []
        means = []
        for path in data:
            ph = detector()
            maximum = -np.inf
            total = 0.0
            for loss in path:
                loss = checked(loss)
                total += loss
                ph.update(loss / self.scale)
                maximum = max(maximum, _native(ph, 0))
            scores.append(maximum)
            means.append(total / self.horizon)
        self.scores = np.sort(scores)
        self.means = np.sort(means)
        self.reachable = Fraction(1, len(data) + 1) <= self.q
        self.ph = detector()
        self.t = 0
        self.first_flag = None
        self.first_review = None
        self.total = 0.0

    def update(self, loss):
        if self.t >= self.horizon:
            raise ValueError("period closed")
        loss = checked(loss)
        self.ph.update(loss / self.scale)
        self.total += loss
        self.t += 1
        score = _native(self.ph, 0)
        ps = upper_rank(self.scores, score) if isfinite(score) else None
        lower = self.total / self.horizon
        pm = upper_rank(self.means, mae_cut(lower, self.delta, self.horizon))
        flag = bool(self.ph.drift_detected)
        if flag and self.first_flag is None:
            self.first_flag = self.t
        review = self.first_review is None and self.first_flag is not None and pm <= self.q
        if review:
            self.first_review = self.t
        return {
            "t": self.t,
            "loss": loss,
            "score": score if ps is not None else None,
            "drift_detected": flag,
            "p_score_period": str(ps) if ps is not None else None,
            "mae_lower": lower,
            "p_mae_period": str(pm),
            "quota": str(self.q),
            "reachable": self.reachable,
            "first_flag": self.first_flag,
            "review": review,
            "first_review": self.first_review,
            "state": (
                "unreachable"
                if not self.reachable
                else "reviewed"
                if self.first_review
                else "loss_only"
                if pm <= self.q
                else "pending"
                if self.first_flag
                else "watch"
            ),
        }
