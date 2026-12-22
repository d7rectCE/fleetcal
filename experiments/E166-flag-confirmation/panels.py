"""Known predictable risk, including an alternating background. Times start at one."""

import math

import numpy as np
from confirm import trace
from numba import njit, prange
from stream import ph_flags

SEEDS = (166013, 166914)
CASES = ("flat", "pairs", "one25", "one45", "all25", "all45", "pulse")
K, T, BLOCK = 5, 1024, 1000
LABELS = (
    "local100",
    "local5",
    "two",
    "three",
    "four",
    "five",
    "global5",
    "raw100",
    "raw5park",
    "mean100",
    "mean5park",
    "retro100",
    "retro5park",
)


def design(case):
    if case not in CASES:
        raise ValueError(case)
    return (
        40000 if case in CASES[:2] else 4000,
        case == "flat",
        0 if case in CASES[:2] else (5 if case.startswith("all") else 1),
        25 if case.endswith("25") else 45,
        536 if case == "pulse" else T,
    )


@njit
def draw(u, flat, changed, a, end):
    y = np.zeros((K, T), np.uint8)
    excess = np.zeros((K, T + 1), np.int32)
    for k in range(K):
        p = 2
        for t in range(T):
            if flat:
                p = 15
            elif k < changed and 512 <= t < end:
                p = a
            elif t % 2 == 0:
                p = 28 if t and y[k, t - 1] else 2
            else:
                p = 30 - p
            excess[k, t + 1] = excess[k, t] + p - 15
            y[k, t] = (u[t, 1] if u[t, 0] < 0.5 else u[t, k + 2]) < p / 100
        if k >= changed:
            assert excess[k].max() - excess[k].min() <= 26
    return y, excess


@njit
def examine(u, flat, changed, a, end):
    # Each row contains (first time, truth of the claim, witnessing flag time).
    # For the park use the largest contribution among valid witnesses if any.
    out = np.zeros((13, 3), np.int16)
    y, excess = draw(u, flat, changed, a, end)
    total = np.zeros(T)
    retro = np.zeros(T)
    witness = np.zeros(T, np.int16)
    best = np.zeros(T)
    for k in range(K):
        x = y[k]
        f = ph_flags(x)
        scores, starts = trace(x, f)
        j = 0
        recent = 0
        suffix = 0.0
        for t in range(T):
            recent += int(x[t])
            if t >= 64:
                recent -= int(x[t - 64])
            if t >= 63 and recent >= 20:
                if k == 0 and not out[9, 0]:
                    out[9, 0] = t + 1
                if not out[10, 0] or t + 1 < out[10, 0]:
                    out[10, 0] = t + 1
            suffix = min(1e100, max(1.0, suffix) * (0.4 / 0.15 if x[t] else 0.6 / 0.85))
            if f[t]:
                j += 1
                if k == 0 and not out[7, 0]:
                    out[7, 0] = t + 1
                if not out[8, 0] or t + 1 < out[8, 0]:
                    out[8, 0] = t + 1
                bad = suffix * math.exp(-0.30 * (0.4 - 0.15) / (0.15 * 0.85)) / (j * (j + 1))
                retro[t] += bad
                if k == 0 and not out[11, 0] and bad >= 2000:
                    out[11, 0] = t + 1
            v = scores[t]
            s = starts[t]
            assert 0 <= s <= t
            valid = s > 0 and excess[k, t + 1] - excess[k, s] > 30
            total[t] += v
            if valid and v > best[t]:
                witness[t] = s
                best[t] = v
            if v >= 100 and not out[k + 1, 0]:
                out[k + 1, 0] = t + 1
                out[k + 1, 1] = valid
                out[k + 1, 2] = s
            if k == 0 and v >= 2000 and not out[0, 0]:
                out[0, 0] = t + 1
                out[0, 1] = valid
                out[0, 2] = s
    for t in range(T):
        if total[t] >= 100 and not out[6, 0]:
            out[6, 0] = t + 1
            out[6, 1] = witness[t] > 0
            out[6, 2] = witness[t]
        if retro[t] >= 100 and not out[12, 0]:
            out[12, 0] = t + 1
    return out


@njit(parallel=True)
def many(noise, flat, changed, a, end):
    out = np.empty((len(noise), 13, 3), np.int16)
    for i in prange(len(noise)):
        out[i] = examine(noise[i], flat, changed, a, end)
    return out


def sample(seed, case, block, n):
    rng = np.random.default_rng([seed, CASES.index(case), block])
    return many(rng.random((n, T, 7)), *design(case)[1:])


def smoke():
    import confirm

    confirm.self_test()
    rng = np.random.default_rng(632)
    for case in CASES:
        _, flat, changed, a, end = design(case)
        test = sample(9, case, 0, 3)
        assert test.shape == (3, 13, 3)
        u = rng.random((T, 7))
        y, truth = draw(u, flat, changed, a, end)
        obs = examine(u, flat, changed, a, end)
        ys, before = draw(u, flat, 0, a, end)
        np.testing.assert_array_equal(y[:, :512], ys[:, :512])
        np.testing.assert_array_equal(y[changed:], ys[changed:])
        if not flat:
            np.testing.assert_array_equal(np.diff(before[:, ::2]), 0)
        # Compare every observed first alarm to a direct enumeration by flag.
        check = np.zeros((K, T))
        for k, x in enumerate(y):
            flags = ph_flags(x)
            for counter, t in enumerate(np.flatnonzero(flags), 1):
                products = np.cumprod(np.where(x[t + 1 :], 0.4 / 0.15, 0.6 / 0.85))
                check[k, t + 1 :] = np.maximum(
                    check[k, t + 1 :],
                    np.minimum(
                        products * math.exp(-0.30 * (0.4 - 0.15) / (0.15 * 0.85)) / (counter * (counter + 1)), 1e100
                    ),
                )
            for col in [0, 1] if k == 0 else [k + 1]:
                hit = obs[col]
                if hit[0]:
                    assert flags[hit[2] - 1] and hit[2] < hit[0]
                    assert hit[1] == int(truth[k, hit[0]] - truth[k, hit[2]] > 30)
        for col, v in enumerate([check[0], *check, check.sum(0)]):
            cross = np.flatnonzero(v >= (100 if col else 2000))
            assert obs[col, 0] == (cross[0] + 1 if cross.size else 0)
    return {"enumerated_cases": len(CASES), "small_parks": 3 * len(CASES)}
