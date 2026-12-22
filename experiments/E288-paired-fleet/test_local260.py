"""Functional comparisons only; no experiment outputs."""

import numpy as np
from local260 import NAMES, k, local, rule, score, strengths


def test_paired():
    rng = np.random.default_rng(26001)
    x = np.concatenate(
        [
            k.draw(rng.integers(400, size=(100, 1440), dtype=np.uint16), rng.integers(1, 530, 100), law)
            for law in (0, 1, 2, 2)
        ]
    )
    saved = x.copy()
    times, ml, mn = score(x, 0.6, 1.4)
    np.testing.assert_array_equal(x, saved)
    assert tuple(times) == NAMES
    assert all(v.shape == (400,) and v.dtype == np.int16 for v in times.values())
    assert ml.dtype == mn.dtype == np.float64
    off, ticks = k.e.histories(x)
    flags = k.mask(off, ticks)
    for i, path in enumerate(x):
        expected = k.e.reference(path[720:])
        raw = [min(seq, default=721) for seq in expected]
        assert [times[s][i] for s in NAMES[3:9]] == [*raw, min(raw)]
        for d, seq in enumerate(expected):
            lo, hi = off[5 * i + d : 5 * i + d + 2]
            assert tuple(ticks[lo:hi]) == tuple(seq)
    hist = np.array([np.bincount(2 * p[:719] + p[1:720], minlength=4) for p in x])
    bank = np.repeat(hist.reshape(-1, 20, 4).sum(axis=1), 20, axis=0) - hist
    for name, b, f, cut in [
        ("E260", bank, flags, 1.0),
        ("local_only", np.zeros_like(bank), flags, 1.0),
        ("no_flag", bank, np.ones_like(flags), 1.0),
        ("local_match", np.zeros_like(bank), flags, 0.6),
        ("noflag_match", bank, np.ones_like(flags), 1.4),
    ]:
        param = rule.PARAM.copy()
        param[0, 3] *= cut
        ref = k.select(x, f, b, rule.WEIGHTS, param, rule.LOG)[:, 0, 0]
        np.testing.assert_array_equal(times[name], np.where(ref, ref, 721))
    assert (times["E260"][200:] < 721).any()
    for m, key, threshold in [
        (ml, "local_match", 0.6),
        (mn, "noflag_match", 1.4),
        (ml, "local_only", 1.0),
        (mn, "no_flag", 1.0),
    ]:
        np.testing.assert_array_equal(m >= threshold, times[key] < 721)
    base = local(x)
    assert tuple(base) == NAMES[:9]
    for key in base:
        np.testing.assert_array_equal(base[key], times[key])
    np.testing.assert_array_equal(strengths(x), (ml, mn))
    tied = local(x, ml.max(), mn.max())
    for peak, key in [(ml, "local_match"), (mn, "noflag_match")]:
        np.testing.assert_array_equal(tied[key] < 721, peak == peak.max())


if __name__ == "__main__":
    test_paired()
    print("OK: 4 parks, all detector ticks and five stopping rules")
