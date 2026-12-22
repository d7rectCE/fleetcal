"""An independent quadratic-form check and new Gaussian null paths."""

import math
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.special import beta

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "monitoring_tools"))
import blocks

OLD = HERE.parent / "E160-burst-envelope/results/summary.json"
B = 5000
N = 200


def levels():
    return [[x["h"] for x in blocks.read(OLD)["records"] if x["law"] == "AR-N" and x["s"] == s] + [8.0] for s in (2, 3)]


def survival(s, h, alt, eps):
    a = 0.7 * (s - 1) / math.sqrt(0.51)
    if alt:
        mat = np.array([[a * a, s * a], [s * a, s * s - 1.0]])
        coef = s * s - 1.0
    else:
        mat = np.array([[-a * a, a], [a, s * s - 1.0]]) / (s * s)
        coef = 1 - 1 / (s * s)
    low, high = np.linalg.eigvalsh(mat)
    assert low < 0 < high and coef > 0
    x = h + 24 * math.log(s)

    def term(angle):
        c = coef + (high - coef) * math.sin(angle) ** 2
        y = x / c
        w = -low / (2 * c)
        series = 0.0
        for j in range(12):
            moment = math.prod(range(1, 2 * j, 2))
            inner = sum(y**k / math.factorial(k) for k in range(12 - j))
            series += w**j * moment * inner / ((1 + 2 * w) ** (j + 0.5) * math.factorial(j))
        return 2 * math.cos(angle) ** 22 / beta(0.5, 11.5) * math.exp(-y) * series

    return quad(term, 0, math.pi / 2, epsabs=eps, epsrel=eps, points=[0.3, 0.8] if eps < 1e-11 else None)[0]


def compute(c, i, small=False):
    rng = np.random.default_rng([20261212160, 42, c, i] + ([99] if small else []))
    n = 48 if small else B
    g = math.sqrt(0.51)
    prev = math.sqrt(1 - 0.49**512) * rng.normal(size=n)
    z = rng.normal(size=(n, 30, 24))
    ends = np.einsum("ijk,k->ij", z, 0.7 ** np.arange(23, -1, -1)) * g
    e = np.empty((n, 30))
    e[:, 0] = prev
    for d in range(1, 30):
        e[:, d] = 0.7**24 * e[:, d - 1] + ends[:, d - 1]
    if small:
        last = prev.copy()
        for d in range(30):
            np.testing.assert_allclose(last, e[:, d], atol=1e-13)
            for k in range(24):
                last = 0.7 * last + g * z[:, d, k]
    q = np.sum(z[:, :, 1:] ** 2, axis=2)
    a = z[:, :, 0]
    result = np.empty((2, 3, 2), dtype=np.int64)
    for idx, s in enumerate([2, 3]):
        w = 0.5 * (a * a - ((a - 0.7 * (s - 1) * e / g) / s) ** 2 + (1 - 1 / s**2) * q) - 24 * math.log(s)
        for j, h in enumerate(levels()[idx]):
            hits = w > h
            result[idx, j] = [hits.any(axis=1).sum(), hits.sum()]
    return {"counts": result}


def name(c, i):
    return f"c{c}-b{i:03d}.npz"


def summarize(fetch):
    out = []
    for c in range(2):
        data = sum(fetch(name(c, i))["counts"] for i in range(N))
        for idx, s in enumerate((2, 3)):
            for j, h in enumerate(levels()[idx]):
                x, y = map(int, data[idx, j])
                p, alt = [survival(s, h, z, 1e-13) for z in [False, True]]
                err = max(abs(survival(s, h, z, 1e-10) - u) for z, u in [(False, p), (True, alt)])
                assert err < 1e-10
                left, right = blocks.cp(x, N * B, 0.05 / 24)
                out.append(
                    {
                        "s": s,
                        "origin": j,
                        "audit": c,
                        "h": h,
                        "n": N * B,
                        "any": x,
                        "total": y,
                        "lower": left,
                        "upper": right,
                        "null_sum": 30 * p,
                        "day_alt": alt,
                        "timely_L": alt - 30 * p - 31e-10,
                        "error": err,
                        "sufficient": 30 * (p + 1e-10) <= 0.0005,
                    }
                )
    return {"records": out}


def smoke():
    for s in (2, 3):
        for h in (1.0, 7.0, 8.0):
            p = survival(s, h, False, 1e-12)
            u = survival(s, h, True, 1e-12)
            assert 0 < p < math.exp(-h) * u < 1
            step = 1e-4
            a, b = [survival(s, h + step, z, 1e-13) - survival(s, h - step, z, 1e-13) for z in [True, False]]
            assert abs(a / b / math.exp(h) - 1) < 1e-5
    for j in range(3):
        a = compute(0, j, True)["counts"]
        assert np.all(a[:, :, 1] >= a[:, :, 0])
        np.testing.assert_array_equal(a, compute(0, j, True)["counts"])


if __name__ == "__main__":
    blocks.run(
        HERE,
        smoke,
        [(name(c, i), (c, i)) for c in range(2) for i in range(N)],
        compute,
        summarize,
        (OLD,),
        workers=4,
        group=16,
    )
