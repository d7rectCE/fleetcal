"""State-aware cost bound on an existing independent-panel experiment."""

import csv
import json
import math
import sys
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "monitoring_tools"))
import blocks

OLD = HERE.parent / "E159B-adaptive-control"
SRC = OLD / "results"
SUMMARY = SRC / "summary.json"
QUANT = OLD / "report/quantiles.csv"
STATUS = SRC / "status.json"
META = json.loads(STATUS.read_bytes())
H = 24
K = 100
N = 10_000_000
T = H * K
POL = ["never", "cal3", "month", "spend", "clip", "shape", "raw"]
CASES = ["null", "bias", "scale"]
TAIL = 0.05 / 60


def oracle(p=Fraction(1, 100)):
    f = Fraction(0)
    g = [Fraction(720)] * (H + 2)
    for h in range(1, H + 1):
        g = [min(30 * a + 30 + f, g[a + 1]) for a in range(len(g) - 1)]
        f = (1 - p) * f + p * g[1]
    return f


@lru_cache(maxsize=1)
def grid():
    assert blocks.sha(SUMMARY) == META["summary_sha"]
    data = blocks.read(SUMMARY)
    with QUANT.open(encoding="utf-8-sig") as file:
        u = np.array([float(w["safe"]) for w in csv.DictReader(file)])
    assert len(u) == 5000 and np.all(u >= data["upper"]) and np.all(np.diff(u) > 0)
    assert len(data["slope"]) == T
    harm = np.cumsum(1 / np.arange(1, T + 1))
    mat = np.zeros((5, T, T), np.uint16)
    for i in range(T):
        j = np.arange(1, i + 2)
        scaled = np.minimum(data["slope"][i] * j, 5000 * 2**20)
        cut = np.minimum(0.0005, 0.05 * j / (T * harm[i]))
        ps = [0.0005, 0.05 / T, cut, scaled / (N * 2**20)]
        for idx, levels in enumerate(ps):
            mat[idx, i, : i + 1] = np.searchsorted(u, levels, side="right")
        mat[4, i, : i + 1] = scaled // (2**20)
    low = mat[1:4, :, 0].min(axis=1)
    high = mat[1:4].max(axis=(1, 2))
    assert np.all(low > 0)
    return mat, low, high


@njit(nogil=True)
def replay(x, onset, mat):
    out = np.zeros((len(x), 3, 7, 5))
    for b in range(len(x)):
        for scenario in range(3):
            for rule in range(7):
                active = np.zeros(100, np.bool_)
                V = L = R = Ntr = M = 0
                remaining = np.zeros(100, np.int32)
                for t in range(24):
                    for k in range(100):
                        now = active[k] or (scenario != 0 and onset[b, t, k] > 0)
                        if now:
                            L += 30
                            remaining[k] += 30
                        alarm = False
                        if rule >= 2:
                            alarm = x[b, t, k, scenario if now else 0] <= mat[rule - 2, t * 100 + k, R]
                        update = alarm or (rule == 1 and t % 3 == 2)
                        if update:
                            Ntr += 1
                            remaining[k] = 0
                        if alarm:
                            R += 1
                            V += int(not now)
                        active[k] = now and not update
                M = active.sum()
                price = (5 * V + L - remaining.sum() + 720 * M + 30 * Ntr) / 100
                out[b, scenario, rule] = np.array([float(V), float(L), float(M), float(Ntr), price])
    return out


def name(c, i):
    return f"c{c}-r2-b{i:03d}.npz"


def compute(c, i):
    mat, low, high = grid()
    d = blocks.verify_block(OLD, name(c, i), META)
    x = d["ranks"]
    assert x.shape == (100, H, K, 3)
    on = np.unpackbits(d["onsets"], axis=2, count=K)
    history = replay(x, on, mat)
    panels = np.array(
        [
            np.stack(
                [(x[:, :, :, 0] <= hi).sum(axis=2), (x[:, :, :, 1] > lo).sum(axis=2), (x[:, :, :, 2] > lo).sum(axis=2)],
                axis=-1,
            ).reshape(-1, 3)
            for lo, hi in zip(low, high, strict=True)
        ],
        dtype=np.uint8,
    )
    return {"panel": panels, "costs": history}


def mean_ci(x, cap):
    mu = float(np.mean(x))
    return [mu, *blocks.emp(mu, float(np.var(x, ddof=1)), x.size, cap, TAIL)]


def frontier(table):
    def better(x, y):
        return all(x[k] <= y[k] for k in ("V", "L", "cost")) and any(x[k] < y[k] for k in ("V", "L", "cost"))

    for v in table:
        v["beats_by"] = [u["policy"] for u in table if better(u, v)]
        v["front"] = not v["beats_by"]


def summarize(fetch):
    out = []
    bounds = []
    bench = float(oracle())
    _, low, high = grid()
    old = {(r["c"], r["case"], r["policy"]): r for r in blocks.read(SUMMARY)["records"]}
    for c in range(2):
        data = [fetch(name(c, i)) for i in range(400)]
        hist = np.concatenate([b["costs"] for b in data])
        pan = np.concatenate([b["panel"] for b in data], axis=1)
        assert hist.shape == (40000, 3, 7, 5) and pan.shape == (3, 960000, 3)
        for z, case in enumerate(CASES):
            rows = []
            for idx, pol in enumerate(POL):
                x = hist[:, z, idx]
                row = {"c": c, "case": case, "policy": pol}
                for j, k in enumerate(("V", "L", "M", "Ntrain", "cost")):
                    row[k] = float(x[:, j].mean())
                    assert math.isclose(row[k], old[c, case, pol][k], abs_tol=1e-10, rel_tol=1e-12)
                rows.append(row)
                if z and 3 <= idx <= 5:
                    t = idx - 3
                    u = mean_ci(pan[t, :, 0], 100)
                    w = mean_ci(pan[t, :, z], 100)
                    costs = mean_ci(x[:, -1], 2280)
                    add = 35 * H * u[2] / 100 + (30 * H + 660) * w[2] / 100
                    upper = min(bench + add, costs[2])
                    bounds.append(
                        {
                            "c": c,
                            "case": case,
                            "policy": pol,
                            "rank_lo": int(low[t]),
                            "rank_hi": int(high[t]),
                            "U": u,
                            "W": w,
                            "price": costs,
                            "oracle": bench,
                            "limit": upper,
                            "relative": upper / bench - 1,
                            "decision": "pass"
                            if upper <= 1.05 * bench
                            else ("reject" if costs[1] > 1.05 * bench else "open"),
                        }
                    )
            frontier(rows)
            out.extend(rows)
    return {"records": out, "bounds": bounds}


def smoke():
    assert oracle() == Fraction(72, 5) and oracle(Fraction(0)) == 0
    mat, _, _ = grid()
    for rank in [1, 5001, 60]:
        x = np.full((2, H, K, 3), rank, np.uint16)
        p = np.ones((2, H, K), np.uint8)
        out = replay(x, p, mat)
        assert out[0, 0, 0, -1] == 0 and out[0, 1, 0, -1] == 720
        assert out[0, 1, 1, -1] == 960
        if rank == 1:
            assert out[0, 1, 5, -1] == 1440
        if rank == 5001:
            assert out[0, 1, 5, -1] == 720
    assert META["state"] == "complete"


if __name__ == "__main__":
    blocks.run(
        HERE,
        smoke,
        [(name(c, i), (c, i)) for c in range(2) for i in range(400)],
        compute,
        summarize,
        (STATUS, SUMMARY, QUANT),
        workers=6,
        group=16,
    )
