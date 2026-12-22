"""Deterministic edge cases. No archives are needed here."""

from decimal import Decimal
from fractions import Fraction as F

import numpy as np
from field_checks import tiny
from field_monitor import RULES, H, compact, first_decisions
from losses import STEPS, before_after, decomposition, direct, table
from windows import cause, coverage, explain, hit, signals


def test_tiny():
    assert tiny()["prefixes"] == 432


def test_threshold_and_display():
    for value in (F(1), F(1, 2000), F(1, 3), F(1, 10**600 + 1), F(1, 2000) - F(1, 10**50)):
        assert F(Decimal(compact(value))) >= value > 0
    assert F(compact(F(1, 2000))) == F(1, 2000)


def test_future_dates_are_not_dropped():
    r = [0, 0, 1]
    ctl = [1]
    g, a, f, m = direct(r, ctl, 5)
    assert g >= a >= f >= m and m != direct(r, ctl, 1)[-1]
    x = np.array([*r, *ctl, 1, 1, 1, 1])
    y = np.array([*r, *ctl, 0, 0, 0, 0])
    assert decomposition(table(x), 3, 5, 1) == decomposition(table(y), 3, 5, 1)


def test_windows():
    cases = [
        (1, 300, 1500, "none", 0),
        (701, 1000, 1500, "partial", 173),
        (720, 750, 1500, "full", 30),
        (1420, 2000, 1500, "partial", 20),
        (1440, 1500, 1500, "none", 0),
        (1439, 2000, 2160, "full", 192),
    ]
    for a, b, n, state, count in cases:
        row, idx = coverage(a, b, n)
        assert row["coverage"] == state and len(idx) == row["eligible_ticks"] == count
    assert coverage(864, 1056, 1056)[0]["planned_exclusions"] == []
    assert coverage(863, 1054, 1100)[0]["planned_exclusions"] == ["short_past", "next_marker"]
    assert coverage(864, 1000, 1000)[0]["planned_exclusions"] == ["short_future"]


def test_synchronous_flag_and_planned_union():
    f = [[] for _ in range(336)]
    f[143] = ["adwin"]
    f[144] = ["ph", "zmax"]
    f[335] = ["cusum"]
    continuous = first_decisions([2, 145, 336], f, False)
    assert continuous == {"standalone": 2, "or": 145, "adwin": None, "ph": 145, "zmax": 145, "cusum": 336, "ddm": None}
    fixed = first_decisions([336], f, True)
    assert fixed["adwin"] is None and all(fixed[k] == 336 for k in ("or", "ph", "cusum", "zmax"))
    assert not any(first_decisions([], f, True).values())


def test_rollover_and_spent_slot():
    def block(b, points):
        return {
            "start": b,
            "crossings": points,
            "flags": [[t, b + t - 1, ["ph"], "0.0005"] for t in points],
            "alerts": {k: points[0] if k in ("or", "ph", "standalone") else None for k in RULES},
            "raw_first": {k: points[0] if k in ("or", "ph") else None for k in RULES[1:]},
        }

    blocks = [block(H, [4, 720]), block(2 * H, [1, 3])]
    series = signals(blocks)
    for end, expected in [(1440, "spent"), (1442, "hit")]:
        row, idx = coverage(1439, end, 2160)
        row["likelihood"] = {"max": {s: {"crossed": True} for s in STEPS}}
        for group, data in series.items():
            row[group] = {k: hit(v, 1439, end, np.arange(2160) * 0.1) for k, v in data.items()}
        reasons = explain(row, idx, blocks)
        assert reasons["or"]["cause"] == expected
        assert reasons["ddm"]["cause"] == "no_flag"
        if end > 1440:
            assert row["alerts"]["or"]["lag"] == 1 and reasons["or"]["coincidences"] == 2
    assert cause(None, True, [], None) == "different_tick"
    assert hit([1439, 1441], 1439, 1442, None) == {"index": 1439, "lag": 0, "seconds": None, "count": 2}


def test_reference_and_first_edge():
    a = before_after(np.r_[np.zeros(864, int), np.ones(192, int)], 864)
    assert a["before"]["11"] is None and a["after"]["01"] == a["after"]["11"] == 1
    assert a["after"]["transitions"] == [0, 1, 0, 191] and a["plus_030"]
