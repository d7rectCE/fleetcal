"""E249. Positive rolling sums, stopped likelihoods and E237 upper envelopes."""

import math
import sys
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E236-markov-stream"))
from stream_core import check_generator, e, generate

A = np.array([0.94, 0.06, 0.34, 0.66])
Q = np.array([0.82, 0.18, 0.22, 0.78])
NULL = np.array([A, [0.92, 0.08, 0.32, 0.68], [0.925, 0.075, 0.30, 0.70]])
PRICE = (0.5, 1.0, 120.0, 200.0)
NAMES = ("known", "rho_fixed", "free")
W = np.exp(-np.arange(721) / 10.0)


@njit
def row(n0, n1, base, lo, hi):
    if not n0 + n1:
        return 0.0
    p = max(lo, min(hi, n1 / (n0 + n1)))
    out = 0.0
    if n0:
        out += n0 * math.log((1 - p) / (1 - base))
    if n1:
        out += n1 * math.log(p / base)
    return out


@njit
def envelope(n, narrow):
    return row(n[0], n[1], 0.06, 0.0599 if narrow else 0.0, 0.0601 if narrow else 1.0) + row(
        n[2], n[3], 0.66, 0.65975 if narrow else 0.0, 0.66025 if narrow else 1.0
    )


@njit
def fixed(n):
    lo, hi = 0.0, 0.4
    for _ in range(40):
        u = (lo + hi) / 2
        g = n[1] / u - n[0] / (1 - u) + n[3] / (u + 0.6) - n[2] / (0.4 - u)
        if g > 0:
            lo = u
        else:
            hi = u
    # Coordinatewise maxima on the remaining interval bound the product.
    return (
        n[0] * math.log((1 - lo) / 0.94)
        + n[1] * math.log(hi / 0.06)
        + n[2] * math.log((0.4 - lo) / 0.34)
        + n[3] * math.log((hi + 0.6) / 0.66)
    )


@njit
def mask(offsets, ticks):
    out = np.zeros((len(offsets) // 5, 720), np.bool_)
    for i in range(len(out)):
        for j in range(offsets[5 * i], offsets[5 * i + 5]):
            out[i, ticks[j] - 1] = True
    return out


@njit
def scores(path, m, w, decay):
    """a, b, d at each tick. Use positive prefix/suffix sums in disjoint blocks."""
    h = len(path) - m
    s = h - w + 1
    z = np.empty((h, 3))
    inv = np.empty(s)
    lr = 1.0
    left = np.empty((s, 2))
    right = np.empty((s, 2))
    for j in range(s):
        inv[j] = 1 / lr
        for k in range(2):
            left[j, k] = inv[j] * (decay[j] if k else 1.0)
            if j % w:
                left[j, k] += left[j - 1, k]
        edge = 2 * path[m + j - 1] + path[m + j]
        lr *= Q[edge] / A[edge]
    for j in range(s - 1, -1, -1):
        for k in range(2):
            right[j, k] = inv[j] * (decay[j] if k else 1.0)
            if j < s - 1 and (j + 1) % w:
                right[j, k] += right[j + 1, k]
    lr = 1.0
    past = 0.0
    for j in range(h):
        edge = 2 * path[m + j - 1] + path[m + j]
        lr *= Q[edge] / A[edge]
        if j < s:
            past += inv[j]
        z[j, 0] = (past * lr + max(0, s - j - 1)) / s
        first = max(0, j - w + 1)
        last = min(s - 1, j)
        for k in range(2):
            if first // w == last // w:
                v = left[last, k] if first % w == 0 else right[first, k]
            else:
                v = right[first, k] + left[last, k]
            if k:
                v *= decay[w - 1] / decay[j]
            z[j, k + 1] = v * lr / s
    return z


@njit
def analyze(paths, flags):
    # tau is 0 for no action. 0 standalone, 1 OR, 2:5 K=1, 5:8 K=100.
    tau = np.zeros((len(paths), 8), np.int16)
    estimates = np.zeros((len(paths), 2, 3))
    upper = np.zeros((len(paths), 3, 4))
    nearest = 1.0e99
    for i in range(len(paths)):
        path = paths[i]
        z = scores(path, 720, 192, W)
        alln = np.zeros(4, np.int64)
        n = np.zeros(4, np.int64)
        ratio = np.ones(3)
        for j in range(1, 1440):
            edge = 2 * path[j - 1] + path[j]
            alln[edge] += 1
            for k in range(1, 3):
                ratio[k] *= NULL[k, edge] / A[edge]
            t = j - 719
            if t <= 0:
                continue
            n[edge] += 1
            a, b, d = z[t - 1]
            if not (0 < d <= b * (1 + 1e-10) and b <= a * (1 + 1e-10)):
                raise ArithmeticError("invalid active window")
            for k in range(3):
                for l in range(4):
                    upper[i, k, l] = max(upper[i, k, l], (b - PRICE[l] * ratio[k]) / a)
            if tau[i, 1] == 0:
                nearest = min(nearest, abs(d - 90))
                if d >= 90:
                    for k in range(2):
                        if not tau[i, k] and (k == 0 or flags[i, t - 1]):
                            tau[i, k] = t
                            estimates[i, k, 0] = 1 / a
                            estimates[i, k, 1] = 1.005 * math.exp(envelope(n, True)) / a
                            estimates[i, k, 2] = b / a
            if not flags[i, t - 1] or a < 20 * (1 - 1.0e-10):
                continue
            for o in range(2):
                start = 2 + 3 * o
                threshold = 2000.0 if o else 20.0
                if tau[i, start + 2] or a < threshold * (1 - 1.0e-10):
                    continue
                gain = math.log(a / threshold)
                for k in range(3):
                    if tau[i, start + k]:
                        continue
                    penalty = 0.0 if k == 0 else (fixed(alln) if k == 1 else envelope(alln, False))
                    if gain >= penalty + 1.0e-9:
                        tau[i, start + k] = t
    return tau, estimates, upper, nearest


def compute(seed, law, n, pilot=False):
    x, s, h, hs = generate(seed, law, n)
    check_generator(seed, law, x[:2], s[:2])
    offsets, ticks = e.histories(x)
    e.check_reference(x, offsets, ticks, 6 if pilot else 1)
    f = mask(offsets, ticks)
    tau, y, z, gap = analyze(x, f)
    if gap < 1e-8:
        raise ArithmeticError("threshold rounding audit required")
    if pilot:
        from checks import direct

        for i in range(3):
            direct(x[i], f[i], tau[i], y[i], z[i])
    return (
        s,
        tau,
        y,
        z,
        {"seed": seed, "law": law, "n": n, "uniforms": h, "dates": hs, "min_gap": gap, "flags": len(ticks)},
    )
