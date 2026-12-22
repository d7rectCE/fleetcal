"""Information limit for persistent changes under two AR-GARCH models."""

import argparse
import hashlib
import json
import math
import platform
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
from itertools import product
from pathlib import Path

import numba as nb
import numpy as np
from matplotlib.figure import Figure
from scipy.stats import beta, t

HERE = Path(__file__).resolve().parent
DESIGN = HERE.parent / "E04-dependent-calibration/design-development.json"
CASES = [x for x in json.loads(DESIGN.read_bytes())["scenarios"] if x["name"] in ("kel_garch", "pen_garch")]
SEEDS = (195014, 195114)
TIMES = (24, 72, 168, 240, 336, 360, 432, 504, 576, 648, 720)
CONFIG = ((0, 1.5), (72, 1.5), (360, 1.5), (552, 1.5), (72, 1.25), (72, 2.0))
GRID = np.arange(1, 2001) / 2000.0
Q = 0.0005
H = 720
PRE = 350 + 2160
SIZES = (80000, 120000)
BATCH = 500
ROWS = [(j, d) for j, (tau, s) in enumerate(CONFIG) for d in TIMES if d + tau <= H]
CELLS = len(ROWS) * len(CASES) * len(SEEDS)
ALPHA = 0.05 / (2 * CELLS)
EPS = math.sqrt(math.log(len(GRID) / ALPHA) / (2 * SIZES[1]))
RES = HERE / "results"


def check(ok, why):
    if not ok:
        raise AssertionError(why)


def sha(path):
    b = path.read_bytes()
    if path.suffix in (".md", ".py", ".json", ".csv"):
        b = b.replace(b"\r\n", b"\n")
    if path.name == "README.md":
        b = b.split("\n## Результат".encode())[0].rstrip()
    return hashlib.sha256(b).hexdigest()


def encode(data):
    return (json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n").encode()


@nb.njit(nogil=True)
def forward(noise, phi, a, b, alt, configs, rows):
    omega = 1 - a - b
    ar = math.sqrt(1 - phi * phi)
    out = np.empty((len(noise), len(rows)))
    x = np.empty(H + 1)
    var = np.empty(H)
    for n, z in enumerate(noise):
        v = 1.0
        u = 0.0
        for i in range(len(z)):
            if i >= PRE:
                x[i - PRE] = u
                var[i - PRE] = v
            e = z[i] * math.sqrt(v)
            u = phi * u + ar * e
            v = omega + a * e**2 + b * v
        x[H] = u
        pos = 0
        for j in range(len(configs)):
            tau = int(configs[j, 0])
            m = configs[j, 1]
            v0 = var[tau]
            v1 = var[tau]
            prev0 = x[tau]
            prev1 = x[tau]
            total = 0.0
            for i in range(tau, H):
                y = x[i + 1] * m if alt else x[i + 1]
                e0 = (y - phi * prev0) / ar
                e1 = (y / m - phi * prev1) / ar
                total += (
                    0.5 * math.log(v0 / v1)
                    - math.log(m)
                    + 2.5 * (math.log1p(e0 * e0 / (2 * v0)) - math.log1p(e1 * e1 / (2 * v1)))
                )
                prev0 = y
                prev1 = y / m
                v0 = omega + a * e0**2 + b * v0
                v1 = omega + a * e1**2 + b * v1
                if pos < len(rows) and rows[pos, 0] == j and i + 1 - tau == rows[pos, 1]:
                    out[n, pos] = total
                    pos += 1
        if pos != len(rows):
            raise ValueError("unfilled positions")
    return out


def draw(seed, geo, alt, i, n=BATCH):
    rng = np.random.default_rng(np.random.SeedSequence([seed, geo, alt, i]))
    return rng.standard_t(4, (n, PRE + H)) / math.sqrt(2)


def compute(z, geo, alt):
    c = CASES[geo]
    return forward(z, c["phi"], c["garch_alpha"], c["garch_beta"], alt, np.array(CONFIG), np.array(ROWS))


def direct(z, geo, alt):
    c = CASES[geo]
    phi, a, b = c["phi"], c["garch_alpha"], c["garch_beta"]
    from scipy.signal import lfilter

    innovations = []
    v = 1.0
    for u in z:
        innovations.append(u * math.sqrt(v))
        v = 1 - a - b + a * innovations[-1] ** 2 + b * v
    k = math.sqrt(1 - phi**2)
    raw = lfilter([k], [1.0, -phi], innovations)
    logs = []
    for tau, s in CONFIG:
        start = tau + PRE
        y = raw.copy()
        if alt:
            y[start:] *= s

        def density(ratio, y=y, start=start):
            norm = y.copy()
            norm[start:] /= ratio
            eps = lfilter([1, -phi], [k], norm)
            variance = lfilter([1], [1, -b], np.r_[1.0, 1 - a - b + a * eps[:-1] ** 2])
            st = np.sqrt(variance / 2)
            return t.logpdf(eps[start:], 4, scale=st[start:]) - np.log(k * ratio)

        logs.append(np.cumsum(density(s) - density(1)))
    return np.array([logs[j][d - 1] for j, d in ROWS])


def gap(w, q=Q):
    z = np.sort(w)
    lam = GRID / q
    i = np.searchsorted(z, np.log(lam), side="right")
    # Terms with exp(-W)>1/min(lambda) have zero positive part for every node.
    tail = np.append(np.cumsum(np.exp(-np.maximum(z, math.log(lam[0])))[::-1])[::-1], 0.0)
    g = (len(w) - i - lam * tail[i]) / len(w)
    return min(1.0, float(np.min(GRID + g)))


def smoke():
    check(len(CASES) == 2 and EPS < 0.009, "design")
    for case in CASES:
        check(case["df"] == 4 and case.get("burn", 350) == 350, "law")
    for g, alt in product(range(2), range(2)):
        z = draw(195013, g, alt, 0, 3)
        w = compute(z, g, alt)
        for i, r in enumerate(z):
            np.testing.assert_allclose(w[i], direct(r, g, alt), rtol=0, atol=2e-9)
    # P0=(.9,.1), P1=(.3,.7). With quota .05 randomize on the second atom.
    sample = np.log(np.array([1 / 3] * 3 + [7.0] * 7))
    for q, ref in [(0.05, 0.35), (0.1, 0.7), (0.4, 0.8)]:
        check(ref - 1e-12 <= gap(sample, q) <= ref + 1 / 2000 + 1e-12, "finite optimum")
    print("E195 smoke OK", CELLS, EPS, flush=True)


def series(seed, geo):
    vals = []
    for alt, n in enumerate(SIZES):

        def task(i, alt=alt):
            return compute(draw(seed, geo, alt, i), geo, alt)

        with ThreadPoolExecutor(max_workers=7) as pool:
            w = np.concatenate(list(pool.map(task, range(n // BATCH))))
        check(w.shape == (n, len(ROWS)) and np.isfinite(w).all(), "paths")
        vals.append(w)
    data = []
    for col, (j, d) in enumerate(ROWS):
        tau, s = CONFIG[j]
        optimum = gap(vals[1][:, col])
        count = int((vals[0][:, col] > math.log(1 / Q)).sum())
        data.append(
            {
                "seed": seed,
                "law": CASES[geo]["name"],
                "tau": tau,
                "s": s,
                "hours": d,
                "lower": max(0.0, optimum - EPS - 1 / len(GRID)),
                "upper": min(1.0, optimum + EPS),
                "grid": optimum,
                "null_count": count,
                "null_interval": [
                    float(beta.ppf(ALPHA, count, SIZES[0] + 1 - count)) if count else 0.0,
                    float(beta.ppf(1 - ALPHA, count + 1, SIZES[0] - count)) if count < SIZES[0] else 1.0,
                ],
                "fixed_hits": int((vals[1][:, col] > math.log(1 / Q)).sum()),
            }
        )
    print(seed, geo, [(x["hours"], round(x["grid"], 3)) for x in data if x["tau"] == 72 and x["s"] == 1.5], flush=True)
    return data


def figure(data):
    fig = Figure(figsize=(9, 4.9), layout="constrained")
    ax = fig.subplots()
    for c, color in zip(CASES, ["#116760", "#b34826"], strict=True):
        t = np.array(
            [
                [r[k] for k in ("hours", "lower", "upper", "grid")]
                for r in data
                if r["law"] == c["name"] and r["tau"] == 72 and r["s"] == 1.5
            ]
        )
        x, inv = np.unique(t[:, 0], return_inverse=True)
        a = np.array([t[inv == i, 1].min() for i in range(len(x))])
        b = np.array([t[inv == i, 2].max() for i in range(len(x))])
        y = np.array([t[inv == i, 3].mean() for i in range(len(x))])
        ax.plot(x, 100 * y, "o-", color=color, label=c["name"], lw=1.8)
        ax.fill_between(x, 100 * a, 100 * b, color=color, alpha=0.18)
    ax.axhline(80, ls="--", color="#506474", label="Цель 80%")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set(
        ylim=(0, 103),
        xticks=x,
        xlabel="Часы после изменения",
        ylabel="Оптимальная мощность, %",
        title="Полные наблюдения и известное начало  ·  масштаб ×1,5 после 72 часов",
    )
    ax.legend(loc="lower right", frameon=False)
    fig.savefig(HERE / "report/limit.png", dpi=145)


def main():
    parser = argparse.ArgumentParser()
    opts = parser.add_mutually_exclusive_group(required=True)
    for key in ("run", "smoke", "verify"):
        opts.add_argument("--" + key, action="store_true")
    args = parser.parse_args()
    smoke()
    if args.smoke:
        return
    status = RES / "status.json"
    files = [HERE / "README.md", Path(__file__), DESIGN]
    manifest = {
        "sources": {p.name: sha(p) for p in files},
        "python": platform.python_version(),
        "versions": {k: version(k) for k in ("numpy", "scipy", "numba", "matplotlib")},
    }
    data = []
    parts = []
    if args.run:
        RES.mkdir(exist_ok=True)
        (HERE / "report").mkdir(exist_ok=True)
        if status.exists():
            last = json.loads(status.read_bytes())
            check(last["sources"] == manifest["sources"], "refuse source mix")
        status.write_bytes(encode(dict(manifest, state="running", completed=0)))
    for seed, geo in product(SEEDS, range(2)):
        part = RES / f"part-{seed}-{geo}.json"
        batch = series(seed, geo)
        if args.run:
            part.write_bytes(encode(batch))
            status.write_bytes(encode(dict(manifest, state="running", completed=len(parts) + 1)))
        check(json.loads(part.read_bytes()) == batch, "rows")
        parts.append(part)
        data += batch
    report = RES / "summary.json"
    obj = {
        "epsilon": EPS,
        "grid_step": 1 / len(GRID),
        "cells": CELLS,
        "n0": SIZES[0],
        "n1": SIZES[1],
        "q": Q,
        "rows": data,
    }
    target = HERE / "report/limit.png"
    if args.run:
        report.write_bytes(encode(obj))
        figure(data)
    check(json.loads(report.read_bytes()) == obj, "replay")
    manifest.update(
        state="complete", completed=len(parts), artifacts={p.name: sha(p) for p in [report, target, *parts]}
    )
    if args.run:
        status.write_bytes(encode(manifest))
    check(json.loads(status.read_bytes()) == manifest, "hash")
    print("E195 verified" if args.verify else "E195 complete")


if __name__ == "__main__":
    main()
