"""Paired E260 and two unvalidated ablations. Only histories are shared."""

import json
import math
import sys
from pathlib import Path

import numpy as np
from numba import njit

ROOT = Path(__file__).resolve().parents[1] / "E260-small-deadline"
_paths = sys.path.copy()
try:
    sys.path[:0] = [str(ROOT), str(ROOT.parents[1])]
    import kernel as k
    import locked as rule
finally:
    sys.path[:] = _paths

NAMES = ("E260", "local_only", "no_flag", "ADWIN", "DDM", "PH", "CUSUM", "Zmax", "OR", "local_match", "noflag_match")


def _check_rule():
    if k.HERE != ROOT or rule.HERE != ROOT or k.e.DETECTORS != tuple(s.lower() for s in NAMES[3:8]):
        raise RuntimeError("unexpected E260 imports")
    data = json.loads((ROOT / "results/summary.json").read_text(encoding="utf8"))
    series = next(r for r in data["series"] if r["seed"] == 26011)
    p = np.asarray(series["p"])
    # With every bin accepted, stopping at the first candidate is exact.
    if series["calibration"] != 26021 or p.shape != (16,) or not np.all((0 <= p) & (p <= 0.0005)):
        raise RuntimeError("E260 calibration no longer accepts all bins")


_check_rule()


@njit
def _strength(v, z, t):
    n0, n1 = v[0] + v[1], v[2] + v[3]
    if not n0 or not n1 or n1 > 0.3 * (n0 + n1):
        return 0.0
    if not (0.03 <= v[1] / n0 <= 0.10 and 0.50 <= v[3] / n1 <= 0.80):
        return 0.0
    prof = k.mle(v[0], v[1], 0.06) + k.mle(v[2], v[3], 0.66)
    mix = z[t, 0]
    param = rule.PARAM[0]
    if prof - math.log(mix) > 3 or math.exp(prof) / mix > param[4]:
        return 0.0
    linear = 0.0
    for r in range(4):
        linear += rule.LOG[r] * v[r]
    return z[t, 2] * math.exp(-param[1] * linear - param[2] * prof) / param[3]


@njit
def _score(x, off, ticks, cut_local, cut_noflag, times, maxima):
    own = np.empty((20, 4), np.int64)
    flags = np.empty(720, np.bool_)
    for start in range(0, len(x), 20):
        own.fill(0)
        for r in range(20):
            path = x[start + r]
            for j in range(1, 720):
                own[r, 2 * path[j - 1] + path[j]] += 1
        group = own.sum(axis=0)
        for r in range(20):
            i = start + r
            path = x[i]
            flags.fill(False)
            for d in range(5):
                q = 5 * i + d
                if off[q] < off[q + 1]:
                    tick = ticks[off[q]]
                    times[3 + d, i] = tick
                    times[8, i] = min(times[8, i], tick)
                for h in range(off[q], off[q + 1]):
                    flags[ticks[h] - 1] = True
            pooled = group.copy()
            z = k.scores(path, 720, 192, rule.WEIGHTS[0])
            for t in range(720):
                edge = 2 * path[t + 719] + path[t + 720]
                pooled[edge] += 1
                own[r, edge] += 1
                # M >= 1, so a mix below 12 cannot meet the 0.08 cap.
                if z[t, 0] < 12:
                    continue
                a = _strength(pooled, z, t)
                maxima[1, i] = max(maxima[1, i], a)
                if a >= 1 and times[2, i] == 721:
                    times[2, i] = t + 1
                if a >= cut_noflag and times[10, i] == 721:
                    times[10, i] = t + 1
                if not flags[t]:
                    continue
                if a >= 1 and times[0, i] == 721:
                    times[0, i] = t + 1
                b = _strength(own[r], z, t)
                maxima[0, i] = max(maxima[0, i], b)
                if b >= 1 and times[1, i] == 721:
                    times[1, i] = t + 1
                if b >= cut_local and times[9, i] == 721:
                    times[9, i] = t + 1


def score(x, cut_local=1.0, cut_noflag=1.0):
    """First ticks (721 if absent), peak local and peak ungated ratios (0 if absent)."""
    if (
        x.ndim != 2
        or x.shape[1] != 1440
        or len(x) % 100
        or x.dtype != np.uint8
        or not x.flags.c_contiguous
        or x.max(initial=0) > 1
    ):
        raise ValueError("expected C-contiguous binary uint8 (100*k, 1440)")
    if not (cut_local > 0 and cut_noflag > 0):
        raise ValueError("cuts must be positive")
    times = np.full((11, len(x)), 721, np.int16)
    maxima = np.zeros((2, len(x)))
    for i in range(0, len(x), 5000):
        block = slice(i, i + 5000)
        _score(
            x[block], *k.e.histories(x[block]), float(cut_local), float(cut_noflag), times[:, block], maxima[:, block]
        )
    names = NAMES[:9] if cut_local == cut_noflag == 1 else NAMES
    return {name: times[j] for j, name in enumerate(names)}, maxima[0], maxima[1]


def local(x, cut_local=1.0, cut_noflag=1.0):
    return score(x, cut_local, cut_noflag)[0]


def strengths(x):
    return score(x)[1:]
