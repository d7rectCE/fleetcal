"""A rolling external bank and time-uniform joint control on a finite rank grid."""

import itertools
import sys
from pathlib import Path

import numpy as np
from numba import njit
from scipy.special import ndtr

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "monitoring_tools"
sys.path.insert(0, str(TOOLS))
import blocks

METHODS = ("spend-U", "clip-U", "shape-U", "grid-clip", "grid-shape")
WEIGHTS = ("even", "front")
SCENARIOS = ("null", "turnover", "late", "stress")
Q = 4096
F = 1 << 20
S = 1 << 34
N = {10: 4000, 100: 44000}
H = 24
BATCH = 500
RUNS = 80
COHORT = RUNS * BATCH
PARAM = {}
CONFIGS = list(itertools.product(N, range(2), range(4)))


def name(k, d, z, c, i):
    return f"k{k}-d{d}-z{z}-c{c}-{i:03d}.npz"


def jobs():
    return [(name(*key, c, i), (*key, c, i)) for key in CONFIGS for c in (0, 1) for i in range(RUNS)]


def seed(k, d, z, c, i, r, small=False):
    return np.random.default_rng([20261212155, 2, k, d, z, c, i, r] + ([99] if small else []))


@njit(nogil=True)
def slopes(k, n, step, bound, discrete, limit_last):
    # All charges use exact integers, rounded up before multiplication.
    vals = np.empty((2, 24 * k), np.int64)
    inverse = np.array([(S + j - 1) // j for j in range(1, 24 * k + 1)], dtype=np.int64)
    for w in range(2):
        for i in range(1, 24 * k + 1):
            num = 23 if i <= k else 3
            den = 1840 * k
            if w == 0:
                num = 1
                den = 480 * k
            # Bound on count-units per test is at most 5.5.
            # Do not multiply by 2^20 until after the division.
            whole = (n * num * S) // den
            rem = (n * num * S) % den
            allowed = whole if discrete else whole * step + (rem * step) // den
            left = 0
            right = bound * step // i + 1 if limit_last else bound * step + 1
            while right - left > 1:
                h = (left + right) // 2
                cost = 0
                last = 0
                for j in range(1, i + 1):
                    number = min(h * j, bound * step)
                    value = number // step if discrete else number
                    cost += (value - last) * inverse[j - 1]
                    if cost > allowed or number >= bound * step:
                        break
                    last = value
                if cost > allowed:
                    right = h
                else:
                    left = h
            vals[w, i - 1] = left
    return vals


def params(k):
    n = N[k]
    size = H * k
    q = n // (20 * k)
    j = np.arange(1, size + 1)
    weights = np.stack([np.full(size, n / (20 * size)), np.where(j <= k, 23, 3) * n / (1840 * k)])
    harmonic = weights / np.cumsum(1.0 / j)
    shape = slopes(k, n, F, q, False, False)
    clip = slopes(k, n, Q, n // 20, True, True)
    grid = slopes(k, n, Q, q, True, False)
    for i in range(size):
        for arr, step, integer in [(shape, F, False), (clip, Q, True), (grid, Q, True)]:
            v = j[: i + 1]
            # Independent price check for both weight schedules and every time.
            p = np.minimum(q, v[:, None] * arr[:, i] / step)
            if integer:
                p = np.floor(p)
            price = np.sum(np.diff(p, axis=0, prepend=0) / v[:, None], axis=0)
            assert np.all(price <= weights[:, i] + 1e-11)
    assert np.all(grid >= clip)
    return weights, harmonic, shape, clip, grid


def rolling(u, n, rng):
    # One shared bank within a history, one fourth replaced at each step.
    m, k, t = u.shape
    x = u.reshape(-1, t)
    ranks = np.ones(x.shape, np.int32)
    for b in range(t + 3):
        start = max(0, b - 3)
        stop = min(t, b + 1)
        cuts = x[:, start:stop]
        order = cuts.argsort(axis=1)
        remain = np.full(len(x), n // 4 - int(b % 4 == 0), np.int64)
        total = n // 4 - int(b % 4 == 0)
        prev = np.zeros(len(x))
        row = np.arange(len(x))
        for j in range(stop - start):
            col = order[:, j]
            y = cuts[row, col]
            remain -= rng.binomial(remain, (y - prev) / (1 - prev))
            ranks[row, start + col] += total - remain
            prev = y
    return ranks.reshape(m, k, t)


def origins_and_ranks(k, d, z, c, i, n, small):
    rng = seed(k, d, z, c, i, 0, small)
    phi, rho = ((0.0, 0.0), (0.7, 0.3))[d]
    origin = rng.integers(0, k, n, dtype=np.int32)
    x = rng.standard_normal((n, k, H)) * np.sqrt(1.0 - rho)
    x += rng.standard_normal((n, 1, H)) * np.sqrt(rho)
    if phi:
        for j in range(1, H):
            x[:, :, j] *= np.sqrt(1 - phi * phi)
            x[:, :, j] += phi * x[:, :, j - 1]
    if z == 1:
        for j in (0, 12):
            x[:, :, j : j + 12] += (
                3 * (((np.arange(k) - origin[:, None] - j // 12 * (k // 10)) % k < k // 10)[:, :, None])
            )
    if z == 2:
        x[:, :, 6:] += 3 * (((np.arange(k) - origin[:, None]) % k < k // 10)[:, :, None])
    if z == 3:
        x[:, :, 12:] += 0.75
    u = ndtr(-x)
    empty = u > 0.2
    u[empty] = 0.2
    ranks = rolling(u, N[k], seed(k, d, z, c, i, 1, small))
    ranks[empty | (ranks > N[k] // (20 * k))] = 0
    return origin, np.ascontiguousarray(ranks.transpose(0, 2, 1)).reshape(n, k * H)


@njit(nogil=True)
def counts(idx, rank, jitter, origin, k, z, weights, harmonic, shape, clip, grid):
    n = len(origin)
    q = 20 if k == 10 else 22
    # Sufficient outcomes include each history's largest FDP over all K*T tests.
    v = np.zeros((n, 2, 5, 24), np.int16)
    d = np.zeros((n, 2, 5), np.int16)
    mx = np.zeros((n, 2, 5), np.float64)
    neg = np.zeros((n, 2), np.int16)
    r = np.zeros((n, 2, 5), np.int16)
    for h in range(len(idx)):
        row = idx[h] // (24 * k)
        i = idx[h] % (24 * k)
        t = i // k
        address = i % k
        origin0 = origin[row] + (k // 10 if z == 1 and t >= 12 else 0)
        active = (z == 1 or (z == 2 and t >= 6)) and (address - origin0) % k < k // 10
        x = rank[h] - jitter[h]
        for w in range(2):
            a = r[row, w]
            hit0 = x <= weights[w, i]
            hit1 = x <= min(q, harmonic[w, i] * (a[1] + 1))
            hit2 = x * F <= min(q * F, shape[w, i] * (a[2] + 1))
            hit3 = rank[h] * Q <= min(q * Q, clip[w, i] * (a[3] + 1))
            hit4 = rank[h] * Q <= min(q * Q, grid[w, i] * (a[4] + 1))
            if hit1 and not hit2:
                neg[row, w] += 1
            for b, ok in enumerate((hit0, hit1, hit2, hit3, hit4)):
                if ok:
                    a[b] += 1
                    if active:
                        d[row, w, b] += 1
                    else:
                        v[row, w, b, t] += 1
                    mx[row, w, b] = max(mx[row, w, b], (a[b] - d[row, w, b]) / a[b])
    return v, d, mx, neg


def compute(k, d, z, c, i, n=BATCH, small=False):
    origin, ranks = origins_and_ranks(k, d, z, c, i, n, small)
    idx = np.flatnonzero(ranks).astype(np.int32)
    values = ranks.ravel()[idx].astype(np.int32)
    jitter = seed(k, d, z, c, i, 2, small).random(len(idx))
    v, good, mx, neg = counts(idx, values, jitter, origin, k, z, *PARAM[k])
    return {"origin": origin, "indices": idx, "ranks": values, "false": v, "good": good, "worst": mx, "missing": neg}


def smoke():
    for k, size in N.items():
        PARAM[k] = params(k)
        assert np.all(PARAM[k][3][0, 0] < Q)
        for z in range(4):
            obj = compute(k, z % 2, z, 0, 0, 10, True)
            idx = obj["indices"]
            vals = obj["ranks"]
            jitter = seed(k, z % 2, z, 0, 0, 2, True).random(len(idx))
            for w in range(2):
                for b in range(5):
                    orig = obj["origin"]
                    v = np.zeros((len(orig), 24), int)
                    d = np.zeros(len(orig), int)
                    mx = np.zeros(len(orig))
                    for h, u in enumerate(idx):
                        row, i = divmod(int(u), 24 * k)
                        t, j = divmod(i, k)
                        r = int(v[row].sum() + d[row] + 1)
                        q = size // (20 * k)
                        a = PARAM[k][b][w, i]
                        if b < 3:
                            level = a if b == 0 else min(q, a * r / (1 if b == 1 else F))
                            detected = vals[h] - jitter[h] <= level
                        else:
                            detected = vals[h] <= min(q, a * r // Q)
                        if detected:
                            shift = int(t >= 12 and z == 1) * int(k // 10)
                            changed = ((j - orig[row] - shift) % k < k // 10) and (z == 1 or (z == 2 and t >= 6))
                            if changed:
                                d[row] += 1
                            else:
                                v[row, t] += 1
                            mx[row] = max(mx[row], v[row].sum() / r)
                    np.testing.assert_array_equal(v, obj["false"][:, w, b])
                    np.testing.assert_array_equal(d, obj["good"][:, w, b])
                    np.testing.assert_array_equal(mx, obj["worst"][:, w, b])
    # At a common argument, exact expectation and lag-one covariance from overlap.
    fixed = np.full((12000, 1, 6), 0.1)
    y = rolling(fixed, 4000, np.random.default_rng(41322))[:, 0, :]
    np.testing.assert_allclose(y.mean(0), 400.9, atol=0.7)
    assert abs(np.corrcoef(y[:, 0], y[:, 1])[0, 1] - 0.75) < 0.025
    assert abs(np.corrcoef(y[:, 0], y[:, 4])[0, 1]) < 0.035


def summarize(fetch):
    out = {}
    gains = {}
    for k, d, z in CONFIGS:
        files = [fetch(name(k, d, z, c, i)) for c in range(2) for i in range(RUNS)]
        packed = []
        for key in ["false", "good", "worst", "missing"]:
            packed.append(np.concatenate([file[key] for file in files]))
        false, good, worst, missing = packed
        target = k // 10 * (24 if z == 1 else 18) if z in (1, 2) else 0
        n = 2 * COHORT
        assert np.all(good <= target)
        for w, scheme in enumerate(WEIGHTS):
            key = f"{k}-{d}-{SCENARIOS[z]}-{scheme}"
            cell = {}
            total = false[:, w].sum(axis=-1)
            for b, method in enumerate(METHODS):
                v = total[:, b]
                y = good[:, w, b]
                fdp = v / np.maximum(v + y, 1)
                high = worst[:, w, b]
                assert np.all(fdp <= high)
                if target == 0:
                    assert np.array_equal(fdp, high)
                silent = w == 0 and b in (3, 4)
                if silent:
                    assert not (v + y).any()
                ci = []
                for x in (fdp, high):
                    if silent:
                        ci.append([0.0, 0.0])
                    elif target:
                        ci.append(blocks.emp(float(x.mean()), float(x.var(ddof=1)), n, 1, 0.05 / 320))
                    else:
                        ci.append(blocks.cp(int(x.sum()), n, 0.05 / 320))
                vj = false[:, w, b, :]
                bounds = [
                    [0.0, 0.0] if silent else blocks.emp(float(t.mean()), float(t.var(ddof=1)), n, k, 0.05 / 7680)
                    for t in vj.T
                ]
                cell[method] = {
                    "fdr": float(fdp.mean()),
                    "max_fdp": float(high.mean()),
                    "ci": ci,
                    "hit": float(y.mean() / target) if target else None,
                    "v": float(v.mean() / 24),
                    "v_series": vj.mean(axis=0).tolist(),
                    "v_ci": bounds,
                    "active": float(np.mean(v + y > 0)),
                    "replications": high.reshape(2, -1).mean(1).tolist(),
                    "result": "silent"
                    if not (v + y).any()
                    else "above"
                    if ci[1][0] > 0.05
                    else "within"
                    if ci[1][1] <= 0.05
                    else "open",
                }
            out[key] = cell
            if target:
                diff = (good[:, w, 2] - good[:, w, 1]) / target
                gains[key] = {
                    "mean": float(diff.mean()),
                    "ci": blocks.emp(float(diff.mean()), float(diff.var(ddof=1)), n, 1, 0.05 / 32, -1.0),
                    "not_nested": int(missing[:, w].sum()),
                }
    verdict = (
        "pass"
        if all(x["ci"][0] > 0 for x in gains.values())
        else "reject"
        if any(x["ci"][1] <= 0 for x in gains.values())
        else "open"
    )
    return {
        "cells": out,
        "gain": gains,
        "verdict": verdict,
        "slopes": {str(k): [x.tolist() for x in PARAM[k]] for k in N},
    }


if __name__ == "__main__":
    blocks.run(HERE, smoke, jobs(), compute, summarize, workers=7, group=28)
