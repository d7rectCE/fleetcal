"""Shared histories. All thresholds are fixed before the monitored period."""

import math
import sys
from pathlib import Path

import numpy as np
from numba import njit
from scipy.special import logit
from scipy.stats import binom

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E249-deadline-mixture"))
from core import W, row, scores

M = np.array([56500, 9000])
P = np.array([0.06, 0.66])
SD = np.sqrt(P * (1 - P) / M)
LOW = P - 8 * SD
HIGH = P + 8 * SD
FINE = P[:, None] + SD[:, None] * np.arange(-64, 65) / 8
GRID = FINE[:, ::4]
CAP = 0.07
EPS = 1e-8


def zone():
    return [
        np.arange(math.ceil(m * (p - 3.8 * d)), math.floor(m * (p + 3.8 * d)) + 1)
        for m, p, d in zip(M, P, SD, strict=True)
    ]


def bins():
    rows = zone()
    z0, z1 = [(y / m - p) / d for m, p, d, y in zip(M, P, SD, rows, strict=True)]
    z0 = z0[:, None]
    z1 = z1[None, :]
    raw = 10 * (0.22 * z0 + 0.205 * z1 + 0.013 * (z0**2 + z1**2 - 2))
    assert np.min(np.abs(raw - np.floor(raw) - 0.5)) > 1.0e-10
    return np.rint(raw).astype(int)


K = bins()
LABELS = np.arange(K.min(), K.max() + 1)
TH = 91 * np.exp(LABELS / 10)
TAIL = 0.05 / (2 * (len(TH) * GRID.shape[1] ** 2 + 10))


def bank(grid):
    pmf = [binom.pmf(y[None, :], m, v[:, None]) for y, m, v in zip(zone(), M, grid, strict=True)]
    weights = np.stack([pmf[0] @ (K == k) @ pmf[1].T for k in LABELS])
    np.testing.assert_allclose(weights.sum(axis=0), np.outer(*[p.sum(axis=1) for p in pmf]), atol=1.0e-11)
    assert np.max(weights.sum(axis=0)) <= 1 + 1.0e-10
    return weights


def tails():
    outside = []
    for y, m, lo, hi in zip(zone(), M, LOW, HIGH, strict=True):
        outside.extend([float(binom.sf(y[0] - 1, m, lo)), float(binom.cdf(y[-1], m, hi))])
    short = 0.0
    for u, n in ((-0.04, M[1]), (0.04, 99 * 719 - M[0])):
        t = np.diag([1, np.exp(u)]) @ np.array([1 - P, P]).T
        log = 99 * math.log(np.array([0.85, 0.15]) @ np.linalg.matrix_power(t, 719) @ np.ones(2))
        short += math.exp(log - u * n)
    return outside, short


def last(a, b):
    v = a / (1 - b + a)
    return v + (0.15 - v) * (b - a) ** 719


def factors(axis, n):
    l, r = axis[:-1], axis[1:]
    v = np.clip(0.5, l, r)
    return np.exp(n * v * (1 - v) * (logit(r) - logit(l)) ** 2 / 8)


def interpolate(u):
    v = u
    for i in range(2):
        j = np.clip(np.arange(129) // 4, 0, 31)
        eta = logit(GRID[i])
        weight = (logit(FINE[i]) - eta[j]) / (eta[j + 1] - eta[j])
        assert min(weight) >= 0 and max(weight) <= 1
        factor = factors(GRID[i], 1439)[j]
        # At coincident knots no cost. For other values use the full cell bound.
        factor[::4] = 1
        if not i:
            v = v.transpose(0, 2, 1)
        v = ((1 - weight) * v[:, :, j] + weight * v[:, :, j + 1]) * factor
        if not i:
            v = v.transpose(0, 2, 1)
    return v


def certify(u, weights):
    joint = (interpolate(u) * weights).sum(axis=0) + EPS
    mx = np.maximum.reduce([joint[i : i + 128, j : j + 128] for i in range(2) for j in range(2)])
    factor = np.outer(*[factors(axis, 1439 + m) for axis, m in zip(FINE, M, strict=True)])
    cell = mx * factor + EPS
    i, j = np.unravel_index(cell.argmax(), cell.shape)
    return {
        "upper": float(cell[i, j]),
        "A_upper": float(joint[64, 64]),
        "worst_cell": [FINE[0, i : i + 2].tolist(), FINE[1, j : j + 2].tolist()],
        "max_fine_factor": float(factor.max()),
        "max_node": float(joint.max()),
    }


@njit
def decisions(paths, flags, dates, thresholds):
    # Records for moment sums. No crossings have weight zero.
    n = len(paths)
    counts = np.zeros((len(thresholds), n, 5), np.int16)
    inv = np.zeros((len(thresholds), n))
    stops = np.zeros((len(thresholds), n), np.int16)
    gap = 1.0e10
    for i, path in enumerate(paths):
        z = scores(path, 720, 192, W)
        v = np.zeros(4, np.int64)
        k = 0
        for j in range(720):
            v[2 * path[j + 719] + path[j + 720]] += 1
            if not flags[i, j]:
                continue
            d = z[j, 2]
            gap = min(gap, abs(d / thresholds[k] - 1))
            if d < thresholds[k]:
                continue
            logmax = row(v[0], v[1], 0.06, LOW[0], HIGH[0]) + row(v[2], v[3], 0.66, LOW[1], HIGH[1])
            guard = 1.3 * math.exp(logmax) / z[j, 0]
            gap = min(gap, abs(guard / CAP - 1))
            if guard > CAP:
                continue
            while k < len(thresholds):
                gap = min(gap, abs(d / thresholds[k] - 1))
                if d < thresholds[k]:
                    break
                counts[k, i, :4] = v
                counts[k, i, 4] = path[719]
                inv[k, i] = 1 / z[j, 0]
                stops[k, i] = j + 1
                k += 1
            if k == len(thresholds):
                break
    return counts, inv, stops, gap


def powers():
    return [
        np.stack([((1 - g) / (1 - p)) ** np.arange(721)[:, None], (g / p) ** np.arange(721)[:, None]])
        for g, p in zip(GRID, P, strict=True)
    ]


def moments(counts, inv):
    u, v = powers()
    p = last(GRID[0, :, None], GRID[1, None, :])
    assert max(np.max(p / 0.15), np.max((1 - p) / 0.85)) < 1.3
    sums = np.zeros((2, len(TH), len(p), len(p)))
    for k in range(len(TH)):
        for bit, ratio in enumerate(((1 - p) / 0.85, p / 0.15)):
            sel = (inv[k] > 0) & (counts[k, :, 4] == bit)
            a, b, c, d = counts[k, sel, :4].T
            left = u[0, a] * u[1, b] * inv[k, sel, None]
            right = v[0, c] * v[1, d]
            sums[0, k] += (left.T @ right) * ratio
            sums[1, k] += ((left * left).T @ (right * right)) * (ratio * ratio)
    return sums


def upper(total, squares, n, limit):
    mean = total / n
    var = np.maximum(0, (squares - total * mean) / (n - 1))
    r = np.log(2 / TAIL)
    return mean + np.sqrt(2 * var * r / n) + 7 * limit * r / (3 * (n - 1)) + EPS
