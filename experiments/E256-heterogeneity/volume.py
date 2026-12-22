"""Post hoc volume appendix. No simulated data are generated here."""

import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path

import numpy as np
from numba import njit
from scipy.stats import beta, binom

HERE = Path(__file__).resolve().parent
EPS = 1e-8
TAIL = 1e-7
M = (56500, 9000)
P = (0.06, 0.66)


@njit
def shortage(n, edges, m0, m1):
    top = n * edges - m0
    if top < m1:
        return 1.0
    x = np.zeros(top + 1)
    y = np.zeros(top + 1)
    x[0] = 1.0
    for i in range(n):
        for j in range(top + 1):
            t = x[j] + y[j]
            x[j] = 0.85 * t
            y[j] = 0.15 * t
        for k in range(edges):
            for j in range(min(top, i * edges + k + 1), 0, -1):
                a, b = x[j], y[j - 1]
                x[j] = 0.94 * a + 0.34 * b
                y[j] = 0.06 * a + 0.66 * b
            y[0] = 0.06 * x[0]
            x[0] *= 0.94
    return 1.0 - np.sum(x[m1:] + y[m1:])


def tiny():
    mass = np.zeros(7)
    for bits in itertools.product((0, 1), repeat=8):
        prob = 1.0
        for start in (0, 4):
            prob *= (0.85, 0.15)[bits[start]]
            for j in range(start, start + 3):
                p = P[bits[j]]
                prob *= p if bits[j + 1] else 1 - p
        mass[sum(bits[:3]) + sum(bits[4:7])] += prob
    for a, b in itertools.product(range(8), repeat=2):
        bad = sum(v for j, v in enumerate(mass) if j < b or 6 - j < a)
        assert abs(bad - shortage(2, 3, a, b)) < 1e-13


def weights():
    rows = []
    sd = []
    tails = 0.0
    for m, p in zip(M, P, strict=True):
        s = math.sqrt(p * (1 - p) / m)
        sd.append(s)
        a, b = math.ceil(m * (p - 3.8 * s)), math.floor(m * (p + 3.8 * s))
        tails += float(binom.cdf(a - 1, m, p) + binom.sf(b, m, p))
        rows.append(np.arange(a, b + 1))
    v = [binom.pmf(row, m, p) for row, m, p in zip(rows, M, P, strict=True)]
    z0, z1 = [(row / m - p) / s for row, m, p, s in zip(rows, M, P, sd, strict=True)]
    z0 = z0[:, None]
    label = np.rint(10 * (0.22 * z0 + 0.205 * z1 + 0.013 * (z0**2 + z1**2 - 2))).astype(int)
    assert label.min() == -13 and label.max() == 20
    w = np.bincount((label + 13).ravel(), weights=np.outer(*v).ravel())
    assert 0 < 1 - w.sum() <= tails + EPS
    return w, tails + EPS


def calculate():
    tiny()
    main_file = HERE / "report/summary.json"
    main = json.loads(main_file.read_bytes())
    original_file = HERE.parent / "E251-shared-null/report/summary.json"
    original = json.loads(original_file.read_bytes())["main"]
    assert main["failure_per_bound"] == TAIL
    base = main["pairs"][0]
    assert base["c"] == base["B"] == 0
    w, veto = weights()
    prob = {str(n): float(shortage(n, 719, *M)) for n in (92, 93, 94)}
    loss = max(0.0, prob["93"] - EPS - veto)
    points = []
    for row, data in zip(original, main["series"], strict=True):
        assert all(data["reference"][k] == row[k] for k in ("bits_sha256", "onset_sha256", "by_threshold", "seed", "n"))
        n = row["n"]
        hits = np.asarray(row["by_threshold"])
        u = float(w @ hits / n)
        assert abs(u - row["bank_average"]) < 1e-11
        radius = math.sqrt(math.log(1 / TAIL) / (2 * n)) + EPS
        minimum = float(beta.ppf(TAIL, hits, n - hits + 1).min()) - EPS
        points.append(
            {
                "seed": row["seed"],
                "n": n,
                "ideal_mean": u,
                "radius": radius,
                "minimum_power_low": minimum,
                "up_to_93_power_high": u + radius - loss * minimum + EPS,
                "from_94_power_low": u - radius - prob["94"] - 2 * EPS,
            }
        )
    extra = len(points) * (len(w) + 2)
    total = main["bounds"] + extra
    assert total <= 100000
    ok = base["EV_high"] <= 0.05 and all(r["up_to_93_power_high"] < 0.8 <= r["from_94_power_low"] for r in points)
    return {
        "post_hoc": True,
        "tiny_checks": 64,
        "E251_sha256": hashlib.sha256(original_file.read_bytes()).hexdigest(),
        "E256_sha256": hashlib.sha256(main_file.read_bytes()).hexdigest(),
        "shortage": prob,
        "absolute_reserve": EPS,
        "gate_veto_high": veto,
        "shortage_inside_gate_low_93": loss,
        "series": points,
        "EV_high": base["EV_high"],
        "failure_per_bound": TAIL,
        "additional_bounds": extra,
        "E256_with_appendix_bounds": total,
        "E256_with_appendix_coverage_low": 1 - total * TAIL,
        "minimum_if_confirmed": 94 if ok else None,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    path = HERE / "report/volume.json"
    result = json.dumps(calculate(), indent=2, allow_nan=False) + "\n"
    if args.verify or path.exists():
        if path.read_bytes() != result.encode():
            raise ValueError("volume.json differs")
    else:
        with path.open("xb") as file:
            file.write(result.encode())
    print(result)
