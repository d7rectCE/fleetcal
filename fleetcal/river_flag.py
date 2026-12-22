"""Selective upper ranks for a River alarm. E276 replay remains available by default."""

from fractions import Fraction

import numba as nb
import numpy as np

from fleetcal._river_score import _chain, _plane, _rotate, _runs, adwin_replay, ddm_replay, ph_replay
from fleetcal.river_score import FleetCal as ScoreMonitor
from fleetcal.river_score import _upper


@nb.njit(cache=True)
def flag_rank(x, params, kind, score, stop, cap, attempts, rng):
    """Return numerator, denominator, attempts used, accepted, hits, reason."""
    work = x.copy()
    fit = z = noise = np.empty(0)
    radius = 0.0
    counts = runs = np.empty(0, np.int64)
    if kind == 0:
        if len(x) < 7:
            return 1, 1, 0, 0, 0, 3
        fit, z, radius = _plane(x)
        if radius <= 1e-12 * max(1.0, np.max(np.abs(x))):
            return 1, 1, 0, 0, 0, 3
        noise = np.empty(len(z))
    else:
        counts, runs = _runs(x)
        if (runs[0] <= 1 or runs[0] == counts[0]) and (runs[1] <= 1 or runs[1] == counts[1]):
            return 1, 1, 0, 0, 0, 3
    accepted = hits = 0
    for i in range(1, attempts + 1):
        if kind == 0:
            if not _rotate(work, fit, z, radius, noise, rng):
                return 1, 1, i, accepted, hits, 4
            shadow, flag, _ = ph_replay(work, params)
        else:
            _chain(work, x[0], counts, runs, rng)
            shadow, flag = ddm_replay(work, params) if kind == 1 else adwin_replay(work, params)
        if not flag:
            continue
        accepted += 1
        if shadow >= score:
            hits += 1
            if hits == stop:
                return hits, accepted, i, accepted, hits, 0
        if accepted == cap:
            return hits + 1, accepted + 1, i, accepted, hits, 1
    return hits + 1, accepted + 1, attempts, accepted, hits, 2


def _spacing(detector, kind):
    if kind == 0:
        return detector.min_instances
    if kind == 1:
        return detector.warm_start + 1
    first = max(detector.grace_period + 1, 2 * detector.min_window_length)
    return (first + detector.clock - 1) // detector.clock * detector.clock


class FleetCal(ScoreMonitor):
    """Enable flag_calibration to add conditional ranks without changing E276 fields."""

    def __init__(
        self,
        detector,
        *,
        horizon=720,
        seed=None,
        exceedances=8,
        max_draws=None,
        flag_calibration=False,
        flag_seed=None,
        flag_attempts=65536,
    ):
        super().__init__(detector, horizon=horizon, seed=seed, exceedances=exceedances, max_draws=max_draws)
        if type(flag_calibration) is not bool:
            raise ValueError("flag_calibration must be boolean")
        if type(flag_attempts) is not int or not 1 <= flag_attempts < 2**31:
            raise ValueError("invalid flag_attempts")
        self.flag_calibration = flag_calibration
        if not flag_calibration:
            if flag_seed is not None or flag_attempts != 65536:
                raise ValueError("enable flag_calibration first")
            return
        self.flag_limit = horizon // _spacing(detector, self.kind)
        self.flag_cap = 2000 * max(1, self.flag_limit) - 1
        self.flag_attempts = flag_attempts
        self._flag_rng = np.random.default_rng(
            np.random.SeedSequence(seed if flag_seed is None else flag_seed, spawn_key=(277,))
        )

    def update(self, x):
        if not self.flag_calibration:
            return super().update(x)
        prev = self._detector, self.n, self._best
        row = super().update(x)
        row.update(
            p_flag=None,
            p_flag_period=None,
            flag_fraction=None,
            flag_period_fraction=None,
            flag_status="no_flag",
            flag_limit=self.flag_limit,
            flag_proposals=0,
            flag_accepted=0,
            flag_hits=0,
        )
        if not row["drift_detected"]:
            return row
        try:
            a, b, n, m, h, code = flag_rank(
                self._x[: self.n],
                self.params,
                self.kind,
                row["score"],
                self.stop,
                self.flag_cap,
                self.flag_attempts,
                self._flag_rng,
            )
            p = Fraction(a, b)
            adj = min(Fraction(1), p * self.flag_limit)
            status = ("early_stop", "accepted_limit", "proposal_limit", "degenerate", "numerical_fallback")[code]
            if code == 2 and m == 0:
                status = "no_matches"
            row.update(
                p_flag=_upper(p),
                p_flag_period=_upper(adj),
                flag_fraction=str(p),
                flag_period_fraction=str(adj),
                flag_status=status,
                flag_proposals=n,
                flag_accepted=m,
                flag_hits=h,
            )
        except Exception:
            self._detector, self.n, self._best = prev
            raise
        return row
