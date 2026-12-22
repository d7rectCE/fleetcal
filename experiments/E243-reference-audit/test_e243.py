"""Deterministic checks. No archive required."""

import sys
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
from e243_data import outcome
from e243_exact import LEVEL, P, Q, central, direct_g, evaluate, exhaustive, kt, likelihoods, number, sequential
from e243_replay import branch, current_values

from fleetcal.robust_markov import RobustMarkovMonitor


def test_all_short_words():
    assert exhaustive() == {
        "lengths": [2, 8],
        "starting_bits": [0, 1],
        "words": 508,
        "component_normalizations": 98,
        "all_ranks_cdf_checks": 140,
        "null_centers": 4,
        "alternative_split": "floor(n/2)",
    }


def test_context_boundaries_and_missing_slots():
    x = [1] + [0] * 719
    counts, tables, weights, d = likelihoods(x)
    assert counts == [718, 0, 1, 0] and d == 1
    assert tables[0]["?1"] == [1, 0] and tables[2]["????1"] == [1, 0]
    assert tables[3]["0:8"] == [711, 0]
    assert tables[4]["0:0"] == [358, 0] and tables[4]["0:1"] == [360, 0]
    assert tables[5]["1:?"] == [1, 0] and tables[5]["0:?"] == [46, 0] and tables[5]["0:1"] == [1, 0]
    assert weights == sequential(x)


def test_transition_at_865_and_no_extra_first_bit():
    x = [0] * 864 + [1] * 192
    counts, tables, weights, d = likelihoods(x, True)
    assert counts == [863, 1, 0, 191] and tables[0] == {"0:0": [863, 0], "0:1": [0, 1], "1:1": [0, 191]}
    assert d == F(47, 50) ** 863 * F(9, 50) * F(39, 50) ** 191 == central(x, P, Q)
    assert weights == sequential(x, True)
    assert kt(0, 0) == 1 and kt(1, 1) == F(1, 8)


def test_inclusive_transfer_at_certificate_scale():
    for m in (1, 7, 719, 1055, 1439):
        assert direct_g(F(0), m) == 0 and direct_g(F(1), m) == 1
        for k in (0, m // 2, m):
            mass = sum(comb(m, j) for j in range(k, m + 1))
            expected = sum(comb(m, j) * 501**j * 499 ** (m - j) for j in range(k, m + 1))
            assert direct_g(F(mass, 2**m), m) == F(expected, 1000**m)
    assert LEVEL == F(1, 29300)
    assert number(F(1, 10**5000))["upper"] == "1E-5000"


def test_current_and_diagnostic_direct_math():
    for bits in product((0, 1), repeat=5):
        _, _, _, _, _, p0, p = evaluate(bits)
        assert p0 <= p <= 1
        monitor = RobustMarkovMonitor({"a": bits[:2]}, mode="continuous", h="1/500")
        for t, (raw, corrected) in enumerate(current_values(bits[:2], bits[2:]), 1):
            row = monitor.update("a", t, str(t), bits[t + 1])
            assert (row.raw_p_now, row.p_now) == (raw, corrected)


def test_short_delivery_does_not_close_or_force_T():
    evidence, lines = branch([0] * 720, [1, 0, 1], ["a", "b", "c"])
    assert evidence["remaining"] == 717 and not evidence["closed"] and evidence["at_T"] is None
    assert evidence["duplicate_T"] is None and len(lines.splitlines()) == 3


@pytest.mark.parametrize(
    ("growth", "rank", "g", "gate", "current", "stage"),
    [
        (False, True, True, True, False, "no_growth"),
        (True, False, False, True, False, "rank"),
        (True, True, False, True, False, "G"),
        (True, True, True, False, False, "no_flag"),
        (True, True, True, True, True, "also_current"),
        (True, True, True, True, False, "success"),
    ],
)
def test_ordered_obstacles(growth, rank, g, gate, current, stage):
    def arm(count, r, adjusted, flag):
        return {
            "at_T": {
                "errors": count,
                "raw_no_gate": r,
                "raw_with_gate": r and flag,
                "corrected_no_gate": adjusted,
                "gate": flag,
                "would_alert": adjusted and flag,
            }
        }

    row = {
        "calendar": {"available": True},
        "arms": {"current": arm(1, current, current, True), "switched": arm(1 + growth, rank, g, gate)},
    }
    assert outcome(row)["stage"] == stage
    row["calendar"]["available"] = False
    assert outcome(row)["stage"] == "unavailable"
