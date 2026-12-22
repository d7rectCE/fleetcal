"""E288 common random numbers and first-entry thresholds. No calibration on test rows."""

import numpy as np
from numba import njit

K = 100
H = 720
W = 120
LIMIT = 721
P_CUT = 12000.0
E_CUT = 1440000.0
CASES = ("cal", "A", "B", "one", "chain", "random")


@njit(cache=True)
def draw(u, starts, b):
    x = np.empty(u.shape, np.uint8)
    for i in range(len(x)):
        x[i, 0] = u[i, 0] < 60
        for j in range(1, 1440):
            prev = x[i, j - 1]
            p = 30 + 250 * prev if b else 24 + 240 * prev + 48 * (j >= 719 + starts[i])
            x[i, j] = u[i, j] < p
    return x


def data(seed, case, block, n=25):
    rng, dates, tie = [np.random.default_rng([seed, CASES.index(case), block, j]) for j in range(3)]
    starts = np.full((n, K), LIMIT, np.int16)
    if case in ("one", "chain", "random"):
        for row in starts:
            t = dates.integers(1, 530)
            if case == "one":
                row[dates.integers(100)] = t
            elif case == "chain":
                i = dates.integers(5) * 20 + dates.integers(11)
                row[i : i + 10] = t
            else:
                row[dates.choice(100, size=10, replace=False)] = t
    x = draw(rng.integers(400, size=(n * K, 1440), dtype=np.uint16), starts.ravel(), case == "B")
    return x, starts.ravel(), tie.random((n * K, 6))


def counts(length=W):
    # distribution indexed by previous bit, running count, current bit
    z = np.zeros((2, length + 1, 2))
    z[:, 0, :] = np.eye(2)
    for _ in range(length):
        a = z @ np.array([[0.94, 0.06], [0.34, 0.66]])
        z[:, :, 0] = a[:, :, 0]
        z[:, 1:, 1] = a[:, :-1, 1]
        z[:, 0, 1] = 0
    return z.sum(axis=2)


PMF = counts()
GT = np.column_stack([PMF[:, ::-1].cumsum(axis=1)[:, ::-1][:, 1:], np.zeros(2)])


@njit(cache=True)
def inputs(x, ties):
    # All estimators are fixed before t=1. Histories never cross address boundaries.
    lr = np.empty((len(x), H))
    sr = np.empty_like(lr)
    pscore = np.empty((len(x), 6))
    plug = np.empty((len(x), 2, H))
    counter = np.zeros((len(x), 2, 2), np.int64)
    for i in range(len(x)):
        for j in range(1, H):
            counter[i, x[i, j - 1], x[i, j]] += 1
    for first in range(0, len(x), 20):
        g = counter[first : first + 20].sum(axis=0)
        probs = np.empty((3, 2))
        probs[0, 0] = 0.06
        probs[0, 1] = 0.66
        for a in range(2):
            probs[2, a] = (g[a, 1] + 0.5) / (g[a, 0] + g[a, 1] + 1)
        for i in range(first, first + 20):
            for a in range(2):
                probs[1, a] = (counter[i, a, 1] + 0.5) / (counter[i, a, 0] + counter[i, a, 1] + 1)
            likelihood = np.empty((3, 2, 2))
            for j in range(3):
                for a in range(2):
                    q = 0.18 if a == 0 else 0.78
                    likelihood[j, a, 0] = (1 - q) / (1 - probs[j, a])
                    likelihood[j, a, 1] = q / probs[j, a]
            r0 = r1 = r2 = 0.0
            for w in range(6):
                b = x[i, 719 + w * W]
                cnt = 0
                for t in range(w * W, (w + 1) * W):
                    prev, bit = x[i, 719 + t], x[i, 720 + t]
                    cnt += bit
                    lr[i, t] = likelihood[0, prev, bit]
                    r0 = (1 + r0) * lr[i, t]
                    r1 = (1 + r1) * likelihood[1, prev, bit]
                    r2 = (1 + r2) * likelihood[2, prev, bit]
                    sr[i, t] = r0
                    plug[i, 0, t] = r1
                    plug[i, 1, t] = r2
                p = GT[b, cnt] + (1 - ties[i, w]) * PMF[b, cnt]
                pscore[i, w] = 1 / p
    return lr, sr, pscore, plug


@njit(cache=True)
def stepup(v, floor):
    # Critical value of a common threshold for each address's inclusion.
    # Values below floor/K can never cause a rejection at any threshold >=floor.
    res = np.zeros_like(v)
    idx = np.empty(100, np.int32)
    val = np.empty(100)
    for first in range(0, len(v), 100):
        for t in range(v.shape[1]):
            m = 0
            for i in range(first, first + 100):
                s = v[i, t]
                if s * 100 < floor:
                    continue
                j = m
                while j and val[j - 1] < s:
                    idx[j] = idx[j - 1]
                    val[j] = val[j - 1]
                    j -= 1
                idx[j] = i
                val[j] = s
                m += 1
            strength = 0.0
            for j in range(m - 1, -1, -1):
                strength = max(strength, (j + 1) * val[j])
                res[idx[j], t] = strength
    return res


@njit(cache=True)
def first(v, c):
    result = np.full(len(v), LIMIT, np.int16)
    scale = H // v.shape[1]
    for i in range(len(v)):
        for j in range(v.shape[1]):
            if v[i, j] >= c:
                result[i] = (j + 1) * scale
                break
    return result


def baselines(x, ties, thresholds=None):
    lr, sr, ps, plug = inputs(x, ties)
    mx = {}
    times = {}
    if thresholds:
        assert thresholds["edBH"] >= 10000 and thresholds["BH"] >= 100
        times["SR_single"] = first(sr, E_CUT / K)
    for name, v, nominal in [
        ("Bonf", ps, P_CUT),
        ("BH", stepup(ps, 100.0), P_CUT),
        ("edBonf", sr, E_CUT),
        ("edBH", stepup(sr, 10000.0), E_CUT),
        ("SR1", plug[:, 0], E_CUT),
        ("SR20", plug[:, 1], E_CUT),
    ]:
        if thresholds is None:
            mx[name] = v.max(axis=1)
        else:
            times[name] = first(v, nominal)
            times[name + "_match"] = first(v, float(thresholds[name]))
            if name == "BH":
                times["BH_block"] = first(v, P_CUT / 6)
    return times, mx, lr
