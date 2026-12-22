"""Online testing on the same sequences as E154. The unit is an address-period pair."""

import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "monitoring_tools"
sys.path.insert(0, str(TOOLS))
import blocks
import panel_metrics as pm

PREV = HERE.parent / "E154-repeated-fleet"
RULES = (
    "monthly",
    "BH",
    "BY",
    "flat",
    "spend",
    "LORD++",
    "SAFFRON",
    "rLOND",
    "grid",
    "eLOND",
    "flat-U",
    "LORD++-U",
    "SAFFRON-U",
    "rLOND-U",
)
TABLES = {}
STATE = {}
Q = 4096
S = 1 << 34


@njit(nogil=True)
def grid_coefs(k, n):
    size = k * 24
    coefs = np.zeros(size, np.int64)
    inverse = np.array([(S + j - 1) // j for j in range(1, size + 1)], dtype=np.int64)
    for i in range(1, size + 1):
        cap = n * Q // (20 * i)
        allowed = n * S * (23 if i <= k else 3) // (1840 * k)
        lo = 0
        hi = cap + 1
        while hi - lo > 1:
            h = (lo + hi) // 2
            total = 0
            last = 0
            for j in range(1, i + 1):
                slot = h * j // Q
                total += (slot - last) * inverse[j - 1]
                last = slot
                if total > allowed:
                    break
            if total > allowed:
                hi = h
            else:
                lo = h
        coefs[i - 1] = lo
    return coefs


def coefficients(k):
    n = pm.SIZES[k] + 1
    t = pm.T * k
    grid = grid_coefs(k, n)
    r = np.empty(t)
    h = Fraction(0)
    inv = (S + np.arange(t, dtype=np.int64)) // np.arange(1, t + 1, dtype=np.int64)
    js = np.arange(1, t + 1, dtype=np.int64)
    for i in range(1, t + 1):
        h += Fraction(1, i)
        gamma = Fraction(23 if i <= k else 3, 92 * k)
        lim = n * gamma / 20
        value = lim / h
        r[i - 1] = float(value)
        # Numerical audit for all discrete boundaries. The epsilon below never adds a new integer crossing.
        x = r[i - 1] * js[:i]
        for j0 in np.flatnonzero(abs(x - np.rint(x)) < 1e-9):
            j = int(j0) + 1
            assert round(x[j0]) == int(value * j)

        def charge(c, idx=i):
            steps = js[:idx] * c // Q
            return int(inv[:idx] @ np.diff(steps, prepend=0))

        c = int(grid[i - 1])
        assert charge(c) <= int(lim * S)
        assert (c + 1) * i > n // 20 * Q or charge(c + 1) > int(lim * S)
    hk = sum((Fraction(1, j) for j in range(1, k + 1)), Fraction(0))
    by = np.array([int(Fraction(n * j, 20 * k) / hk) for j in range(k + 1)], dtype=np.int64)
    return grid, r, by


@njit(nogil=True)
def online(ranks, jitter, k, n, grid, reshaped, by):
    count, size = ranks.shape
    out = np.zeros((count, 14, size), dtype=np.bool_)
    for l in range(count):
        raw = ranks[l]
        for start in range(0, size, k):
            # Keeping only p<=0.05 is lossless for both step-up rules.
            ordered = np.empty(k, np.int64)
            num = 0
            for pos in range(start, start + k):
                rank = raw[pos]
                if rank > 0:
                    j = num
                    while j > 0 and ordered[j - 1] > rank:
                        ordered[j] = ordered[j - 1]
                        j -= 1
                    ordered[j] = rank
                    num += 1
            bh = 0
            by_limit = 0
            for j in range(num):
                if ordered[j] * 20 * k <= n * (j + 1):
                    bh = ordered[j]
                if ordered[j] <= by[j + 1]:
                    by_limit = ordered[j]
            for pos in range(start, start + k):
                if raw[pos]:
                    out[l, 1, pos] = raw[pos] <= bh
                    out[l, 2, pos] = raw[pos] <= by_limit
        # Credits are in units of alpha/2. For SAFFRON use the noncandidate clock.
        total = np.ones(4, np.int64)
        head = np.ones(4, np.int64)
        expiration = np.zeros((4, size + k + 1), np.int64)
        for a in range(4):
            expiration[a, k] = 1
        clock = 0
        prev_r = 0
        prev_g = 0
        prev_e = 0
        prev_ru = 0
        for pos in range(size):
            rank = int(raw[pos])
            head[0] -= expiration[0, pos]
            head[2] -= expiration[2, pos]
            head[1] -= expiration[1, clock]
            head[3] -= expiration[3, clock]
            expiration[1, clock] = 0
            expiration[3, clock] = 0
            if rank == 0:
                clock += 1
                continue
            frac = rank - jitter[l, pos]
            weight = 23 if pos < k else 3
            out[l, 0, pos] = rank * (20 * k) <= n
            out[l, 3, pos] = rank * 20 * size <= n
            out[l, 4, pos] = rank * (1840 * k) <= n * weight
            out[l, 10, pos] = frac * 20 * size <= n
            for a in range(4):
                tick = clock if a % 2 else pos
                credit = (3 * total[a] + 20 * head[a]) * n
                denom = 3680 * k
                if a % 2:
                    credit *= 19
                    denom *= 20
                current = frac if a >= 2 else rank
                if current * denom <= credit:
                    col = 5 + a if a < 2 else 9 + a
                    out[l, col, pos] = True
                    add = 1 if total[a] == 1 else 2
                    total[a] += add
                    head[a] += add
                    expiry = tick + k + (0 if a % 2 else 1)
                    expiration[a, expiry] += add
            if rank <= int(reshaped[pos] * (prev_r + 1) + 1e-10):
                out[l, 7, pos] = True
                prev_r += 1
            if Q * rank <= grid[pos] * (prev_g + 1):
                out[l, 8, pos] = True
                prev_g += 1
            if rank == 1 and n * weight * (prev_e + 1) >= 1840 * k:
                out[l, 9, pos] = True
                prev_e += 1
            if frac <= reshaped[pos] * (prev_ru + 1):
                out[l, 13, pos] = True
                prev_ru += 1
    return out


def literal(raw, jitter, k, n, tab):
    # Independent slow implementation for all adaptive comparisons on small examples.
    from scipy.stats import false_discovery_control

    grid, r, _ = tab
    p = np.where(raw > 0, raw / n, 1.0)
    u = np.where(raw > 0, (raw - jitter) / n, 1.0)
    size = len(raw)
    out = np.zeros((14, size), bool)
    out[0] = p <= 0.05 / k
    for j, m in [(1, "bh"), (2, "by")]:
        ar = false_discovery_control(p.reshape(-1, k), axis=1, method=m)
        out[j] = ar.ravel() <= 0.05 + 1e-13
    out[3] = p <= 0.05 / size
    out[10] = u <= 0.05 / size

    def gamma(i):
        return (23 if i <= k else 3) / (92 * k)

    for col, val in [(5, p), (6, p), (11, u), (12, u)]:
        rewards = [(0, 0.025)]
        cand = np.r_[0, np.cumsum(val <= 0.05)]
        for t, x in enumerate(val, 1):
            if x > 0.05:
                continue
            saff = col in (6, 12)
            q = sum(w * gamma(t - s - (cand[t - 1] - cand[s] if saff else 0)) for s, w in rewards)
            if saff:
                q = min(0.05, 0.95 * q)
            if x <= q + 1e-14:
                out[col, t - 1] = True
                rewards.append((t, 0.025 if len(rewards) == 1 else 0.05))
    for j, x in enumerate(p):
        out[4, j] = x <= 0.05 * gamma(j + 1) + 1e-14
        out[7, j] = x <= (out[7, :j].sum() + 1) * r[j] / n + 1e-14
        out[8, j] = x <= (out[8, :j].sum() + 1) * grid[j] / (Q * n) + 1e-14
        out[9, j] = x <= 1 / n and n * 0.05 * gamma(j + 1) * (out[9, :j].sum() + 1) >= 1 - 1e-14
        out[13, j] = u[j] <= (out[13, :j].sum() + 1) * r[j] / n
    return out


def get_stats(raw, origin, k, mix, jitter):
    val = online(raw, jitter, k, pm.SIZES[k] + 1, *TABLES[k])
    return pm.sums(pm.observed(val, origin, mix, k))


def compute(k, d, mix, c, i):
    data = blocks.verify_block(PREV, pm.name(k, d, mix, c, i), STATE)
    origin = data["origin"]
    jitter = np.random.default_rng([20261212155, k, d, mix, c, i]).random((pm.BATCH, pm.T * k))
    res = np.stack([get_stats(raw.reshape(pm.BATCH, -1), origin, k, mix, jitter) for raw in data["ranks"]])
    assert np.array_equal(res[:, 0], data["stats"][:, 0])
    assert np.all(res[:, 3] == np.array([[0, 0, 0, 0, 0, 0, 0, (j + 2) * pm.BATCH, 0, 0] for j in range(pm.T)]))
    return {"stats": res}


def smoke():
    STATE.update(blocks.verify_source(PREV))
    for k, m in pm.SIZES.items():
        tab = coefficients(k)
        TABLES[k] = tab
        rng = np.random.default_rng([20261212155, k, 99])
        t = pm.T * k
        raw = rng.integers(1, m // 20 + 2, (5, t), np.uint16)
        raw[0] = 0
        raw[1, ::6] = 1
        raw[1, 1::6] = 0
        raw[2, : 3 * k] = 1
        raw[3, rng.random(t) < 0.88] = 0
        raw[4, ::20] = m // 20 + 1
        raw[4, 1::20] = 2
        u = rng.random(raw.shape)
        test = online(raw, u, k, m + 1, *tab)
        for i in range(len(raw)):
            ref = literal(raw[i], u[i], k, m + 1, tab)
            if not np.array_equal(ref, test[i]):
                raise AssertionError((k, i, np.argwhere(ref != test[i])[:12]))
        for mix in (0, 1):
            compute(k, 3, mix, 0, 0)


def summarize(fetch):
    out = pm.aggregate(fetch, RULES, lambda k, b, r: r == "flat")
    out["grid_scaled"] = {str(k): x[0].tolist() for k, x in TABLES.items()}
    y = blocks.read(PREV / "results" / "summary.json")
    for key, cell in out["cells"].items():
        for j in pm.ENDS:
            for field in ("V", "D", "fwer", "fdr", "active", "hit"):
                assert y["cells"][key]["ordinary"][str(j)][field] == cell["monthly"][str(j)][field]
    return out


if __name__ == "__main__":
    blocks.run(
        HERE,
        smoke,
        pm.tasks(),
        compute,
        summarize,
        (pm.TOOL, PREV / "results" / "status.json", PREV / "results" / "summary.json"),
        workers=10,
        group=40,
    )
