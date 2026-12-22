"""Frozen PH calibration for E282. History is never input to the detector."""

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numba as nb
import numpy as np
from river import drift

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from fleetcal._river_score import _plane, _rotate, ph_replay
from fleetcal.river_flag import flag_rank
from fleetcal.river_score import _configuration

PH = np.asarray(_configuration(drift.PageHinkley())[1], float)
CASES = ("null", "step", "variance", "ar", "ramp", "before")
MODES = ("local", "joint30", "joint120", "known")
FIELDS = ("num", "den", "attempts", "accepted", "hits", "reason")
COLS = [
    "attempt",
    "score",
    *[f"{m}_{f}" for m in MODES for f in FIELDS],
    "original_score",
    "original_flag",
    "original_local_num",
    "original_local_den",
    "original_joint120_num",
    "original_joint120_den",
]


@nb.njit(cache=True)
def generate(kind, n, rng):
    x = np.empty((n, 150))
    original = np.empty((n if kind == 5 else 0, 150))
    out = np.zeros((n, 32))
    kept = 0
    disagreements = 0
    difference = 0.0
    for i in range(4 * n):
        y = x[kept]
        y[0] = 2 + 20 * rng.standard_normal()
        for j in range(1, 150):
            phi = 0.95 if kind == 3 and j >= 135 else 0.7
            sd = 40 if kind == 2 and j >= 135 else 20
            y[j] = 2 + phi * (y[j - 1] - 2) + sd * np.sqrt(1 - phi**2) * rng.standard_normal()
        if kind == 1:
            y[135:] += 30.0
        if kind == 4:
            for j in range(135, 150):
                y[j] += 2 * (j - 134)
        if kind == 5:
            original[kept] = y
            old, flag0, _ = ph_replay(y[-30:], PH)
            out[kept, 26] = old
            out[kept, 27] = flag0
            y[114:] += 30.0
        s, f, _ = ph_replay(y[-30:], PH)
        if kind == 5:
            disagreements += int(f != flag0)
            difference = max(difference, abs(s - old))
        if f:
            out[kept, 0] = i + 1
            out[kept, 1] = s
            kept += 1
            if kept == n:
                break
    return x[:kept], out[:kept], i + 1, disagreements, difference, original


@nb.njit(cache=True, nogil=True)
def rank(x, s, mode, rng):
    if mode == 0:
        return flag_rank(x[-30:], PH, 0, s, 8, 1999, 8192, rng)
    path = x[-60:] if mode == 1 else x if mode == 2 else x[-30:]
    work = path.copy()
    fit = z = noise = np.empty(0)
    radius = 0.0
    if mode != 3:
        fit, z, radius = _plane(path)
        if radius <= 1e-12 * max(1.0, np.max(np.abs(path))):
            return 1, 1, 0, 0, 0, 3
        noise = np.empty(len(z))
    accepted = hits = 0
    for i in range(1, 8193):
        if mode == 3:
            work[0] = 2 + 20 * rng.standard_normal()
            for j in range(1, 30):
                work[j] = 2 + 0.7 * (work[j - 1] - 2) + 20 * np.sqrt(1 - 0.7**2) * rng.standard_normal()
        elif not _rotate(work, fit, z, radius, noise, rng):
            return 1, 1, i, accepted, hits, 4
        shadow, flag, _ = ph_replay(work[-30:], PH)
        if flag:
            accepted += 1
            if shadow >= s:
                hits += 1
                if hits == 8:
                    return 8, accepted, i, accepted, hits, 0
            if accepted == 1999:
                return hits + 1, 2000, i, accepted, hits, 1
    return hits + 1, accepted + 1, 8192, accepted, hits, 2


@nb.njit(cache=True, nogil=True)
def block(x, out, mode, rng):
    for i in range(len(out)):
        out[i, 2 + mode * 6 : 8 + mode * 6] = rank(x[i], out[i, 1], mode, rng)


def cohort(seed, kind, n, workers=6):
    x, out, attempts, flips, gap, original = generate(kind, n, np.random.default_rng([seed, kind, 0]))

    def compute(task):
        part, mode = task
        start = len(x) * part // 16
        end = len(x) * (part + 1) // 16
        key = [seed, kind, mode + 1, part]
        if kind == 5 and mode in (0, 2):
            for i in range(start, end):
                old = original[i]
                out[i, 2 + 6 * mode : 8 + 6 * mode] = rank(x[i], out[i, 1], mode, np.random.default_rng([*key, i]))
                if out[i, 27]:
                    out[i, 28 + mode : 30 + mode] = rank(old, out[i, 26], mode, np.random.default_rng([*key, i]))[:2]
        else:
            block(x[start:end], out[start:end], mode, np.random.default_rng(key))

    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(compute, [(p, m) for p in range(16) for m in range(4)]))
    return x, out, {"attempts": attempts, "flags": len(out), "paired_flag_flips": flips, "paired_max_score_gap": gap}
