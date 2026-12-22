"""Deterministic preflight tests, independent of all pilot and full seeds."""

import math

import numpy as np
from engine import (
    GRID,
    LOGS,
    _generate,
    check_reference,
    components,
    first_term,
    histories,
    validate,
)
from pilot import cp


def test_generation_change_and_reference_boundary():
    u = np.full((2, 1440), 199, dtype=np.int64)
    u[:, 0] = (29, 30)
    u[:, 719] = 0
    u[:, 720] = 130
    u[:, 721] = 132
    u[:, 863] = 12
    u[:, 864] = 35
    u[:, 865] = 155
    u[:, 866] = 156
    a, b, d = (_generate(u, law) for law in range(3))
    assert tuple(a[:, 0]) == (1, 0)
    assert np.all(a[:, 720] == 1) and np.all(a[:, 721] == 0) and np.all(b[:, 721] == 1)
    assert np.all(d[:, :864] == a[:, :864]) and np.all(a[:, 864] == 0)
    assert tuple(d[0, 863:867]) == (0, 1, 1, 0)
    assert b[0, 863] == 1


def test_chart_equivalence_and_threshold_resets():
    motifs = (
        (0,),
        (1,),
        (0, 1),
        (1, 1, 1, 0, 0, 0, 0, 0, 0, 0),
        (0,) * 31 + (1,) + (0,) * 32 + (1,),
        (0,) * 96 + (1,) * 9,
        (1,) * 40 + (0,) * 60 + (1,) * 80,
        tuple(int(i * i % 47 < 8) for i in range(47)),
    )
    x = np.array([[0] * 720 + list((p * 720)[:720]) for p in motifs], dtype=np.uint8)
    off, t = histories(x)
    check_reference(x, off, t, len(x))
    assert tuple(t[off[21] : off[22]][:2]) == (32, 65)
    assert t[off[27]] == 105
    values = components(x, off, t, LOGS, True)
    validate(
        dict(
            bits=np.packbits(x, axis=1),
            offsets=off,
            tick=t,
            **dict(zip(("ordinal", "early", "count", "quota", "log_lr", "max_log"), values, strict=True)),
        )
    )


def test_deadlines_empty_flags_and_early_budget():
    x = np.zeros((1, 1440), dtype=np.uint8)
    offsets = np.array([0, 5, 5, 5, 5, 5], np.uint32)
    ticks = np.array([144, 145, 336, 337, 720], np.uint16)
    k, early, count, q, lr, mx = components(x, offsets, ticks, LOGS, True)
    assert list(k) == [1, 2, 3, 4, 5] and early[0, 0] == 1
    assert tuple(count[0, 0]) == (2, 4)
    np.testing.assert_allclose(q[0, 0], [1 / 2 - 1 / 4, 1 / 2 - 1 / 6], atol=1e-14)
    assert abs(lr[0, 1] - 863 * math.log(188 / 185)) < 1e-10
    assert abs(lr[1, 1] - 863 * math.log(188 / 185) - math.log(164 / 185)) < 1e-10
    assert abs(lr[1, 0] - math.log(164 / 188)) < 1e-12
    assert mx[0, 0, 0, 0] == lr[1, 0]
    for c in GRID:
        assert first_term(mx[0, 1, 0, 0], c) == 0
        assert first_term(1e6, c) == 1
    assert first_term(-1e6, 10) == 0 and first_term(math.log(10), 10) == 0
    assert cp(0, 2)[0] == 0 and cp(2, 2)[1] == 1
