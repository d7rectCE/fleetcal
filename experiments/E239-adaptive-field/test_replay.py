"""E239 deterministic preflight. No field data."""

from fractions import Fraction as F

import numpy as np
from adaptive_replay import DETECTORS, RULES, H, continuous, cut_result, mask
from field_pairs import by_sign, direction, explain, paired, pairs
from pilot_cases import small
from windows import coverage, hit, signals


def test_small_shifts():
    proof = small()
    assert proof["ranks"] == 1248 and proof["ties"] > 0 and proof["positive_fee"] > 0


def test_both_pure_step_signs_and_cuts():
    for x in (0, 1):
        values = (x,) * 864 + (1 - x,) * 192
        flags = [[] for _ in range(336)]
        flags[143] = ["adwin"]
        flags[144] = ["ph", "zmax"]
        flags[335] = ["cusum"]
        for c in (144, 145, 146):
            v = cut_result(values, H, c, flags)
            assert v["B"] and v["D_star"] == (c == 145) and v["r"] == "1"
            assert v["p_fixed"] == ("1/2081" if c == 145 else "1")
            assert bool(v["alerts"]["or"]) == (c == 145)
            assert ("adwin" in v["active_flags"]) == (c == 144)
            assert ("ph" in v["active_flags"]) == (c <= 145) and "cusum" in v["active_flags"]


def test_price_and_never_issuing_on_raw_rank():
    c = cut_result((0, 0, 0, 0, 0, 1, 0), 4, 1, [[]] * 3)
    assert c["B"] and not c["D_star"] and F(c["r"]) == F(4, 5) and F(c["p_fixed"]) == F(21, 25)
    assert not any(c["alerts"].values())


def test_all_policies_empty_flags():
    b = continuous(np.zeros(720, int), np.zeros(720, int), 720, audit=RULES)
    assert not b["flags"] and not any(b["alerts"].values())


def test_slots_and_priority():
    def block(b, ticks, points):
        flags = [["ph", "zmax"] if i in points else [] for i in range(1, 721)]
        return {
            "start": b,
            "crossings": ticks,
            "alerts": mask(ticks, flags),
            "flags": [[t, b + t - 1, flags[t - 1], "1"] for t in points],
            "raw_first": {k: min(points) if k in ("or", "ph", "zmax") and points else None for k in ("or", *DETECTORS)},
        }

    for ticks, pts, reason in [
        ([1], [720], "no_crossing"),
        ([720], [1], "no_flag"),
        ([719], [720], "different_tick"),
        ([1, 720], [1, 720], "spent"),
        ([720], [1, 720], "hit"),
    ]:
        blocks = [block(720, ticks, pts), block(1440, [1], [1])]
        for a, end, want in [(1438, 1440, reason), (1438, 1441, "hit"), (5, 190, "unavailable")]:
            row, idx = coverage(a, end, 2160)
            for group, vals in signals(blocks).items():
                row[group] = {name: hit(v, a, end, None) for name, v in vals.items()}
            out = explain(row, idx, blocks)
            assert out["or"]["reason"] == want
            if end == 1441 and reason == "hit":
                assert row["alerts"]["or"]["count"] == 2 and row["alerts"]["or"]["lag"] == 1


def test_direction_and_pair_accounting():
    rows = [
        {"direction": direction({"before": {"errors": a}, "after": {"errors": b}})}
        for a, b in [(0, 58), (0, 57), (864, 0), (9, 2)]
    ]
    assert by_sign(rows) == {"rise_030": 1, "rise_small": 1, "fall": 1, "equal": 1, "rise_total": 2}
    assert pairs(paired(a, b) for a, b in ((1, 1), (1, 0), (0, 1), (0, 0))) == {
        "both": 1,
        "gained": 1,
        "lost": 1,
        "neither": 1,
    }
