"""Small exact trees and a non-recursive cross-check for E249."""

import itertools
from fractions import Fraction as F

import numpy as np
from core import NULL, PRICE, A, Q, W, envelope, fixed, scores


def tiny():
    counts = []
    for h, w in ((3, 2), (4, 1), (6, 3)):
        s = h - w + 1
        masses = [F(0)] * 6
        for seq in itertools.product((0, 1), repeat=h + 1):
            z = scores(np.array(seq, np.uint8), 1, w, np.exp2(-np.arange(h + 1, dtype=float)))
            edges = [2 * x + y for x, y in itertools.pairwise(seq)]
            p = F(3 if seq[0] else 17, 20)
            lr = [F(1)]
            for edge in edges:
                p *= F(round(A[edge] * 50), 50)
                lr.append(lr[-1] * F(round(Q[edge] * 50), round(A[edge] * 50)))
            mix = sum(lr[h] / lr[r] for r in range(s)) / s
            best = F(0)
            stop = 0
            for t in range(1, h + 1):
                active = range(max(0, t - w), min(s, t))
                a = sum(lr[t] / lr[min(t, r)] for r in range(s)) / s
                b = sum(lr[t] / lr[r] for r in active) / s
                d = sum(lr[t] / lr[r] / 2 ** (r + w - t) for r in active) / s
                np.testing.assert_allclose(z[t - 1], list(map(float, (a, b, d))), rtol=1e-12)
                best = max(best, (b - F(1, 2)) / a)
                if d >= F(1, 2) and seq[t] and not stop:
                    stop = t
                    masses[0] += p
                    masses[1] += p * mix / a
                    masses[2] += p * sum(lr[h] / lr[r] for r in active) / s
                    masses[3] += p * mix * b / a
            masses[4] += p * mix * best
            masses[5] += p * mix
        assert masses[0] == masses[1] and masses[2] == masses[3]
        assert masses[2] <= masses[0] / 2 + masses[4] and masses[5] == 1
        counts.append({"h": h, "w": w, "words": 2 ** (h + 1), "level": str(masses[0]), "power": str(masses[2])})
    return counts


def direct(x, f, tau, y, upper):
    from scipy.optimize import minimize_scalar

    edges = 2 * x[:-1] + x[1:]
    lr = np.log(Q / A)[edges[719:]]
    p = np.r_[0.0, np.cumsum(lr)]
    target = np.zeros((720, 3))
    for j in range(720):
        starts = np.arange(max(0, j - 191), min(j + 1, 529))
        v = np.exp(p[j + 1] - p[starts])
        target[j] = (
            np.exp(p[j + 1] - p[: min(j + 1, 529)]).sum() + max(0, 528 - j),
            v.sum(),
            v @ np.exp((j - 191 - starts) / 10),
        )
    target /= 529
    np.testing.assert_allclose(scores(x, 720, 192, W), target, rtol=1e-11)
    a, b, d = target.T
    for i in range(2):
        hit = np.flatnonzero((d >= 90) & (f if i else True))
        assert tau[i] == (hit[0] + 1 if len(hit) else 0)
        if len(hit):
            j = hit[0]
            cnt = np.bincount(edges[719 : 720 + j], minlength=4)
            np.testing.assert_allclose(
                y[i], [1 / a[j], 1.005 * np.exp(envelope(cnt, True)) / a[j], b[j] / a[j]], rtol=1e-11
            )
    for k, r in enumerate(NULL):
        ratios = np.exp(np.cumsum(np.log(r / A)[edges])[719:])
        for l, price in enumerate(PRICE):
            np.testing.assert_allclose(upper[k, l], max(0, np.max((b - price * ratios) / a)), atol=1.0e-11)
    for t in (1, 192, 529, 720):
        n = np.bincount(edges[: 719 + t], minlength=4)

        def fun(u, n=n):
            return -np.log(np.array([1 - u, u, 0.4 - u, 0.6 + u]) / A) @ n

        best = minimize_scalar(fun, method="bounded", bounds=(0.0, 0.4), options={"xatol": 1.0e-13})
        np.testing.assert_allclose(fixed(n), -best.fun, atol=1.0e-7)
        assert envelope(n, False) + 1.0e-7 >= fixed(n)
