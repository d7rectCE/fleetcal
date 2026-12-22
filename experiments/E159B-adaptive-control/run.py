"""Intervention under a fixed calibration band and joint FDR/load limits."""

import math
import sys
import threading
from functools import lru_cache
from pathlib import Path

import numpy as np
from numba import njit
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "monitoring_tools"
sys.path.insert(0, str(TOOLS))
import blocks
import score_paths as sp

K = 100
H = 24
T = H * K
N = 10_000_000
Q = 0.05 / K
RANK = 5000
POLICIES = ("never", "cal3", "month", "spend", "clip", "shape", "raw")
SCENARIOS = ("null", "bias", "scale")
METRICS = ("sup", "fdp", "V", "false_any", "R", "idle", "D", "L", "M", "Ntrain", "cost", "success", "started")
COUNT = 40000
B = 100
BANK = 50000
STEP = 2**20
S = 2**34


def seed(c, role, i, small=False):
    return np.random.default_rng([20261212159, 2, c, role, i] + ([99] if small else []))


def file(c, r, i):
    return f"c{c}-r{r}-b{i:03d}.npz"


def jobs():
    # Complete the calibration jobs in whole groups before reading the bank.
    return [(file(c, r, i), (c, r, i)) for r, n in ((1, 200), (2, 400)) for c in range(2) for i in range(n)]


@njit(nogil=True)
def score(x, par, z):
    # Same floating point summation order as the joint column of E156.
    out = np.empty(len(x))
    u = np.zeros(31)
    v = np.zeros(31)
    for i in range(len(x)):
        top = -np.inf
        for day in range(1, 31):
            a = 0.0
            b = 0.0
            for t in range(24 * (day - 1), 24 * day):
                e = x[i, t]
                if z == 1:
                    e += 1.0
                elif z == 2:
                    e *= 1.5
                a += min(1.5, abs(e))
                b += min(1.5, max(-1.5, e))
            u[day] = u[day - 1] + a
            v[day] = v[day - 1] + b
            for q in range(4):
                width = sp.WIDTH[q]
                if day >= width:
                    count = 24 * width
                    f = (u[day] - u[day - width]) / count
                    g = (v[day] - v[day - width]) / count
                    top = max(top, (f - par[3]) / par[5 + q], abs(g) / par[9 + q])
        out[i] = top
    return out


@lru_cache(maxsize=1)
def level_grid():
    # Charge for a capped linear slope is h*sum_{1..k} ceil(S/j)+(cap-k*h)*ceil(S/(k+1)).
    # Use arbitrary-precision integers throughout, including the first step of binary search.
    inv = [0] + [(S + i - 1) // i for i in range(1, T + 1)]
    prefix = [0]
    for i in inv[1:]:
        prefix.append(prefix[-1] + i)
    cap = RANK * STEP
    allowed = N * STEP * S // (20 * T)
    cuts = np.zeros((5, T, T), np.uint16)
    slope = []
    r = np.arange(1, RANK + 1)
    upper = beta.isf(0.05 / (2 * RANK), r, N - r)
    assert np.all(np.diff(upper) > 0)
    for i in range(1, T + 1):
        left = 0
        right = cap + 1
        while right - left > 1:
            h = (left + right) // 2
            k = min(cap // h, i)
            pay = h * prefix[k] + ((cap - k * h) * inv[k + 1] if k < i else 0)
            if pay <= allowed:
                left = h
            else:
                right = h
        assert left > 0
        slope.append(left)
        j = np.arange(1, i + 1, dtype=np.int64)
        harm = math.fsum(1 / u for u in range(1, i + 1))
        levels = np.minimum(left * j, cap)
        assert np.dot(np.diff(np.r_[0, levels]).astype(object), np.array(inv[1 : i + 1], dtype=object)) <= allowed
        p = levels / (N * STEP)
        cuts[0, i - 1, :i] = np.searchsorted(upper, Q, side="right")
        cuts[1, i - 1, :i] = np.searchsorted(upper, 0.05 / T, side="right")
        cuts[2, i - 1, :i] = np.searchsorted(upper, np.minimum(Q, 0.05 * j / (T * harm)), side="right")
        cuts[3, i - 1, :i] = np.searchsorted(upper, p, side="right")
        cuts[4, i - 1, :i] = levels // STEP
    assert np.all(cuts <= RANK)
    return cuts, slope, upper


CACHE = {}
LOCK = threading.Lock()


def par_for(c):
    with LOCK:
        if c not in CACHE:
            CACHE[c] = sp.setup(lambda i: seed(c, 0, i), 1)
        return CACHE[c]


def thresholds(c, fetch):
    parts = [fetch(file(c, 1, i)) for i in range(200)]
    assert sum(int(x["n"]) for x in parts) == N - 1
    for x in parts:
        np.testing.assert_array_equal(x["par"], par_for(c))
    top = np.sort(np.concatenate([x["top"] for x in parts]))[-RANK:]
    assert max(x["edge"] for x in parts) <= top[0] and np.isfinite(top).all()
    return top


@lru_cache(maxsize=2)
def full(c):
    return thresholds(c, lambda name: blocks.load(HERE / "results" / name))


def rank_data(x, par, cuts):
    return np.stack([RANK + 1 - np.searchsorted(cuts, score(x, par, z), side="left") for z in range(3)], axis=1).astype(
        np.uint16
    )


def compute(c, r, i):
    rng = seed(c, r, i)
    par = par_for(c)
    if r == 1:
        n = BANK - int(i == 199)
        y = np.empty(n)
        for t in range(0, n, 256):
            x = sp.paths(rng, 1, min(256, n - t), 1, 720)[:, 0]
            y[t : t + 256] = score(x, par, 0)
        tail = np.sort(y)[-193:]
        return {"top": tail[1:], "edge": tail[0], "n": n, "par": par}
    cuts = full(c)
    result = np.empty((B * H, K, 3), np.uint16)
    for t in range(0, B * H, 4):
        x = sp.paths(rng, 1, 4, K, 720).reshape(-1, 720)
        result[t : t + 4] = rank_data(x, par, cuts).reshape(4, K, 3)
    onsets = seed(c, 3, i).random((B, H, K)) < 0.01
    return {"ranks": result.reshape(B, H, K, 3), "onsets": np.packbits(onsets, axis=2), "edges": cuts[[0, -1]]}


@njit(nogil=True)
def replay(rank, onsets, levels):
    n = len(rank)
    out = np.zeros((n, 3, 7, 13 + 24))
    for h in range(n):
        for z in range(3):
            for p in range(7):
                age = np.zeros(K, np.int32)
                r = 0
                v = 0
                attempts = 0
                idle = 0
                closed = 0
                started = 0
                repaired = 0
                peak = 0.0
                for t in range(H):
                    calendar = p == 1 and (t + 1) % 3 == 0
                    before = v
                    for a in range(K):
                        if z and not age[a] and onsets[h, t, a]:
                            age[a] = 1
                            started += 1
                        elif age[a]:
                            age[a] += 1
                        sick = age[a] > 0
                        alarm = False
                        if p >= 2:
                            alarm = rank[h, t, a, z if sick else 0] <= levels[p - 2, t * K + a, r]
                        if alarm:
                            r += 1
                            if not sick:
                                v += 1
                            peak = max(peak, v / r)
                        if alarm or calendar:
                            attempts += 1
                            if not sick:
                                idle += 1
                            else:
                                repaired += 1
                                closed += age[a] * 30
                                age[a] = 0
                    out[h, z, p, 13 + t] = v - before
                missed = np.sum(age > 0)
                all_days = closed + 30 * np.sum(age)
                assert started == repaired + missed and all_days <= 30 * T
                price = (5 * v + closed + 720 * missed + 30 * attempts) / K
                out[h, z, p, :13] = np.array(
                    [
                        peak,
                        v / max(1, r),
                        float(v),
                        1.0 if v > 0 else 0.0,
                        float(r),
                        float(idle),
                        float(closed),
                        float(all_days),
                        float(missed),
                        float(attempts),
                        price,
                        float(repaired),
                        float(started),
                    ]
                )
    return out


def bound(x, cap, total, lower=0.0):
    return blocks.emp(float(x.mean()), float(x.var(ddof=1)), len(x), cap, 0.05 / (2 * total), lower)


def summarize(fetch):
    level, slope, upper = level_grid()
    out = {"upper": upper.tolist(), "slope": slope, "records": [], "primary": [], "gates": []}
    for c in range(2):
        cuts = thresholds(c, fetch)
        matrices = []
        for i in range(COUNT // B):
            f = fetch(file(c, 2, i))
            np.testing.assert_array_equal(cuts[[0, -1]], f["edges"])
            ranks = f["ranks"]
            assert ranks.shape == (B, H, K, 3) and np.min(ranks) >= 1 and np.max(ranks) <= RANK + 1
            matrices.append(replay(ranks, np.unpackbits(f["onsets"], axis=2, count=K), level))
        metrics = np.concatenate(matrices)
        assert metrics.shape == (COUNT, 3, 7, 37)
        np.testing.assert_array_equal(metrics[:, 0, :, 0], metrics[:, 0, :, 3])
        np.testing.assert_array_equal(metrics[:, :, :, 2], metrics[:, :, :, 13:].sum(axis=3))
        out["gates"].append(
            {
                "c": c,
                "month": int(level[0, 0, 0]),
                "spend": int(level[1, 0, 0]),
                "first": level[:, 0, 0].tolist(),
                "last_no_prior": level[:, -1, 0].tolist(),
                "thresholds": cuts.tolist(),
            }
        )
        for z, scenario in enumerate(SCENARIOS):
            for p, label in enumerate(POLICIES):
                v = metrics[:, z, p]
                s = {k: float(v[:, i].mean()) for i, k in enumerate(METRICS)}
                sup = v[:, 0]
                ci = blocks.cp(int(sup.sum()), COUNT, 0.05 / 84) if not z else bound(sup, 1, 42)
                periods = v[:, 13:]
                s.update(
                    c=c,
                    case=scenario,
                    policy=label,
                    price_ci=bound(v[:, 10], 2280, 42),
                    sup_ci=ci if p >= 2 else [0.0, 0.0],
                    monthly=periods.mean(0).tolist(),
                    intervals=[bound(x, K, 42 * H) if p >= 2 else [0.0, 0.0] for x in periods.T],
                )
                out["records"].append(s)
                if z == 1 and p in (0, 1):
                    diff = metrics[:, 1, 5, 10] - v[:, 10]
                    interval = bound(diff, 2280, 4, -2280)
                    out["primary"].append({"c": c, "baseline": label, "delta": float(diff.mean()), "ci": interval})
    costs = [x["ci"] for x in out["primary"]]
    out["verdict"] = "pass" if all(x[1] < 0 for x in costs) else "reject" if any(x[0] > 0 for x in costs) else "open"
    out["violation"] = any(
        x["sup_ci"][0] > 0.05 or max(y[0] for y in x["intervals"]) > 0.05
        for x in out["records"]
        if x["policy"] == "shape" and x["case"] == "bias"
    )
    return out


def smoke():
    assert len(jobs()) == 1200
    levels, slope, upper = level_grid()
    assert len(slope) == T and len(upper) == RANK
    assert 0 < levels[3, -1, 0] < levels[1, 0, 0] < levels[0, 0, 0] < RANK
    rng = seed(0, 2, 0, True)
    par = sp.setup(lambda i: seed(0, 0, i, True), 1, 256)
    x = sp.paths(rng, 1, 20, 1, 720)[:, 0]
    v = np.stack([sp.daily(u, 1, par)[:, :, 13].max(1) for u in (x, x + 1, x * 1.5)], axis=1)
    cuts = np.sort(np.r_[rng.uniform(1, 9, RANK - 2), v[0, 0], v[0, 0]])
    for z in range(3):
        np.testing.assert_array_equal(score(x, par, z), v[:, z])
    r = rank_data(x, par, cuts)
    np.testing.assert_array_equal(r, 1 + (cuts >= v[:, :, None]).sum(2))
    hits = np.full((2, H, K, 3), 5001, np.uint16)
    hits[0, 1, 0, 1] = 1
    hits[0, 1, 1, 0] = 1
    hits[0, 4, 0, 0] = 1
    starts = np.zeros((2, H, K), np.uint8)
    starts[0, 0, 0] = 1
    y = replay(hits, starts, levels)
    np.testing.assert_array_equal(y[0, 1, 5, :13], [2 / 3, 2 / 3, 2, 1, 3, 2, 60, 60, 0, 3, 1.60, 1, 1])
    assert y[0, 1, 0, 10] == 7.20 and y[0, 1, 1, 10] == 240.90
    assert y[1, 2, 1, 10] == 240.0 and not y[1, 2, 5].any()


if __name__ == "__main__":
    blocks.run(HERE, smoke, jobs(), compute, summarize, (sp.HERE,), workers=15, group=20)
