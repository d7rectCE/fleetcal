"""Calibrate the current score of a fresh River detector over a fixed horizon."""

import copy
import math
from fractions import Fraction
from numbers import Real

import numpy as np
import river
from river import drift

from fleetcal._river_score import adwin_replay, binary_rank, ddm_replay, gaussian_rank, ph_replay


def _configuration(d):
    if type(d) is drift.PageHinkley:
        values = (d.min_instances, d.delta, d.threshold, d.alpha, {"up": 1, "down": -1, "both": 0}[d.mode])
        if (
            type(d.min_instances) is not int
            or d.min_instances < 1
            or d.delta < 0
            or d.threshold < 0
            or not 0 < d.alpha <= 1
        ):
            raise ValueError("invalid PageHinkley parameters")
        return 0, values
    if type(d) is drift.binary.DDM:
        if type(d.warm_start) is not int or d.warm_start < 0 or not 0 <= d.warning_threshold <= d.drift_threshold:
            raise ValueError("invalid DDM parameters")
        return 1, (d.warm_start, d.drift_threshold, d.warning_threshold, 0.0, 0.0)
    if type(d) is drift.ADWIN:
        dims = (d.clock, d.max_buckets, d.min_window_length, d.grace_period)
        if not 0 < d.delta < 1 or any(type(v) is not int or v < 1 for v in dims):
            raise ValueError("invalid ADWIN parameters")
        return 2, (d.delta, *dims)
    raise TypeError("expected River PageHinkley, binary.DDM or ADWIN")


def _native(d, kind):
    if kind == 0:
        if d._x_mean.n < d.min_instances:
            return -math.inf
        a = d._sum_increase - d._min_increase
        b = d._max_decrease - d._sum_decrease
        return a if d.mode == "up" else b if d.mode == "down" else max(a, b)
    if d._p.n <= d.warm_start:
        return -math.inf
    p = d._p.get()
    return p + math.sqrt(p * (1 - p) / d._p.n) - (d._p_min + d.drift_threshold * d._s_min)


def _upper(p):
    v = float(p)
    return math.nextafter(v, math.inf) if Fraction(v) < p else v


class FleetCal:
    """One fresh detector per address/period. See docs/river-score.md.

    PageHinkley uses a Gaussian AR(1) null. DDM and ADWIN accept binary
    observations under a homogeneous Markov null. All parameters must be
    fixed before monitoring. A supplied seed is for reproducible replay.
    """

    def __init__(self, detector, *, horizon=720, seed=None, exceedances=8, max_draws=None):
        if river.__version__ != "0.26.1":
            raise RuntimeError("native replay verified with river==0.26.1 only")
        if type(horizon) is not int or not 1 <= horizon <= 1_000_000:
            raise ValueError("invalid horizon")
        self.kind, config = _configuration(detector)
        if not all(isinstance(v, Real) and math.isfinite(v) and abs(v) <= 1e100 for v in config):
            raise ValueError("invalid detector parameters")
        seen = detector._x_mean.n if self.kind == 0 else detector._p.n if self.kind == 1 else detector.width
        if seen or detector.drift_detected:
            raise ValueError("require a fresh detector")
        self._detector = detector.clone()
        self.params = np.array(config, dtype=np.float64)
        self.horizon = horizon
        self.j = max(
            1,
            (
                horizon - detector.min_instances + 1
                if self.kind == 0
                else horizon - detector.warm_start
                if self.kind == 1
                else horizon // detector.clock
            ),
        )
        self.cap = 2000 * self.j - 1 if max_draws is None else max_draws
        if type(self.cap) is not int or type(exceedances) is not int or not 1 <= exceedances <= self.cap < 2**31:
            raise ValueError("require 1 <= exceedances <= max_draws < 2**31")
        self.stop = exceedances
        self._rng = np.random.default_rng(seed)
        self._x = np.empty(horizon)
        self._best = Fraction(1)
        self.n = 0

    def update(self, x):
        if self.n >= self.horizon:
            raise ValueError("period closed")
        if not isinstance(x, Real) or not math.isfinite(x) or abs(x) > 1e100 or (self.kind and x not in (0, 1)):
            raise ValueError("expected a finite observation, binary for DDM/ADWIN")
        x = float(x)
        prefix = self._x[: self.n + 1]
        prefix[-1] = x
        if self.kind == 0:
            score, flag, _ = ph_replay(prefix, self.params)
        elif self.kind == 1:
            score, flag = ddm_replay(prefix, self.params)
        else:
            score, flag = adwin_replay(prefix, self.params)
        # Do not advance the live detector if calibration or the parity check fails.
        det = copy.deepcopy(self._detector)
        det.update(x)
        if bool(det.drift_detected) != flag or (self.kind != 2 and _native(det, self.kind) != score):
            raise RuntimeError("River state and replay disagree")
        ready = score != -math.inf
        draws = 0
        p = corrected = None
        if ready:
            if self.kind == 0:
                num, den, draws = gaussian_rank(prefix, self.params, score, self.stop, self.cap, self._rng)
            else:
                num, den, draws = binary_rank(prefix, self.params, self.kind, score, self.stop, self.cap, self._rng)
            p = Fraction(num, den)
            corrected = min(Fraction(1), self.j * p)
            self._best = min(self._best, corrected)
        self._detector = det
        self.n += 1
        return {
            "detector": type(det).__name__,
            "observations": self.n,
            "score": score if ready else None,
            "drift_detected": flag,
            "p_value": _upper(p) if ready else None,
            "p_period": _upper(corrected) if ready else None,
            "p_fraction": str(p) if ready else None,
            "period_fraction": str(corrected) if ready else None,
            "period_min": _upper(self._best),
            "positions": self.j,
            "draws": draws,
            "calibration": "conditional_ar1" if self.kind == 0 else "conditional_binary_markov",
            "status": ("scored" if draws else "conservative") if ready else ("no_cut" if self.kind == 2 else "warmup"),
        }
