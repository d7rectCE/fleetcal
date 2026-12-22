"""E254. Null probabilities bounded over an entire parameter set."""

import math
import sys
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
for folder in ("E249-deadline-mixture", "E250-stopping-bound", "E251-shared-null"):
    sys.path.insert(0, str(HERE.parent / folder))
from shared import factors

from core import A, W, envelope, row, scores  # isort: skip

D = np.array([[0.0755, 0.6755], [0.0737, 0.703]])
T = np.array([105.0, 99.0])
GRID = (np.linspace(0.025, 0.14, 181), np.linspace(0.4, 0.9, 221))
FIXED = np.linspace(0.025, 0.14, 641)
TAIL = 0.05 / 100000
EPS = 1e-8
LOG = np.log(np.column_stack((1 - D[:, 0], D[:, 0], 1 - D[:, 1], D[:, 1])) / A)


@njit
def max_rho(n, lo, hi):
    for _ in range(40):
        u = (lo + hi) / 2
        g = n[1] / u - n[0] / (1 - u) + n[3] / (u + 0.6) - n[2] / (0.4 - u)
        if g > 0:
            lo = u
        else:
            hi = u
    return (
        n[0] * math.log((1 - lo) / 0.94)
        + n[1] * math.log(hi / 0.06)
        + n[2] * math.log((0.4 - lo) / 0.34)
        + n[3] * math.log((hi + 0.6) / 0.66)
    )


@njit
def scan(paths, flags):
    counts = np.zeros((2, len(paths), 4), np.int64)
    stops = np.zeros((2, len(paths)), np.int16)
    weight = np.zeros((2, len(paths)))
    outside = np.zeros((len(paths), 6))
    gap = 1.0e10
    for i, path in enumerate(paths):
        z = scores(path, 720, 192, W)
        n = np.zeros(4, np.int64)
        for j in range(1, 1440):
            n[2 * path[j - 1] + path[j]] += 1
            t = j - 719
            if t <= 0 or not flags[i, t - 1]:
                continue
            la = math.log(z[t - 1, 0])
            d = z[t - 1, 2]
            for k in range(2):
                if stops[k, i]:
                    continue
                lr = 0.0
                for edge in range(4):
                    lr += LOG[k, edge] * n[edge]
                if d < T[k] * 0.94 * math.exp(lr):
                    continue
                sup = max_rho(n, 0.0, 0.4) if not k else envelope(n, False)
                scaled = d * math.exp(-sup)
                threshold = T[k] * (0.95 * math.exp(lr - sup) + 0.05)
                gap = min(gap, abs(scaled / threshold - 1))
                if scaled < threshold:
                    continue
                stops[k, i] = t
                counts[k, i] = n
                weight[k, i] = math.exp(-la)
                if k == 0:
                    outside[i, 0] = math.exp(max_rho(n, 0.0, 0.025) - la)
                    outside[i, 1] = math.exp(max_rho(n, 0.14, 0.4) - la)
                else:
                    l0 = row(n[0], n[1], 0.06, 0.0, 1.0)
                    l1 = row(n[2], n[3], 0.66, 0.0, 1.0)
                    outside[i, 2] = math.exp(row(n[0], n[1], 0.06, 0.0, 0.025) + l1 - la)
                    outside[i, 3] = math.exp(row(n[0], n[1], 0.06, 0.14, 1.0) + l1 - la)
                    outside[i, 4] = math.exp(row(n[2], n[3], 0.66, 0.0, 0.4) + l0 - la)
                    outside[i, 5] = math.exp(row(n[2], n[3], 0.66, 0.9, 1.0) + l0 - la)
            if stops[0, i] and stops[1, i]:
                break
    return counts, stops, weight, outside, gap


def logrows(u, v, grid, p):
    return u[:, None] * np.log((1 - grid) / (1 - p)) + v[:, None] * np.log(grid / p)


def scale(u, v, p):
    y = v / np.maximum(u + v, 1)
    return u * np.log(np.where(y < 1, 1 - y, 1) / (1 - p)) + v * np.log(np.where(y > 0, y, 1) / p)


def accumulate(n, weight, k):
    select = weight > 0
    a, b, c, d = n[select].T
    logw = np.log(weight[select])
    if not k:
        v = np.exp(logrows(a, b, FIXED, 0.06) + logrows(c, d, FIXED + 0.6, 0.66) + logw[:, None])
        assert np.all(v <= 20 / T[k] + 1.0e-10)
        return np.stack((v.sum(axis=0), (v * v).sum(axis=0)))
    # Normalize each row to avoid very large intermediate powers.
    x = scale(a, b, 0.06)
    y = scale(c, d, 0.66)
    assert np.all(np.exp(x + y + logw) <= 20 / T[k] + 1.0e-10)
    lmat = np.exp(logrows(a, b, GRID[0], 0.06) + (y + logw)[:, None])
    rmat = np.exp(logrows(c, d, GRID[1], 0.66) - y[:, None])
    return np.stack((lmat.T @ rmat, (lmat * lmat).T @ (rmat * rmat)))


def bound(moment, n, k):
    s, t = moment
    v = np.maximum((t - s * s / n) / (n - 1), 0)
    log = math.log(2 / TAIL)
    return s / n + np.sqrt(2 * v * log / n) + 7 * (20 / T[k]) * log / (3 * (n - 1)) + EPS


def certificate(coarse, outside, n, k):
    v = bound(coarse, n, k)
    if not k:
        factor = np.exp(1439 * np.diff(FIXED) ** 2 / (8 * np.minimum(FIXED[:-1], 0.4 - FIXED[1:]) ** 2))
        high = np.maximum(v[:-1], v[1:]) * factor
        peak = [float(FIXED[v.argmax()])]
    else:
        factor = np.outer(*[factors(ax, 1439) for ax in GRID])
        high = np.maximum.reduce([v[a : a + 180, b : b + 220] for a in range(2) for b in range(2)]) * factor
        ix = np.unravel_index(v.argmax(), v.shape)
        peak = [float(g[i]) for g, i in zip(GRID, ix, strict=True)]
    extra = bound(outside, n, k)
    return {
        "upper_EV": float(100 * (max(extra.max(), high.max()) + EPS)),
        "outer_upper": extra.tolist(),
        "peak_node": peak,
        "node_upper": float(v.max()),
        "max_interpolation": float(factor.max()),
    }
