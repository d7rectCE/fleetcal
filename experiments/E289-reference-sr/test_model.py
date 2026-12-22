from fractions import Fraction

import numpy as np
from model import CASES, FULL, LUT, ORACLE, PLUG, SAFE, SOLO, data, evaluate


def test_conditional():
    for a, d in enumerate((41, 121)):
        for mode, m in enumerate(((11, 40), (6, 14))[a]):
            for s in range(m + 2):
                factors = [Fraction((d + 100 * b) * (m + 1), d * (m + 1) + 100 * s) for b in range(2)]
                assert (m + 1 - s) * factors[0] + s * factors[1] == m + 1
                assert list(map(float, factors)) == list(LUT[a, mode, :, s])


def test_draw():
    for key, case in enumerate(CASES):
        x, onset, _ = data(28900, case, 1, 1)
        u = np.random.default_rng([28900, key, 1, 0]).integers(400, size=x.shape, dtype=np.uint16)
        assert (onset < 721).sum() == (5 if key >= 5 else 0)
        assert not np.any((onset > 529) & (onset < 721))
        np.testing.assert_array_equal(x[:, 0], u[:, 0] < 60)
        for i, path in enumerate(x):
            p = (24, 264)
            if case in ("B", "BQ") or (case == "hetero" and i % 20 < 10):
                p = (30, 280)
            if case == "C":
                p = (16, 220)
            cond = np.where(
                np.arange(1, 1440) >= 719 + onset[i], np.array([72, 312])[path[:-1]], np.array(p)[path[:-1]]
            )
            np.testing.assert_array_equal(path[1:], u[i, 1:] < cond)


def plain(x, i, starts, threshold):
    h = x[i // 20 * 20 : i // 20 * 20 + 20, :720]
    hist = np.delete(h, i % 20, axis=0)
    queues = [hist[:, 1:][hist[:, :-1] == a].astype(int).tolist() for a in range(2)]
    pos = [0, 0]
    r = 0.0
    scores = []
    for a, b in zip(x[i, 719:-1].tolist(), x[i, 720:].tolist(), strict=True):
        m = ((11, 6), (40, 14))[r >= 100][a]
        sample = queues[a][pos[a] : pos[a] + m]
        if len(sample) < m:
            break
        pos[a] += m
        w = (141 / 41, 221 / 121)[a]
        r = (r + int(len(scores) < starts)) * (w**b / (1 + (w - 1) * (sum(sample) + b) / (m + 1)))
        scores.append(r)
    return next((j + 1 for j, v in enumerate(scores) if v >= threshold), 721), len(scores) + 1, max(scores, default=0.0)


def test_pilot():
    for case in ("A", "B", "AQ"):
        x, onset, ties = data(28900, case, 3, 2)
        x0 = x.copy()
        values, peaks = evaluate(x, ties, 100.0, 1000.0, False)
        _, check = evaluate(x, ties, 100.0, 1000.0, True)
        np.testing.assert_array_equal(check, peaks)
        for i in [*range(21), 39, 70, 199, *np.flatnonzero(onset < 721)]:
            for col, j, c in ((0, 529, SAFE), (1, 720, FULL)):
                tick, empty, peak = plain(x, i, j, c)
                assert tick == values[i, col] and empty == values[i, 9 + col]
                if col == 0:
                    np.testing.assert_allclose(peak, peaks[i, 0], rtol=1e-10)
                    assert plain(x, i, 529, 100.0)[0] == values[i, 7]
            for col, rows, cut in [
                (2, range(i // 20 * 20, i // 20 * 20 + 20), PLUG),
                (4, [i], SOLO),
                (5, None, ORACLE),
            ]:
                p = np.array([[0.94, 0.06], [0.34, 0.66]])
                if rows is not None:
                    z = x[rows, :720]
                    count = np.bincount((2 * z[:, :-1] + z[:, 1:]).ravel(), minlength=4).reshape(2, 2) + 0.5
                    p = count / count.sum(1, keepdims=True)
                lr = (np.array([[0.82, 0.18], [0.22, 0.78]]) / p)[x[i, 719:-1], x[i, 720:]]
                r = 0.0
                curve = []
                for v in lr:
                    r = (1 + r) * v
                    curve.append(r)
                assert values[i, col] == next((t + 1 for t, v in enumerate(curve) if v >= cut), 721)
                if col == 2:
                    np.testing.assert_allclose(peaks[i, 1], max(curve), rtol=1e-10)
        np.testing.assert_array_equal(x0, x)
        x[:, 1080:] ^= 1
        y, _ = evaluate(x, ties, 100.0, 1000.0, False)
        np.testing.assert_array_equal(y.clip(max=361), values.clip(max=361))


def test_empty():
    x = np.zeros((20, 1440), np.uint8)
    x[0, 719] = 1
    y, _ = evaluate(x, np.zeros((20, 6)), 9.0, 9.0, False)
    assert y[0, 9] == y[0, 10] == 1 and y[0, 0] == y[0, 1] == 721


if __name__ == "__main__":
    test_conditional()
    test_draw()
    test_pilot()
    test_empty()
    print("Exact conditional identity, generator, A/B/AQ pilot, prefixes, baselines, depletion: OK")
