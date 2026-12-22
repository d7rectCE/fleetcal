"""Synthetic-only tests of E242. No saved observations used here."""

from datetime import UTC, datetime, timedelta
from fractions import Fraction as F
from itertools import product
from math import factorial

import pytest
from mae_exact import (
    INVERSE_Q,
    SCALE,
    Prefix,
    crossing,
    envelope,
    exp_bound,
    exponent,
    fixed,
    probability_squared,
    smaller,
    taylor,
    upper_p,
)
from reproduce import old_crossing, paired, timing
from technical import direct, direct_p2, near_log, pilot_checks, prefix, synthetic


@pytest.mark.parametrize("x", [F(0), F(1, 1000), F(1, 2), F(7), F(759, 100), F(761, 100), F(8), F(360)])
def test_exp_rational_certificates(x):
    ok, n = exp_bound(x)
    if n == -1:
        assert x >= 8 and direct(F(8), 48) > 2000
    elif ok:
        assert direct(x, n) >= 2000
    else:
        assert x < n + 2
        assert direct(x, n) + x ** (n + 1) / factorial(n + 1) / (1 - x / (n + 2)) < 2000
    assert F(*taylor(x, 48)) == direct(x, 48)


def test_close_to_log():
    result = near_log()
    assert min(result["orders"]) > 90 and F(result["lower"]) < F(result["upper"])
    assert exponent(-1, 15) == exponent(0, 0) == 0
    assert exponent(F(133, 7), F(15, 3)) == F(361, 10)
    with pytest.raises(ValueError):
        exp_bound(F(-1))


def test_short_paths():
    triples = [(1, 1, 1), (3, 0, 1), (4, 1, 4), (1, 4, 4)]
    for path in product(triples, repeat=4):
        state = Prefix()
        z = v = 0
        unit = None
        for a, b, y in path:
            state.add(F(a), F(b), F(y))
            unit = unit or abs(a - b)
            z += abs(a - y) - abs(b - y)
            v += (a - b) ** 2
            exact = direct_p2(F(z, unit), F(v, unit**2)) if unit else 1
            pair = state.fixed()
            assert F(*pair) == exact
            assert crossing(pair) == (exact <= F(1, INVERSE_Q**2))
            assert 1 / exact <= direct(2 * exponent(z, v), 96)
            assert not crossing(pair) or exp_bound(exponent(z, v))[0]


def test_probability_and_grid():
    for n in (1, 9, 10**24):
        pair = n * n, SCALE * SCALE
        assert F(upper_p(pair)) == F(n, SCALE)
    assert crossing((1, 2000**2)) and not crossing((1, 2000**2 - 1))
    assert old_crossing("1/2000") and not old_crossing("1/1999")
    assert smaller((1, 2000**2), (1, 2000**2 - 1))
    assert F(upper_p(probability_squared(720, 720))) == F(1, SCALE)
    assert probability_squared(F(-10), F(1)) == (1, 1)


def test_pilot():
    p = pilot_checks()
    assert p["constant_steps"] == {"1": 34, "1/2": 90, "1/4": 293}
    assert p["b60_b61"] == [False, True] and F(p["power_lower_rational"]) > F(8035, 10000)


def test_first_release_distinct_from_window_crossing():
    inputs = prefix(synthetic(3))
    log = envelope(inputs)
    _, _, first = fixed(inputs, log)
    assert first == {"flags": 40, "standalone": 34} and len(log) == 175
    assert log[150]["crossing"] and log[150]["flags"] and not log[150]["issued"]
    a = datetime(2026, 1, 1, tzinfo=UTC)
    for t, r in enumerate(log, 1):
        r["published"] = (a + timedelta(minutes=30 * (t - 144))).isoformat()
        r["reveal"] = (a + timedelta(minutes=30 * (t - 144), seconds=3)).isoformat()
    first_time = timing(first["flags"], log, a)
    assert first_time["status"] == "early" and first_time["offset_from_tick_145"] == -105
    none = timing(None, log, a)
    current = {"first": none, "E241_first": none}
    switched = {"first": first_time, "E241_first": none, "possible_ticks": 9, "crossings": 2}
    result = paired(
        {"current": {"modes": {"flags": current}}, "switched": {"modes": {"flags": switched}}}, "flags", True
    )
    assert result["upper"] and result["lost_to_early"] and not result["success"]
