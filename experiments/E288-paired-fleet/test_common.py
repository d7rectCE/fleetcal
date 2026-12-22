import itertools

import numpy as np
from common import E_CUT, GT, PMF, baselines, counts, data, draw, first, inputs, stepup


def test_inputs():
    for prev in (0, 1):
        z = np.zeros(7)
        for path in itertools.product((0, 1), repeat=6):
            a = prev
            mass = 1.0
            for b in path:
                p = (0.06, 0.66)[a]
                mass *= p if b else 1 - p
                a = b
            z[sum(path)] += mass
        np.testing.assert_allclose(z, counts(6)[prev])
    np.testing.assert_allclose(PMF.sum(axis=1), 1)
    for case in ("A", "B", "one", "chain", "random"):
        x, s, u = data(28800, case, 0, 2)
        raw = np.random.default_rng([28800, ("cal", "A", "B", "one", "chain", "random").index(case), 0, 0]).integers(
            400, size=(200, 1440), dtype=np.uint16
        )
        np.testing.assert_array_equal(x[:, 0], raw[:, 0] < 60)
        last = x[:, :-1].astype(int)
        p = 30 + 250 * last if case == "B" else 24 + 240 * last + 48 * (np.arange(1, 1440) >= 719 + s[:, None])
        np.testing.assert_array_equal(x[:, 1:], raw[:, 1:] < p)
        assert np.all((s < 721).reshape(-1, 100).sum(1) == {"one": 1, "chain": 10, "random": 10}.get(case, 0))
    lr, sr, v, plug = inputs(x, u)
    a = x[:, 719:-1]
    b = x[:, 720:]
    expected = np.array([[41 / 47, 3], [11 / 17, 39 / 33]])[a, b]
    np.testing.assert_allclose(lr, expected)
    r = np.zeros(200)
    for j in range(720):
        r = (r + 1) * expected[:, j]
        np.testing.assert_allclose(r, sr[:, j], rtol=1e-11)
    for j in range(6):
        c = b[:, j * 120 : (j + 1) * 120].sum(1)
        before = a[:, j * 120]
        np.testing.assert_allclose(1 / v[:, j], GT[before, c] + (1 - u[:, j]) * PMF[before, c])
    assert np.isfinite(plug).all()
    assert draw is not None


def test_rank():
    fixed = np.zeros((100, 6))
    fixed[:3, 0] = [3999.0, 4010.0, 4001.0]
    fixed[:3, 1] = [4000.0, 4010.0, 4001.0]
    fixed[:2, 2] = 6000.0
    h = stepup(fixed, 100.0) >= 12000
    assert not h[:, 0].any() and h[:3, 1].all() and h[:, 1].sum() == 3 and h[:, 2].sum() == 2
    for case in ("A", "chain", "random"):
        x, _s, u = data(28800, case, 1, 2)
        _, sr, v, _ = inputs(x, u)
        for scores, cap, threshold in [(sr, 10000.0, E_CUT), (v, 100.0, 12000.0)]:
            adjusted = stepup(scores, cap)
            for val in (cap, threshold):
                for start in [0, 100]:
                    a = scores[start : start + 100]
                    ranks = np.arange(1, 101)[:, None]
                    k = np.max(np.where(np.sort(a, axis=0)[::-1] * ranks >= val, ranks, 0), axis=0)
                    flags = (a * np.maximum(k, 1) >= val) & (k > 0)
                    np.testing.assert_array_equal(flags, adjusted[start : start + 100] >= val)
                    t = np.where(flags.any(1), (flags.argmax(1) + 1) * (720 // a.shape[1]), 721)
                    np.testing.assert_array_equal(t, first(adjusted[start : start + 100], val))
        cuts = {"edBH": E_CUT, "edBonf": E_CUT, "Bonf": 12000.0, "BH": 12000.0, "SR1": E_CUT, "SR20": E_CUT}
        times, _, _ = baselines(x, u, cuts)
        for key in cuts:
            np.testing.assert_array_equal(times[key], times[key + "_match"])


def test_plug_in():
    x, _, u = data(28800, "one", 6, 1)
    _, _, _, plug = inputs(x, u)
    for i in [3, 20, 99]:
        for variant, rows in enumerate(([i], range(i // 20 * 20, i // 20 * 20 + 20))):
            cnt = np.full((2, 2), 0.5)
            for idx in rows:
                np.add.at(cnt, (x[idx, :719], x[idx, 1:720]), 1.0)
            probs = cnt / cnt.sum(axis=1, keepdims=True)
            ratios = np.array([[0.82, 0.18], [0.22, 0.78]]) / probs
            r = 0.0
            reference = []
            for j in range(720, 1440):
                r = (1 + r) * ratios[x[i, j - 1], x[i, j]]
                reference.append(r)
            np.testing.assert_allclose(plug[i, variant], reference, rtol=1e-11)


if __name__ == "__main__":
    test_plug_in()
    test_inputs()
    test_rank()
    print("Transition law, exact counts, likelihood, first times, step-up validated.")
