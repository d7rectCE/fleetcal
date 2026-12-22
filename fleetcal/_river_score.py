"""Numerical replay for River 0.26.1. No fastmath: reset decisions use strict comparisons."""

import math

import numba as nb
import numpy as np


@nb.njit(cache=True)
def ph_replay(x, params):
    warm, delta, threshold, alpha, mode = params
    n = 0
    mean = up = down = 0.0
    low = math.inf
    high = -1.0
    score = maximum = -math.inf
    flag = False
    for v in x:
        if flag:
            n = 0
            mean = up = down = 0.0
            low = math.inf
            high = -1.0
            flag = False
        n += 1
        mean += (1.0 / n) * (v - mean)
        dev = v - mean
        up = alpha * up + dev - delta
        down = alpha * down + dev + delta
        low = min(low, up)
        high = max(high, down)
        score = -math.inf
        if n >= warm:
            score = up - low if mode == 1 else high - down if mode == -1 else max(up - low, high - down)
            flag = score > threshold
            maximum = max(maximum, score)
    return score, flag, maximum


@nb.njit(cache=True)
def ddm_replay(x, params):
    warm, threshold = params[:2]
    n = 0
    mean = 0.0
    minimum = math.inf
    p0 = s0 = 0.0
    score = -math.inf
    flag = False
    for v in x:
        if flag:
            n = 0
            mean = 0.0
            minimum = math.inf
            flag = False
        n += 1
        mean += (1.0 / n) * (v - mean)
        score = -math.inf
        if n > warm:
            sd = math.sqrt(mean * (1 - mean) / n)
            if mean + sd <= minimum:
                p0, s0 = mean, sd
                minimum = mean + sd
            score = (mean + sd) - (p0 + threshold * s0)
            flag = score > 0
    return score, flag


@nb.njit(cache=True)
def adwin_replay(x, params):
    """Binary totals are exact. Rebuild bucket boundaries before the first shrink.

    Mirrors rust_src/adwin.rs, River 0.26.1. Each merge replaces the two
    oldest size-s buckets with one size-2s bucket. River's Python wrapper
    resets on the next update, so later cuts in a positive step never affect
    the next score. Report the maximum margin among cuts actually reached.
    """
    delta, clock, limit, min_len, grace = params
    size = int(limit)
    buckets = np.empty(64, np.int64)
    prefix = np.empty(len(x) + 1)
    prefix[0] = 0.0
    n = 0
    total = variance = 0.0
    flag = False
    score = -math.inf
    for v in x:
        if flag:
            n = 0
            total = variance = 0.0
            flag = False
        n += 1
        if n > 1:
            dev = v - total / (n - 1)
            variance += (n - 1) * dev * dev / n
        total += v
        prefix[n] = total
        score = -math.inf
        if n % int(clock) != 0 or n <= grace or n < 2 * min_len:
            continue
        count = n
        levels = 0
        while count:
            merged = max(0, (count - size + 1) // 2)
            buckets[levels] = count - 2 * merged
            count = merged
            levels += 1
        dp = math.log(2 * math.log(n) / delta)
        a = 0
        for level in range(levels - 1, -1, -1):
            for _ in range(buckets[level]):
                a += 1 << level
                b = n - a
                if min(a, b) < min_len:
                    continue
                m = 1.0 / (a - min_len + 1.0) + 1.0 / (b - min_len + 1.0)
                eps = math.sqrt(2.0 * m * (variance / n) * dp) + (2.0 / 3.0) * dp * m
                margin = abs(prefix[a] / a - (total - prefix[a]) / b) - eps
                score = max(score, margin)
                if margin > 0:
                    flag = True
                    break
            if flag:
                break
    return score, flag


@nb.njit(cache=True)
def _plane(x):
    # Odd zero-based indices correspond to internal even observations.
    d = (len(x) - 1) // 2
    z = np.empty(d)
    y = x[1 : 2 * d : 2].copy()
    for i in range(d):
        z[i] = x[2 * i] + x[2 * i + 2]
    # Remove an offset first so identically constant columns stay constant.
    z -= z[0]
    z -= z.mean()
    zy = y - y[0]
    zy -= zy.mean()
    sz = math.sqrt(np.sum(z * z))
    if sz > 0:
        z /= sz
        zy -= z * np.sum(zy * z)
    radius = math.sqrt(np.sum(zy * zy))
    return y - zy, z, radius


@nb.njit(cache=True)
def _rotate(work, fit, z, radius, noise, rng):
    for i in range(len(noise)):
        noise[i] = rng.standard_normal()
    noise -= noise.mean()
    coeff = 0.0
    for i in range(len(noise)):
        coeff += noise[i] * z[i]
    sq = 0.0
    for i in range(len(noise)):
        noise[i] -= coeff * z[i]
        sq += noise[i] * noise[i]
    if sq == 0.0:
        return False
    scale = radius / math.sqrt(sq)
    for i in range(len(noise)):
        work[2 * i + 1] = fit[i] + scale * noise[i]
    return True


@nb.njit(cache=True)
def gaussian_rank(x, params, score, stop, cap, rng):
    if len(x) < 7 or score == -math.inf:
        return 1, 1, 0
    fit, z, radius = _plane(x)
    if radius <= 1e-12 * max(1.0, np.max(np.abs(x))):
        return 1, 1, 0
    work = x.copy()
    noise = np.empty(len(z))
    hits = 0
    for j in range(1, cap + 1):
        if not _rotate(work, fit, z, radius, noise, rng):
            return 1, 1, j
        shadow = ph_replay(work, params)[0]
        if shadow >= score:
            hits += 1
            if hits == stop:
                return hits, j, j
    return hits + 1, cap + 1, cap


@nb.njit(cache=True)
def _runs(x):
    counts = np.zeros(2, dtype=np.int64)
    runs = np.zeros(2, dtype=np.int64)
    last = -1
    for v in x:
        b = int(v)
        counts[b] += 1
        if last != b:
            runs[b] += 1
        last = b
    return counts, runs


@nb.njit(cache=True)
def _chain(work, first, counts, runs, rng):
    # Uniformly distribute each symbol's internal separators over its gaps.
    left = counts.copy()
    remaining = runs.copy()
    b = int(first)
    for i in range(len(work)):
        work[i] = b
        left[b] -= 1
        if left[b] == 0 or (remaining[b] > 1 and rng.integers(0, left[b]) < remaining[b] - 1):
            remaining[b] -= 1
            b = 1 - b


@nb.njit(cache=True)
def binary_rank(x, params, kind, score, stop, cap, rng):
    if score == -math.inf:
        return 1, 1, 0
    # At the first global DDM check the margin is (1-threshold)*sd.
    # Counts already fix sd. Never rank roundoff in the streaming mean.
    if kind == 1 and len(x) == params[0] + 1:
        return 1, 1, 0
    counts, runs = _runs(x)
    if (runs[0] <= 1 or runs[0] == counts[0]) and (runs[1] <= 1 or runs[1] == counts[1]):
        return 1, 1, 0
    work = x.copy()
    hits = 0
    for j in range(1, cap + 1):
        _chain(work, x[0], counts, runs, rng)
        shadow = (ddm_replay(work, params) if kind == 1 else adwin_replay(work, params))[0]
        if shadow >= score:
            hits += 1
            if hits == stop:
                return hits, j, j
    return hits + 1, cap + 1, cap
