"""E255, independent reference transitions only. No detector reset at a bet."""

import math
import sys
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E249-deadline-mixture"))
from core import e, mask

LAWS = np.array(
    [
        [1500, 600, 6600, 600, 6600],
        [1500, 600, 6600, 1800, 7800],
        [1500, 750, 7000, 1875, 8125],
        [1000, 1000, 1000, 4000, 4000],
    ],
    np.int64,
)


@njit
def draw(u, s, law):
    paths = np.empty(u.shape, np.uint8)
    for i in range(len(paths)):
        paths[i, 0] = u[i, 0] < law[0]
        for j in range(1, 1440):
            paths[i, j] = u[i, j] < law[1 + paths[i, j - 1] + 2 * int(j >= 719 + s[i])]
    return paths


@njit
def controls(uniforms, law):
    n, g, m = uniforms.shape
    tape = np.empty((n, 2, g * (m - 1) + 1), np.int32)
    sizes = np.zeros((n, 2), np.int32)
    for i in range(n):
        tape[i, :, 0] = 0
        for j in range(g):
            x = int(uniforms[i, j, 0] < law[0])
            for t in range(1, m):
                y = int(uniforms[i, j, t] < law[x + 1])
                a = sizes[i, x]
                tape[i, x, a + 1] = tape[i, x, a] + y
                sizes[i, x] += 1
                x = y
    return tape, sizes


@njit
def plan(path, capacity):
    counts = np.zeros((2, 2), np.int64)
    for j in range(1, 720):
        counts[path[j - 1], path[j]] += 1
    r = np.zeros(2, np.int64)
    p = np.zeros(2)
    for i in range(2):
        n = counts[i].sum()
        v = n / 719
        r[i] = max(1, math.floor(0.95 * capacity * max(0.005, v - 0.05) / (720 * min(1.0, v + 0.28))))
        p[i] = (counts[i, 1] + 0.5) / (n + 1)
    shift = 0.3 * (1 - p[1] + p[0])
    q = np.minimum(0.9 + 0.1 * p, p + shift)
    return r, (q / (1 - q)) * ((1 - p) / p)


@njit
def run_bets(x, tape, sizes, flags, gamma=1.0):
    out = np.zeros((len(x), 4), np.int16)
    minimum = np.ones(len(x))
    gap = 1.0e10
    for i, path in enumerate(x):
        r, lam = plan(path, tape.shape[2] - 1)
        used = np.zeros(2, np.int64)
        z = 0.0
        for t in range(1, 721):
            b = path[718 + t]
            y = path[719 + t]
            a = used[b]
            used[b] += r[b]
            if used[b] > sizes[i, b]:
                out[i, 2] = t
                break
            k = tape[i, b, used[b]] - tape[i, b, a] + y
            p = gamma * k / (r[b] + 1 - k + gamma * k)
            factor = (lam[b] if y else 1.0) / (1 + (lam[b] - 1) * p)
            z = (z + int(t <= 529)) * factor
            evidence = (z + max(0, 529 - t)) / 529
            gap = min(gap, abs(evidence / 2000 - 1))
            if evidence >= 2000:
                if not out[i, 1]:
                    out[i, 1] = t
                if flags[i, t - 1] and not out[i, 0]:
                    out[i, 0] = t
            if evidence > 1:
                minimum[i] = min(minimum[i], 1 / evidence)
        out[i, 3] = int(r[1])
    return out, minimum, gap


def flags_for(paths, pilot):
    off, tick = e.histories(paths)
    if pilot:
        e.check_reference(paths, off, tick, 2)
    return mask(off, tick)
