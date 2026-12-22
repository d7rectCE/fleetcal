"""Bounds on the timely detection of a one-day scale change in 30 days."""

import math
import sys
from pathlib import Path

import numpy as np
from numba import njit
from scipy.integrate import quad
from scipy.stats import chi2

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "monitoring_tools"))
import blocks

Q = 0.0005
N = (60000, 240000, 80000)
B = 2000
D = 30
A = math.sqrt(0.3)
C = math.sqrt(0.7)
S = A + C
G = math.sqrt(0.51)
T = 0.05 / (2 * 8 * 63)


def name(l, c, r, i):
    return f"l{l}-c{c}-r{r}-{i:03d}.npz"


def jobs():
    return [
        (name(l, c, r, i), (l, c, r, i)) for l in range(2) for c in range(2) for r in range(3) for i in range(N[r] // B)
    ]


def density(x):
    return 2 * S / math.pi * ((S * S + A * C) * S * S + (S * S - 3 * A * C) * x * x) / (S * S + x * x) ** 3


@njit(nogil=True)
def logpdf(x, law):
    if not law:
        return -0.5 * x * x
    v = x * x
    return math.log((S * S + A * C) * S * S + (S * S - 3 * A * C) * v) - 3 * math.log(S * S + v)


@njit(nogil=True)
def simulate(z, days, law, null):
    n = len(z)
    out = np.full((n, 2), -np.inf)
    for i in range(n):
        pos = 512 + 24 * days[i]
        e = 0.0
        for j in range(pos):
            e = 0.7 * e + G * z[i, j]
        for j in range(pos, pos + (720 if null else 24), 24):
            for a in range(2):
                s = 2.0 + a
                w = -24 * math.log(s)
                for k in range(24):
                    x = z[i, j + k]
                    offset = (s - 1) * 0.7 * e / G if k == 0 else 0.0
                    if null:
                        w += logpdf((x - offset) / s, law) - logpdf(x, law)
                    else:
                        w += logpdf(x, law) - logpdf(s * x + offset, law)
                out[i, a] = max(out[i, a], w)
            if null:
                for k in range(24):
                    e = 0.7 * e + G * z[i, j + k]
    return out


def compute(l, c, r, i, small=False):
    rng = np.random.default_rng([20261212160, l, c, r, i] + ([99] if small else []))
    n = 48 if small else B
    d = rng.integers(30, size=n) if r != 2 else np.zeros(n, dtype=int)
    shape = (n, 1232)
    if l:
        z = rng.standard_t(3, shape)
        z *= A / math.sqrt(3)
        z += C / math.sqrt(3) * rng.standard_t(3, shape)
    else:
        z = rng.standard_normal(shape)
    w = simulate(z, d, l, r == 2)
    assert np.isfinite(w).all()
    return {"w": w, "day": d}


def choose(w):
    x = np.sort(w)
    pos = np.searchsorted(x, np.arange(2501) / 100, side="right")
    # Avoid exponentiating large negative log ratios on the unused left tail.
    tails = np.r_[np.cumsum(np.exp(-np.maximum(x[::-1], 0)))[::-1], 0.0]
    return float(np.flatnonzero(D * tails[pos] / len(x) <= 0.00042)[0] / 100)


def evaluate(pilot, w, null):
    h = choose(pilot)
    n = len(w)
    v = np.exp(np.minimum(0.0, h - w)) * (w > h)
    b = np.array(blocks.emp(v.mean(), v.var(ddof=1), n, 1.0, T))
    risk = D * math.exp(-h) * v.mean()
    limits = D * math.exp(-h) * b
    hits = int((w > h).sum())
    alt = blocks.cp(hits, n, T)
    power = max(0.0, alt[0] - limits[1])
    direct = int((null > h).sum())
    p0 = blocks.cp(direct, len(null), 0.05 / 16)
    grid = np.arange(61) / 4
    gap = math.sqrt(math.log(1 / T) / (2 * n))
    excess = np.array([(-np.expm1(np.minimum(0.0, g - w))).mean() for g in grid])
    bounds = excess + gap + np.exp(grid) * Q / D
    known = excess + gap + np.exp(grid) * Q
    up = min(1.0, float(bounds.min()))
    assert 0 <= risk <= limits[1] and power <= up
    return {
        "h": h,
        "n": n,
        "hit": hits,
        "exceed": hits / n,
        "sumrisk": risk,
        "sum_L": limits[0],
        "sum_U": limits[1],
        "direct_n": len(null),
        "direct_hits": direct,
        "direct_L": p0[0],
        "direct_U": p0[1],
        "lower": power,
        "upper": up,
        "known_upper": min(1.0, float(known.min())),
        "logc": float(grid[bounds.argmin()]),
        "error": gap,
        "verdict": "impossible" if up < 0.8 else ("achieved" if power >= 0.8 and limits[1] <= Q else "open"),
    }


def summarize(fetch):
    out = []
    for l in range(2):
        for c in range(2):
            sets = [np.concatenate([fetch(name(l, c, r, i))["w"] for i in range(n // B)]) for r, n in enumerate(N)]
            for a in range(2):
                row = evaluate(*(x[:, a] for x in sets))
                out.append(dict(law=("AR-N", "AR-T")[l], cohort=c, s=a + 2, **row))
    day = -math.expm1(math.log1p(-Q) / D)
    base = [chi2.sf(chi2.isf(day, 23) / (s * s), 23) * sum((1 - day) ** i for i in range(D)) / D for s in [2, 3]]
    return {"records": out, "energy_normal": base}


def smoke():
    for k, target in [(0, 1), (2, 1)]:
        assert abs(quad(lambda x, k=k: x**k * density(x), -np.inf, np.inf)[0] - target) < 1e-10

    def f(x, b):
        return 2 / (math.pi * b * (1 + (x / b) ** 2) ** 2)

    for t in (0.0, 0.5, 2.0, 5.0, 12.0):
        assert abs(quad(lambda x, t=t: f(x, A) * f(t - x, C), -np.inf, np.inf, epsabs=1e-13)[0] - density(t)) < 1e-11
    for l, c, r in [(0, 0, 1), (1, 0, 0), (1, 1, 1), (1, 0, 2)]:
        u = compute(l, c, r, 0, True)
        np.testing.assert_array_equal(u["w"], compute(l, c, r, 0, True)["w"])
    z = np.random.default_rng(998).normal(size=(1, 1232))
    for law in [0, 1]:
        for day in [0, 15, 29]:
            at = 512 + day * 24
            e = np.zeros(1233)
            for k in range(1232):
                e[k + 1] = 0.7 * e[k] + G * z[0, k]
            for a in range(2):
                y = e[at : at + 25].copy()
                y[1:] *= a + 2
                zp = (y[1:] - 0.7 * y[:-1]) / G
                old = z[0, at : at + 24]
                w = -24 * math.log(a + 2) + sum(logpdf(x, law) - logpdf(y1, law) for x, y1 in zip(old, zp, strict=True))
                assert abs(simulate(z, np.array([day]), law, False)[0, a] - w) < 1e-9
    assert len(jobs()) == 760


if __name__ == "__main__":
    blocks.run(HERE, smoke, jobs(), compute, summarize, workers=7, group=16)
