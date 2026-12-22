"""First 80% detection on a grid, with both horizon-wise and fixed-deadline utility."""

import itertools
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.stats import beta, binom

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "monitoring_tools"
sys.path.insert(0, str(TOOLS))
import blocks
import score_paths as sp

SCORES = ("day", "close", "ph", "capmulti", "signed", "joint")
COLS = [sp.NAMES.index(n) for n in SCORES]
SHIFTS = ("bias", "ramp", "scale", "burst", "cycle")
DELTA = (0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 6.0, 8.0, 12.0)
HORIZONS = (336, 720)
CONFIGS = list(itertools.product(range(3), range(2), HORIZONS))
MS = (199, 1999, 43999, 999999)
ROWS = list(itertools.product((10, 100), (1, 5), MS, ("rank", "wilks")))
B = 50000
AUDIT = 4_000_000
A = 12000
UNIT = 500
RISK_TAIL = 0.025 / (2 * 2304)
ALT_TAIL = 0.025 / (2 * 299520)


def seed(law, c, h, role, b, small=False):
    return np.random.default_rng([20261212157, law, c, h, role, b] + ([99] if small else []))


def file(law, c, h, r, i):
    return f"l{law}-c{c}-h{h}-r{r}-{i:03d}.npz"


def jobs():
    return [
        (file(*key, r, i), (*key, r, i))
        for key in CONFIGS
        for r, count in [(1, 20), (2, 80), (3, 24)]
        for i in range(count)
    ]


@lru_cache(maxsize=12)
def setup(law, c, h):
    return sp.setup(lambda b: seed(law, c, h, 0, b), law)


def change(x, z, delta, angle):
    e = x.copy()
    t = x.shape[1] // 2
    if z == 0:
        e[:, t:] += delta
    elif z == 1:
        e[:, t:] += delta * np.arange(1, t + 1) / t
    elif z == 2:
        e[:, t:] *= 1 + delta
    elif z == 3:
        e[:, t : t + 24] *= 1 + delta
    elif z == 4:
        e[:, t:] += delta * np.sin(2 * np.pi * np.arange(t) / 24 + angle[:, None])
    else:
        raise ValueError(z)
    return e


def altered(x, angle, law, par):
    start = x.shape[1] // 48
    base = sp.daily(x, law, par)
    pre = sp.peaks(base[:, :start])[:, COLS]
    # The closing score cannot trigger before the horizon.
    assert np.isneginf(pre[:, 1]).all()
    maxes = np.empty((len(x), len(SHIFTS), len(DELTA), 2, len(COLS)))
    for z in range(len(SHIFTS)):
        for j, delta in enumerate(DELTA):
            y = sp.daily(change(x, z, delta, angle), law, par)
            assert np.array_equal(pre, sp.peaks(y[:, :start])[:, COLS])
            end = start + 1 if z == 3 else y.shape[1]
            for w, stop in enumerate((min(start + 7, end), end)):
                maxes[:, z, j, w] = sp.peaks(y[:, start:stop])[:, COLS]
    return {"pre": pre, "post": maxes}


def compute(law, c, h, r, i):
    rng = seed(law, c, h, r, i)
    par = setup(law, c, h)
    if r in (1, 2):
        n = B - int(r == 1 and i == 19)
        m = np.empty((n, len(COLS)))
        for j in range(0, n, 256):
            x = sp.paths(rng, law, min(256, n - j), 1, h)[:, 0]
            m[j : j + 256] = sp.peaks(sp.daily(x, law, par))[:, COLS]
        assert not np.isnan(m).any()
        return {"max": m, "par": par}
    x = sp.paths(rng, law, UNIT, 1, h)[:, 0]
    phase = seed(law, c, h, 4, i).uniform(0, 2 * np.pi, len(x))
    return altered(x, phase, law, par)


def position(k, alpha, m, rule):
    q = alpha / (100 * k)
    if rule == "rank":
        return alpha * (m + 1) // (100 * k)
    delta = 0.05 / 1152
    j = int(binom.ppf(delta, m, q))
    while binom.cdf(j, m, q) <= delta:
        j += 1
    assert binom.cdf(j - 1, m, q) <= delta < binom.cdf(j, m, q)
    return j


def cuts(x):
    limits = np.full((len(ROWS), len(COLS)), np.inf)
    for m in MS:
        ranked = np.sort(x[:m], axis=0)
        for i, row in enumerate(ROWS):
            rank = position(*row)
            if row[2] == m and rank:
                limits[i] = ranked[-rank]
    return limits


def exceed(values, levels):
    # Return counts above all thresholds without a trajectory-by-threshold tensor.
    sorted_values = np.sort(values, axis=0)
    return np.column_stack(
        [len(values) - np.searchsorted(sorted_values[:, i], levels[:, i], side="right") for i in range(len(COLS))]
    )


def outcomes(pre, post, levels):
    # P(pre <= c and post > c) = P(post > c) - P(min(pre,post) > c).
    y = np.zeros((len(ROWS), len(COLS), len(SHIFTS), len(DELTA), 2), np.int64)
    for z in range(len(SHIFTS)):
        for i in range(len(DELTA)):
            for w in range(2):
                v = post[:, z, i, w]
                y[:, :, z, i, w] = exceed(v, levels) - exceed(np.minimum(pre, v), levels)
    assert np.all(y >= 0) and np.all(y <= len(pre))
    assert np.all(y[:, :, :, :, 0] <= y[:, :, :, :, 1])
    return y


def ci_table():
    x = np.arange(A + 1)
    lo = np.r_[0.0, beta.ppf(ALT_TAIL, x[1:], A - x[1:] + 1)]
    hi = np.r_[beta.isf(ALT_TAIL, x[:-1] + 1, A - x[:-1]), 1.0]
    return lo, hi


def minimum(mask):
    return DELTA[int(np.argmax(mask))] if np.any(mask) else None


def limits(y, lo, hi):
    lower = lo[y] >= 0.8
    return {
        "possible": minimum(hi[y] >= 0.8),
        "estimate": minimum(y >= 0.8 * A),
        "confirmed": minimum(lower),
        "stable": minimum(np.logical_and.accumulate(lower[::-1])[::-1]),
    }


def cell(key, fetch, lo, hi):
    law, c, h = key
    parts = [fetch(file(law, c, h, 1, i)) for i in range(20)]
    bank = np.concatenate([x["max"] for x in parts])
    assert len(bank) == MS[-1]
    par = parts[0]["par"]
    assert np.array_equal(par, setup(law, c, h))
    thresholds = cuts(bank)
    cnt = np.zeros_like(thresholds, dtype=int)
    for i in range(80):
        q = fetch(file(law, c, h, 2, i))
        assert np.array_equal(q["par"], par) and len(q["max"]) == B
        cnt += exceed(q["max"], thresholds)
    early = np.zeros_like(cnt)
    n = np.zeros((len(ROWS), len(COLS), len(SHIFTS), len(DELTA), 2), np.int64)
    for i in range(A // UNIT):
        chunk = fetch(file(law, c, h, 3, i))
        pre, post = chunk["pre"], chunk["post"]
        early += exceed(pre, thresholds)
        n += outcomes(pre, post, thresholds)
    rows = []
    for i, row in enumerate(ROWS):
        k, alpha, m, rule = row
        rank = position(*row)
        q = alpha / (100 * k)
        for j, label in enumerate(SCORES):
            u = int(cnt[i, j])
            ci = blocks.cp(u, AUDIT, RISK_TAIL) if rank else [0.0, 0.0]
            if rank == 0:
                assert not u and not n[i, j].any()
            decision = "silent" if rank == 0 else "above" if ci[0] > q else "within" if ci[1] <= q else "open"
            v = thresholds[i, j]
            entry = {
                "law": sp.LAWS[law],
                "cohort": c,
                "H": h,
                "K": k,
                "alpha": alpha / 100,
                "q": q,
                "m": m,
                "rule": rule,
                "score": label,
                "rank": rank,
                "cut": float(v) if np.isfinite(v) else str(v),
                "false": u,
                "ci": ci,
                "risk": u / AUDIT,
                "decision": decision,
                "early": int(early[i, j]),
                "counts": n[i, j].tolist(),
            }
            entry["bounds"] = [[limits(n[i, j, z, :, w], lo, hi) for w in range(2)] for z in range(len(SHIFTS))]
            rows.append(entry)
    return rows


def summarize(fetch):
    lo, hi = ci_table()
    rows = []
    for key in CONFIGS:
        rows.extend(cell(key, fetch, lo, hi))
    assert len(rows) == 2304
    primary = []
    for y in rows:
        if (y["K"], y["H"], y["alpha"], y["m"], y["rule"], y["score"]) == (100, 720, 0.05, MS[-1], "wilks", "joint"):
            b = y["bounds"][0][1]
            status = y["decision"]
            yes = status == "within" and b["confirmed"] is not None and b["confirmed"] <= 1.0
            no = status in ("above", "silent") or b["possible"] is None or b["possible"] > 1.0
            primary.append([y["law"], y["cohort"], "pass" if yes else "reject" if no else "open"])
    tags = [q[-1] for q in primary]
    assert len(tags) == 6
    return {
        "verdict": "reject" if "reject" in tags else "pass" if tags == ["pass"] * 6 else "open",
        "primary": primary,
        "rows": rows,
        "delta": DELTA,
        "changes": SHIFTS,
        "n": A,
        "audit": AUDIT,
        "cut_confirmed": int(np.argmax(lo >= 0.8)),
        "cut_possible": int(np.argmax(hi >= 0.8)),
    }


def smoke():
    assert len(jobs()) == 1488
    for law in range(3):
        h = 336 if law == 1 else 720
        rng = seed(law, 0, h, 3, 0, True)
        x = sp.paths(rng, law, 16, 1, h)[:, 0]
        par = sp.setup(lambda i, law=law, h=h: seed(law, 0, h, 0, i, True), law, 256)
        sp.smoke(law, par, rng)
        angle = rng.uniform(0, 2 * np.pi, len(x))
        data = altered(x, angle, law, par)
        levels = np.broadcast_to(data["post"][1, 0, 2, 1], (len(ROWS), len(COLS))).copy()
        levels[0] = -np.inf
        levels[1] = np.inf
        y = outcomes(data["pre"], data["post"], levels)
        for z in range(len(SHIFTS)):
            mod = change(x, z, 1.0, angle)
            assert np.array_equal(mod[:, : h // 2], x[:, : h // 2])
            if z == 3:
                assert np.array_equal(mod[:, h // 2 + 24 :], x[:, h // 2 + 24 :])
            daily = sp.daily(mod, law, par)
            first = sp.firsts(daily[:, :, COLS], levels)
            for w in range(2):
                end = h // 2 + (24 if z == 3 else 168) if w == 0 or z == 3 else h
                count = ((first > h // 2) & (first <= end)).sum(axis=0)
                np.testing.assert_array_equal(y[:, :, z, 3, w], count)
    assert position(100, 5, 199, "rank") == 0
    assert position(100, 5, 1999, "rank") == 1
    assert position(10, 5, 199, "rank") == 1
    assert position(100, 1, 43999, "wilks") == 0
    lo, hi = ci_table()
    assert np.all(np.diff(lo) > 0) and np.all(np.diff(hi) > 0)
    assert np.all(lo <= hi)
    y = np.array([0, 9000, 12000, 0] + [12000] * 9)
    assert limits(y, lo, hi)["confirmed"] == 0.75 and limits(y, lo, hi)["stable"] == 1.25


if __name__ == "__main__":
    blocks.run(HERE, smoke, jobs(), compute, summarize, (sp.HERE,), workers=12, group=24)
