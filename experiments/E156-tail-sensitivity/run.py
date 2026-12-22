"""Rare-event calibration, independent audit and paired comparisons for 100 models."""

import itertools
import math
import sys
import threading
from pathlib import Path

import numpy as np
import river

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "monitoring_tools"
sys.path.insert(0, str(TOOLS))
import blocks
import score_paths as sp

SCORES = sp.NAMES
N = 10_000_000
BLOCK = 50_000
KEEP = 192
PANEL = 40_000
PAIRS = 10_000
COMBOS = list(itertools.product(range(3), range(2)))
RULES = ("large", "rank22", "rank6", "rank2")
SCENARIOS = ("bias", "scale", "burst")
SETTINGS = {}
LIMITS = {}
MUTEX = threading.Lock()


def seed(law, c, r, b, smoke=False):
    return np.random.default_rng([20261212156, law, c, r, b] + ([99] if smoke else []))


def file(law, c, r, b):
    return f"l{law}-c{c}-r{r}-{b:03d}.npz"


def jobs():
    # The first 1200 jobs are exactly 50 complete groups of 24. No threshold is needed for them.
    return [
        (file(law, c, r, b), (law, c, r, b))
        for r, count in [(1, 200), (2, 200), (3, 200), (4, 10)]
        for law, c in COMBOS
        for b in range(count)
    ]


def setup(law, c):
    with MUTEX:
        if (law, c) not in SETTINGS:
            SETTINGS[law, c] = sp.setup(lambda b: seed(law, c, 0, b), law)
        return SETTINGS[law, c]


def calibration(law, c, fetch):
    parts = [fetch(file(law, c, 1, b)) for b in range(200)]
    assert sum(int(x["count"]) for x in parts) == N - 1
    small = np.sort(parts[0]["small"], axis=0)
    alltop = np.sort(np.concatenate([x["tail"] for x in parts]), axis=0)
    cuts = np.stack([alltop[-4000], small[-22], small[-6], small[-2]])
    assert np.all(np.max([x["ceiling"] for x in parts], axis=0) <= cuts[0])
    assert np.isfinite(cuts).all()
    return cuts


def get_cuts(law, c):
    with MUTEX:
        if (law, c) not in LIMITS:
            LIMITS[law, c] = calibration(law, c, lambda name: blocks.load(HERE / "results" / name))
        return LIMITS[law, c]


def tail(y):
    arr = np.partition(y, -KEEP - 1, axis=0)
    return {"tail": arr[-KEEP:], "ceiling": arr[-KEEP - 1], "count": len(y)}


def independent(rng, law, n, par):
    a = np.empty((n, sp.P))
    for j in range(0, n, 256):
        x = sp.paths(rng, law, min(256, n - j))[:, 0]
        a[j : j + 256] = sp.peaks(sp.daily(x, law, par))
    assert np.isfinite(a[:, 1:]).all() and not np.isnan(a[:, 0]).any()
    return a


def panel(rng, law, n, par, cuts):
    masks = np.zeros((n, 100, sp.P), dtype=bool)
    for j in range(0, n, 4):
        x = sp.paths(rng, law, min(4, n - j), 100)
        p = sp.peaks(sp.daily(x.reshape(-1, 720), law, par))
        masks[j : j + 4] = (p > cuts[0]).reshape(-1, 100, sp.P)
    return {"cross": np.packbits(masks, axis=1), "cuts": cuts}


def times(rng, law, n, par, cuts):
    # A fifth row holds the two uncalibrated alarms. Remaining entries are never used.
    base = np.full(sp.P, np.inf)
    base[0] = -np.inf
    base[9] = 50.0
    scan = np.vstack([cuts, base])
    y = np.zeros((3, n, 2, 5, sp.P), dtype=np.int16)
    for j in range(0, n, 128):
        orig = sp.paths(rng, law, min(128, n - j), 2).reshape(-1, 720)
        for z in range(3):
            x = orig.copy()
            if z == 0:
                x[:, 360:] += 1
            elif z == 1:
                x[:, 360:] *= 1.5
            else:
                x[:, 360:384] *= 2
            y[z, j : j + 128] = sp.firsts(sp.daily(x, law, par), scan).reshape(-1, 2, 5, sp.P)
    assert np.array_equal(y[0] * (y[0] < 361), y[2] * (y[2] < 361))
    return {"times": y, "cuts": cuts}


def compute(law, c, r, b):
    rng = seed(law, c, r, b)
    par = setup(law, c)
    if r in (1, 2):
        x = independent(rng, law, BLOCK - int(r == 1 and b == 199), par)
        result = tail(x)
        if r == 1 and b == 0:
            result["small"] = np.sort(x[:43999], axis=0)[-22:]
            result["par"] = par
        if r == 2:
            result["base"] = np.array([np.isfinite(x[:, 0]).sum(), (x[:, 9] > 50).sum()])
        return result
    cuts = get_cuts(law, c)
    return panel(rng, law, 200, par, cuts) if r == 3 else times(rng, law, 1000, par, cuts)


def interval(value, n, tail, width=1.0):
    eps = width * math.sqrt(math.log(1 / tail) / (2 * n))
    return [max(1.0 - width, value - eps), min(1.0, value + eps)]


def cases(t, z):
    useful = (t >= 361) & (t <= (384 if z == 2 else 720))
    good = t >= 361
    x = int(useful.sum())
    return {
        "early": int(((t > 0) & (t < 361)).sum()),
        "by384": int((good & (t <= 384)).sum()),
        "by528": int((good & (t <= 528)).sum()),
        "by720": int(good.sum()),
        "none": int((t == 0).sum()),
        "timely": x,
        "ci": interval(x / (2 * PAIRS), PAIRS, 0.05 / (2 * 58 * 3 * 6)),
        "delay": float(np.median(t[good] - 361)) if good.any() else None,
    }


def risk(x, base=False):
    tail = 0.05 / (2 * (12 if base else 6 * 14 * 4))
    ci = blocks.cp(x, N, tail)
    return {
        "count": x,
        "risk": x / N,
        "ci": ci,
        "pass": ci[1] <= 0.0005,
        "above": ci[0] > 0.0005,
        "matched": ci[0] >= 0.00034 and ci[1] <= 0.00046,
    }


def primary(cell):
    tail = 0.025 / (2 * 6 * 14 * 4)
    f = cell["large"]
    u = f["joint"]["bias"]["by720"] / (2 * PAIRS)
    diff = u - f["day"]["bias"]["by720"] / (2 * PAIRS)
    rate = interval(u, PAIRS, 0.025 / 8)
    gap = interval(diff, PAIRS, 0.025 / 8, 2.0)
    ris = [blocks.cp(f[r]["count"], N, tail) for r in ("joint", "day")]
    ok = rate[0] >= 0.8 and gap[0] >= 0.2 and all(0.00034 <= lo and hi <= 0.00046 for lo, hi in ris)
    no = rate[1] < 0.8 or gap[1] < 0.2 or any(lo > 0.00046 or hi < 0.00034 for lo, hi in ris)
    return {
        "rate": u,
        "gain": diff,
        "rate_ci": rate,
        "gain_ci": gap,
        "risk_ci": ris,
        "rate_ci_separate": interval(u, PAIRS, 0.05 / 8),
        "gain_ci_separate": interval(diff, PAIRS, 0.05 / 8, 2.0),
        "verdict": "pass" if ok else "reject" if no else "open",
    }


def per_cell(law, c, fetch):
    par = setup(law, c)
    ref = fetch(file(law, c, 1, 0))
    np.testing.assert_array_equal(par, ref["par"])
    cuts = calibration(law, c, fetch)
    count = np.zeros_like(cuts, dtype=np.int64)
    base = np.zeros(2, dtype=np.int64)
    for i in range(200):
        raw = fetch(file(law, c, 2, i))
        assert np.all(raw["ceiling"] <= cuts.min(0)) and int(raw["count"]) == BLOCK
        count += (raw["tail"][:, None, :] > cuts[None, :, :]).sum(axis=0)
        base += raw["base"]
    panels = []
    altered = []
    for i in range(200):
        raw = fetch(file(law, c, 3, i))
        np.testing.assert_array_equal(cuts, raw["cuts"])
        panels.append(np.unpackbits(raw["cross"], axis=1, count=100).sum(1))
    for i in range(10):
        raw = fetch(file(law, c, 4, i))
        np.testing.assert_array_equal(cuts, raw["cuts"])
        altered.append(raw["times"])
    hits = np.concatenate(altered, axis=1)
    null = np.concatenate(panels).astype(float)
    assert hits.shape == (3, PAIRS, 2, 5, sp.P) and null.shape == (PANEL, sp.P)
    cell = {"fit": par.tolist()}
    for j, key in enumerate((*RULES, "native")):
        row = {}
        for i, col in enumerate(SCORES):
            if key == "native":
                if i not in (0, 9):
                    continue
                stats = risk(int(base[int(i == 9)]), True)
                stats["cut"] = float(par[0]) if i == 0 else 50.0
            else:
                stats = risk(int(count[j, i]))
                stats["cut"] = float(cuts[j, i])
            if key == "large":
                v = null[:, i]
                mu = float(v.mean())
                stats["joint_null"] = {
                    "V": mu,
                    "fwer": float(np.mean(v >= 1)),
                    "three": float(np.mean(v >= 3)),
                    "ci": blocks.emp(mu, float(v.var(ddof=1)), PANEL, 100, 0.05 / (2 * 84)),
                }
            for z, case in enumerate(SCENARIOS):
                stats[case] = cases(hits[z, :, :, j, i], z)
            row[col] = stats
        cell[key] = row
    return cell


def summarize(fetch):
    cells = {f"{law}-{c}": per_cell(law, c, fetch) for law, c in COMBOS}
    decisions = [primary(cells[f"1-{c}"]) for c in range(2)]
    tags = [x["verdict"] for x in decisions]
    return {
        "cells": cells,
        "primary": decisions,
        "verdict": "reject" if "reject" in tags else "pass" if tags == ["pass", "pass"] else "open",
        "versions": {"river": river.__version__},
    }


def smoke():
    for law in range(3):
        rng = seed(law, 0, 4, 0, True)
        par = sp.setup(lambda b, law=law: seed(law, 0, 0, b, True), law, 256)
        sp.smoke(law, par, rng)
        y = independent(rng, law, 600, par)
        a = tail(y)
        np.testing.assert_array_equal(np.sort(a["tail"], axis=0), np.sort(y, axis=0)[-KEEP:])
        cuts = np.stack([np.sort(y, axis=0)[-x] for x in (4, 8, 2, 1)])
        check = times(rng, law, 25, par, cuts)
        assert check["times"].shape == (3, 25, 2, 5, sp.P)
        single = panel(rng, law, 4, par, cuts)
        assert np.unpackbits(single["cross"], axis=1, count=100).shape == (4, 100, 14)
        k = 0
        a1 = sp.paths(seed(law, 0, 1, 1, True), law, 2, 2)
        b1 = sp.paths(seed(law, 0, 1, 1, True), law, 2, 2)
        np.testing.assert_array_equal(a1, b1)
        assert np.all(np.isfinite(a1[:, k, :]))
    assert len(jobs()) == 3660


if __name__ == "__main__":
    blocks.run(HERE, smoke, jobs(), compute, summarize, (sp.HERE,), workers=13, group=24)
