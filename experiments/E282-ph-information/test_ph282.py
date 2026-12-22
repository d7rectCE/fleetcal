"""Technical pilot, distinct from both main seeds."""

import numpy as np
import pytest
from ph282 import CASES, PH, cohort, drift, flag_rank, rank


@pytest.mark.parametrize("kind", range(len(CASES)))
def test_pilot(kind):
    x, a, info = cohort(28200, kind, 32, 1)
    assert info["flags"] == 32 and info["paired_flag_flips"] == 0
    assert info["paired_max_score_gap"] < 1e-10
    for i, y in enumerate(x):
        d = drift.PageHinkley()
        for v in y[-30:]:
            d.update(float(v))
        assert d.drift_detected
        assert a[i, 1] == max(d._sum_increase - d._min_increase, d._max_decrease - d._sum_decrease)
        key = [28200, kind, 1, i // 2]
        if kind == 5:
            key.append(i)
        if kind == 5 or i % 2 == 0:
            rng = np.random.default_rng(key)
        assert tuple(a[i, 2:8]) == flag_rank(y[-30:], PH, 0, a[i, 1], 8, 1999, 8192, rng)
        for j in range(2, 26, 6):
            num, den, proposed, accepted, hits, code = a[i, j : j + 6]
            assert 0 < num <= den <= 2000 and 0 <= hits <= accepted <= proposed <= 8192
            assert (code == 0 and num == hits == 8 and den == accepted) or (
                code in [1, 2] and hits + 1 == num and accepted + 1 == den
            )
    if kind == 5:
        assert np.array_equal(a[:, 2:4], a[:, 28:30])
    if kind == 0:
        assert np.array_equal(a, cohort(28200, kind, 32, 3)[1])


def test_limits():
    for mode in (0, 1, 2):
        assert rank(np.zeros(150), 60.0, mode, np.random.default_rng(28200))[-1] == 3
    assert rank(np.zeros(150), 1e12, 3, np.random.default_rng(28200))[:2] == (1, 2000)
