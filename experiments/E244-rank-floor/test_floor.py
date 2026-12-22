"""Exact unit and exhaustive tests, independent of the field archive."""

import sys
from fractions import Fraction as F
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from limits import FAMILIES, aggregate, bound
from pilot import pilot
from rank_floor import (
    Point,
    affine_tail,
    corrected,
    describe,
    direction,
    distance,
    fourth,
    maximum_k,
    minima,
    reference,
    support,
    sweep,
)


def test_all_words_and_all_splits():
    result = pilot(lambda: None)
    assert result["exhaustive"]["word_cut_cases"] == 3076
    assert result["exhaustive"]["bidirectional_roots"] > 0
    assert result["exhaustive"]["identically_zero_off_slice"] > 0
    assert [r["numerators"] for r in result["technical"]] == [
        {"atom": 1, "convex": 1, "up": 1},
        {"atom": 54, "convex": 92, "up": 169},
        {"atom": 54, "convex": 92, "up": 128},
    ]


def test_simultaneous_entry_exit_and_constants():
    lines = [(0, 0, 17), (0, 1, 1), (0, -1, 100), (2, -2, 10), (-1, 1, 3), (-5, 5, 4), (1, -1, 2)]
    trace = []
    (minimum, a), stats = sweep(lines, trace=trace)
    assert stats == {"distinct_roots": 1, "bidirectional_roots": 1, "open_pieces": 2}
    assert [w for _, w, _ in trace] == [25, 37, 30]
    assert minimum == 25 and a < 1
    assert sweep([(0, 0, 8)], 0, 1)[0] == (8, F(1, 2))


def test_distinct_roots_below_float_resolution():
    n = 10**30
    (value, a), stats = sweep([(-n, n, 5), (n, -n - 1, 4), (0, 0, 1)])
    assert value == 1 and 1 < a < F(n + 1, n)
    assert stats["distinct_roots"] == 2


@pytest.mark.parametrize("a", [F(-17, 3), F(0), F(1, 4), F(1), F(8, 3)])
def test_strict_witness_when_opposite_slice_ties(a):
    dist = distance(a)
    c = dist + F(1, 2 * a.denominator)
    u, v, w, s = direction(a, c)
    assert min(u, v, w, s) > 0 and u + s == 1
    assert (u + (v - w) / 2, (v + w) / 2) == (a, c)
    with pytest.raises(ValueError):
        direction(a, dist)
    o = Point(3, 2, 1)
    weights = {o: 4, Point(4, 2, 0): 9, Point(2, 3, 0): 11, Point(5, 2, 1): 1, Point(1, 1, 1): 12}
    assert affine_tail(weights, o, a, 1, -c) == affine_tail(weights, o, a, 1, -dist)


@pytest.mark.parametrize("text", ["0010", "0100"])
def test_full_denominator_instead_of_slice(text):
    bits = tuple(map(int, text))
    counts, o = describe(bits, 1)
    w, m = support(0, 0, counts, 1)
    assert m == 2 and sum(n for x, n in w.items() if x.b == o.b) == 1
    assert set(minima(w, o, 1)[0].values()) == {1}


@pytest.mark.parametrize("bit", [0, 1])
def test_one_missing_state(bit):
    table, o = describe((bit,) * 1056, 192)
    w, size = support(bit, bit, table, 192)
    assert size == 1 and w == {o: 1} and reference(w, o, bit, 192) == (1, 1)
    assert set(minima(w, o, 192)[0].values()) == {1}


def test_extreme_cap_and_inclusive_quota():
    assert maximum_k(F(1, 20 * 10**90)) == 10**90
    assert maximum_k(F(1, 2000)) == 100 and maximum_k(F(1, 1999)) == 99
    assert fourth([999, 200, 101]) == 0 and fourth([1, 100, 101, 100, 101]) == 100
    assert corrected(F(0)) == 0 and corrected(F(1)) == 1
    assert bound(1, 2000)["raw"]["at_100"] and not bound(1, 2000)["G"]["at_100"]


def test_no_subtraction_or_inclusion_of_nongrowth_pairs():
    fixtures = []
    for i in range(8):
        item = bound(1, 1000000 if i != 3 else 20)
        fixtures.append(
            {
                "growth": i < 4,
                "switched": {"bounds": dict.fromkeys(FAMILIES, item)},
                "current": {"bounds": dict.fromkeys(FAMILIES, item)},
            }
        )
    result = aggregate(fixtures, "switched")["atom"]
    assert result["raw"] == {"U": 3, "K_upper": 1, "excluded_at_100": True, "all_8_at_100": 7}
    assert result["G"]["U"] == 3 and result["G"]["K_upper"] == 0
