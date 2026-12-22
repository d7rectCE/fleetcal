"""Tests against independent path reconstruction, including table vetoes."""

import numpy as np
import pytest
from calibration import FACTOR, X, Y, index, matrix, ranks
from kernel import batches, histories, select
from locked import LOG, PARAM, WEIGHTS, direct

from fleetcal.small_deadline import SmallDeadlineMonitor


def setup():
    seed = 26001
    data = next(batches(seed, 2, 100))
    x, _, bank, flags = data
    u = np.random.default_rng([seed, 2, 2]).integers(400, size=(100, 19, 720), dtype=np.uint16)
    assert np.array_equal(bank, histories(u, 2))
    refs = np.zeros(u.shape, int)
    refs[:, :, 0] = u[:, :, 0] < 60
    for j in range(1, 720):
        refs[:, :, j] = u[:, :, j] < 24 + 240 * refs[:, :, j - 1]
    rec = select(x, flags, bank, WEIGHTS, PARAM, LOG)[:, 0]
    return data, refs, rec


def test_mass_and_ranks():
    data, _, rec = setup()
    direct(data, rec)
    mat = matrix(rec)
    rank = ranks(mat, 100)
    assert np.all(np.diff(rank) <= 0)
    for u, v in ((0.058, 0.63), (0.061, 0.664), (0.082, 0.55), (0.001, 0.9), (0.25, 0.68)):
        ww = rec[:, 2] * np.exp(rec[:, 3:] @ np.log([(1 - u) / 0.94, u / 0.06, (1 - v) / 0.34, v / 0.66]))
        for k in range(len(rank)):
            assert ww[index(rec) >= k].sum() <= mat[k, 0].max() * FACTOR + 1e-10
    a, b = 140, 120
    ww = rec[:, 2] * np.exp(rec[:, 3:] @ np.log([(1 - X[a]) / 0.94, X[a] / 0.06, (1 - Y[b]) / 0.34, Y[b] / 0.66]))
    np.testing.assert_allclose(mat[0, :, a, b], [ww.sum(), ww @ ww], rtol=1e-10)
    assert np.all(ww <= 0.080000001)


@pytest.mark.parametrize("cut", [0.0009, 0.00045])
def test_api(cut):
    (x, _, _, flags), refs, out = setup()
    groups = [[str(20 * j + k) for k in range(20)] for j in range(5)]
    cal = {"n": 800000, "seed": 8, "design": "E260", "tail": [float(cut / (1 + i / 16)) for i in range(16)]}
    source = {}
    for j, group in enumerate(groups):
        source.update(zip(group, [x[j, :720], *refs[j]], strict=True))

    def build(table):
        return SmallDeadlineMonitor(source, groups, table)

    with pytest.raises(ValueError):
        build(dict(cal, seed=26021))
    with pytest.raises(ValueError):
        build(dict(cal, tail=cal["tail"][::-1]))
    monitor = build(cal)
    for j, group in enumerate(groups):
        name = group[0]
        with pytest.raises(ValueError):
            monitor.update(name, 1, 2)
        with pytest.raises(ValueError):
            monitor.update(name, 2, 1)
        decisions = [monitor.update(name, t, int(bit)) for t, bit in enumerate(x[j, 720:], 1)]
        assert np.array_equal([bool(z.flags) for z in decisions], flags[j])
        first = int(out[j, 0])
        assert [z.tick for z in decisions if z.candidate] == ([first] if first else [])
        if first:
            p = cal["tail"][index(out)[j]]
            assert all(z.p == 1 for z in decisions[: first - 1])
            assert all(z.p == p for z in decisions[first - 1 :])
            assert decisions[first - 1].strength == pytest.approx(out[j, 1], rel=1e-9)
            assert [z.tick for z in decisions if z.alert] == ([first] if p <= 0.0005 else [])
        else:
            assert all(not z.alert for z in decisions)
