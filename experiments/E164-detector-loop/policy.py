"""Replay a panel with common indices, independent uniforms and endogenous fits."""

from fractions import Fraction
from functools import lru_cache

import numpy as np
from numba import njit
from paths import LABELS, rng, save_npz

from fleetcal.online import DualBudgetMonitor, _down

# 0 exact, 1 fixed shares, 2 ordinary A->B, 3 short A->B, 4 shifted B,
# 5 unfiltered flags, 6 no action, 7 calendar, all last three under A
MODES = ("exact", "flat", "hold", "short", "stress", "raw", "none", "calendar")
METRICS = [
    "any",
    "fdr",
    "sup",
    "v",
    "three",
    "timely",
    "found",
    "wait",
    "restricted",
    "cost",
    "fits",
    "loss",
    "early",
    "bad",
    "active",
    "closed",
]


def policies(mode):
    if mode == 5:
        return (0, 1, 7)
    if mode >= 6:
        return (4, 8)
    return tuple(range(len(LABELS)))


@lru_cache(maxsize=2)
def schedule(k):
    monitor = DualBudgetMonitor(list(map(str, range(k))), 24)
    slope = [monitor._slope(j) for j in range(1, 24 * k + 1)]
    length = 1 + monitor._cap // min(slope)
    cache = {}
    for unit in set(slope):
        cache[unit] = [_down(Fraction(min(monitor._cap, unit * j), monitor._units)) for j in range(1, length + 1)]
    return np.array([cache[unit] for unit in slope]), _down(Fraction(monitor._cap, monitor._units))


def tables(base, score, regime):
    """Last axis = smaller tail and random tie length, or a deterministic p and zero."""
    n = len(base)
    count = n if regime == 0 else (199 if regime == 3 else n - 1)
    result = np.zeros((*score.shape, 2))
    masses = []
    for j in range(score.shape[2]):
        flags = j in (0, 1, 7)
        a = np.sort(base[:count, 0, j])
        masses.append(float((a > 0).mean()) if flags else 1.0)
        s = score[:, :, j]
        left = a.searchsorted(s, "left")
        if regime == 0:
            right = a.searchsorted(s, "right")
            result[:, :, j, 0] = (count - right) / count
            result[:, :, j, 1] = (right - left) / count
        else:
            result[:, :, j, 0] = (count + 1 - left) / (count + 1)
        if flags:
            result[:, :, j, 0][s == 0] = 1.0
            result[:, :, j, 1][s == 0] = 0.0
    return result, masses


@njit(cache=True)
def simulate(k, shock, ids, uniforms, score, refit, table, slopes, cap, mode, methods, trace):
    # At t=6 (zero based) the first k/10 parameters change. No further changes.
    n = len(ids)
    results = np.empty((n, len(methods), 16))
    monthly = np.zeros((len(methods), 24), np.int64)
    fit = np.zeros(k, np.int8)
    age = np.zeros(k, np.int16)
    eligible = np.zeros(k, np.int8)
    affected = k // 10 if shock else 0
    for b in range(n):
        for h, j in enumerate(methods):
            fit[:] = 0
            age[:] = 0
            eligible[:] = 0
            task = int(j >= 7)
            lossid = 8 if task else 4
            r = v = three = timely = found = wait = trained = early = bad = active = closed = 0
            sup = loss = 0.0
            for t in range(24):
                vt = 0
                for d in range(k):
                    i = t * k + d
                    idx = ids[b, i]
                    theta = int(d < affected and t >= 6)
                    wrong = theta != fit[d]
                    state = 0 if not wrong else (1 if theta == 1 else 2)
                    if t == 6 and theta == 1:
                        eligible[d] = int(wrong)
                    if wrong:
                        age[d] += 1
                        active += 1
                    elif age[d] > 0:
                        # An earlier false intervention may incidentally become correct at the shock.
                        closed += age[d]
                        age[d] = 0
                    loss += score[idx, state, lossid]
                    p = table[idx, state, j, 0] + uniforms[b, i] * table[idx, state, j, 1]
                    level = slopes[i, min(r, slopes.shape[1] - 1)]
                    if mode == 1:
                        level = 0.05 / (24 * k)
                    call = p <= level and level > 0.0
                    if mode == 5:
                        call = score[idx, state, j] > 0.0
                    if mode >= 6:
                        call = False
                    if trace.size:
                        trace[i, 0] = p
                        trace[i, 1] = level
                        trace[i, 2] = int(call)
                        trace[i, 3] = int(wrong)
                    if call:
                        r += 1
                        if not wrong:
                            v += 1
                            vt += 1
                            if t < 6:
                                early += 1
                        elif theta == 1 and eligible[d]:
                            found += 1
                            if t == 6:
                                timely += 1
                            wait += t - 5
                            eligible[d] = 0
                        sup = max(sup, v / r)
                    if call or (mode == 7 and (t + 1) % 3 == 0):
                        trained += 1
                        fit[d] = refit[idx, task, theta]
                        if fit[d] == theta:
                            closed += age[d]
                            age[d] = 0
                    # One pending penalty per unfinished address. No delay charge for it.
                    if t == 23:
                        bad += int(age[d] > 0)
                monthly[h, t] += vt
                three += int(vt >= 3)
            out = results[b, h]
            out[0] = int(v > 0)
            out[1] = v / max(r, 1)
            out[2] = sup
            out[3] = v / 24.0
            out[4] = three / 24.0
            out[5] = timely / max(1, affected)
            out[6] = found / max(1, affected)
            out[7] = 30 * wait / max(1, affected)
            out[8] = 30 * (wait + 18 * (affected - found)) / max(1, affected)
            out[9] = (5 * v + 30 * closed + 720 * bad + 30 * trained) / k
            out[10] = trained / k
            out[11] = loss / (24 * k)
            out[12] = early
            out[13] = bad / k
            out[14] = 30 * active / k
            out[15] = 30 * closed / k
    return results, monthly


def load_grid(folder, c, role, blocks):
    names = ["score", "refit"]
    data = [[], []]
    for b in range(blocks):
        with np.load(folder / f"x-{c}-{role}-{b:04d}.npz") as f:
            for dst, name in zip(data, names, strict=True):
                dst.append(f[name])
    return tuple(np.concatenate(a) for a in data)


def make_grid(folder, c, blocks):
    base, _ = load_grid(folder, c, 0, blocks)
    for role, regimes in [(0, [0]), (1, [2, 3]), (2, [4])]:
        grid, refit = load_grid(folder, c, role, blocks)
        np.save(folder / f"g-{c}-{role}.npy", grid)
        np.save(folder / f"f-{c}-{role}.npy", refit)
        for reg in regimes:
            tb, masses = tables(base, grid, reg)
            np.save(folder / f"t-{c}-{reg}.npy", tb)
            # Direct audit of q (randomized exact law integrated, not sampled).
            if reg == 0:
                count = np.array([np.minimum(np.array(masses), 0.05 / k) * len(grid) for k in (10, 100)])
            else:
                count = np.array([(tb[:, 0, :, 0] <= 0.05 / k).sum(0) for k in (10, 100)])
            native = (grid[:, 0, [0, 1, 7]] > 0).sum(axis=0)
            save_npz(folder / f"audit-{c}-{reg}.npz", mass=masses, counts=count, native=native)
            del tb


def panel(job):
    folder, c, k, b, size, shock, mode = job
    target = folder / f"p-{c}-{k}-{int(shock)}-{mode}-{b:03d}.npz"
    if target.exists():
        return
    regime = mode if mode in (2, 3, 4) else 0
    role = 0 if regime == 0 else (2 if regime == 4 else 1)

    def read(prefix, r):
        return np.load(folder / f"{prefix}-{c}-{r}.npy", mmap_mode="r")

    grid, refit, tb = read("g", role), read("f", role), read("t", regime)
    slopes, cap = schedule(k)
    # Independent over histories. Paired indices across all decisions and scenarios.
    gen = rng(c, 30, k, b)
    idx = gen.integers(len(grid), size=(size, 24 * k), dtype=np.int32)
    u = gen.random(idx.shape)
    vals, monthly = simulate(
        k, shock, idx, u, grid, refit, tb, slopes, cap, mode, np.asarray(policies(mode)), np.empty((0, 4))
    )
    save_npz(target, vals=vals, monthly=monthly)
