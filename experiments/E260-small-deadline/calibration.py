"""Stopped-path importance ranks. A separate fresh calibration precedes a real period."""

import math

import numpy as np
from kernel import HERE, batches, select
from locked import LOG, PARAM, PRICE, WEIGHTS
from scipy.special import logit
from scipy.stats import beta

BINS = np.array([1, 1.005, 1.01, 1.02, 1.04, 1.08, 1.16, 1.32, 1.64, 2.28, 3.56, 6.12, 11.24, 21.48, 41.96, 82.92])
N = 800000
Q = 0.0005
CAP = 0.08
EPS = 1e-9


def axis(lo, hi, n):
    return np.sin(np.linspace(np.arcsin(np.sqrt(lo)), np.arcsin(np.sqrt(hi)), n + 1)) ** 2


X, Y = axis(0.03, 0.10, 320), axis(0.50, 0.80, 240)


def inflate(axis, size):
    p = np.clip(0.5, axis[:-1], axis[1:])
    return np.exp(np.max(size * p * (1 - p) * np.diff(logit(axis)) ** 2 / 8))


FACTOR = float(inflate(X, 15100) * inflate(Y, 4530))


def index(rows):
    return np.searchsorted(BINS, rows[:, 1], side="right") - 1


def matrix(rows):
    # Maximum-likelihood estimates are within X,Y on every retained row.
    # Each nonnegative rank tail is a sum of separable likelihoods.
    b = index(rows)
    sums = np.zeros((len(BINS), 2, len(X), len(Y)))
    for k in range(len(BINS)):
        ix = np.flatnonzero(b == k)
        for start in range(0, len(ix), 4096):
            d = rows[ix[start : start + 4096]]
            a, c, e, f = d[:, 3:7].T
            left = np.exp(np.outer(a, np.log((1 - X) / 0.94)) + np.outer(c, np.log(X / 0.06)))
            right = np.exp(np.outer(e, np.log((1 - Y) / 0.34)) + np.outer(f, np.log(Y / 0.66)))
            left *= d[:, 2, None]
            assert np.max(left.max(axis=1) * right.max(axis=1)) <= CAP + 1e-10
            sums[k, 0] += left.T @ right
            sums[k, 1] += (left * left).T @ (right * right)
    return np.cumsum(sums[::-1], axis=0)[::-1]


def ranks(mat, n=N):
    if n < 1:
        raise ValueError("need a positive calibration size")
    p = (mat[:, 0].max(axis=(1, 2)) * FACTOR + CAP) / (n + 1) + EPS
    return np.minimum(p, 1)


def fresh():
    import secrets

    seed = secrets.randbits(128)
    blocks = []
    for data in batches(seed, 2, N):
        x, _, bank, flags = data
        blocks.append(select(x, flags, bank, WEIGHTS, PARAM, LOG)[:, 0])
    return {"design": "E260", "n": N, "seed": seed, "tail": ranks(matrix(np.concatenate(blocks))).tolist()}


def cp(k, n, tail=0.001):
    return [float(beta.ppf(tail, k, n - k + 1)) if k else 0.0, float(beta.isf(tail, k + 1, n - k)) if k < n else 1.0]


def veto(mat, n):
    # Empirical Bernstein for both X and X^2. The fourth moment uses X^4 <= CAP^2 X^2.
    total, sq = mat[:, 0], mat[:, 1]
    h = math.log(2 * 2 * total.size / 0.005)

    def eb(s, t, m):
        var = np.maximum(0, (t - s * s / n) / (n - 1))
        return s / n + np.sqrt(2 * var * h / n) + 7 * m * h / (3 * (n - 1)) + 1e-10

    mu = eb(total, sq, CAP)
    var = eb(sq, CAP**2 * sq, CAP**2)
    margin = np.maximum(0, ((Q - EPS - 1e-10) * (N + 1) - CAP) / (N * FACTOR) - mu)
    fail = np.minimum(1, np.exp(-N * margin**2 / (2 * (var + CAP * margin / 3))).sum(axis=(1, 2)))
    return np.minimum.accumulate(np.minimum(1, fail + 1e-12)), mu.max(axis=(1, 2))


def load(seed, law, root=HERE):
    return np.load(root / "results" / f"{seed}-{law}.npy", mmap_mode="r")


def summarize(root=HERE, base=26000):
    combined = 0.0
    result = {"factor": FACTOR, "bins": BINS.tolist(), "calibration_size": N, "series": []}
    for i in range(2):
        cal = load(base + 21 + i, 2, root)
        m = matrix(cal)
        pv = ranks(m)
        print("calibration", i, pv, flush=True)
        combined = combined + m
        row = {"seed": base + 11 + i, "calibration": base + 21 + i, "p": pv.tolist()}
        for j, law in enumerate(("A", "B", "U")):
            a = load(base + 11 + i, j, root)
            b = index(a)
            yes = (b >= 0) & (pv[b] <= Q)
            n = len(a)
            if law != "U":
                k = int(yes.sum())
                row[law] = {"n": n, "count": k, "EV": 100 * k / n, "interval": [100 * p for p in cp(k, n)]}
                continue
            delta = a[:, 0] - a[:, 7]
            timely = (delta >= 0) & (delta < 192)
            k = int((yes & timely).sum())
            hit = int(timely.sum())
            ticks = delta[yes & timely] + 1
            row[law] = {
                "n": n,
                "timely": k,
                "conditional_interval": cp(k, n),
                "raw": hit,
                "raw_interval": cp(hit, n),
                "early": int((yes & (delta < 0)).sum()),
                "late": int((yes & (delta >= 192)).sum()),
                "none": int((~yes).sum()),
                "mean_delay_inclusive": float(ticks.mean()) if k else None,
                "penalized": float((ticks.sum() + 192 * (n - k)) / n),
                "timely_by_bin": np.bincount(b[timely], minlength=len(BINS)).tolist(),
            }
            assert np.all((a[:, 8:] >= 0) & (a[:, 8:] <= 1))
            bounds = a[:, 8:].mean(axis=0) + PRICE / 2000 + math.sqrt(math.log(1 / 0.0005) / (2 * n)) + 1e-8
            row["optimal_upper"] = float(bounds.min())
            row["by_price"] = bounds.tolist()
            combined += matrix(a)
        result["series"].append(row)
    bad, mu = veto(combined, 2400000)
    result["veto_upper"] = bad.tolist()
    result["mean_upper"] = mu.tolist()
    for row in result["series"]:
        u = row["U"]
        lower = np.array([cp(int(k), u["n"], 0.0005)[0] for k in np.cumsum(u["timely_by_bin"][::-1])[::-1]])
        row["tail_lower"] = lower.tolist()
        row["unconditional_lower"] = float(-np.diff(np.r_[1.0, bad]) @ lower)
    result["verdict"] = (
        "pass"
        if min(r["unconditional_lower"] for r in result["series"]) >= 0.8
        else ("fail" if max(r["U"]["raw_interval"][1] for r in result["series"]) < 0.8 else "inconclusive")
    )
    return result
