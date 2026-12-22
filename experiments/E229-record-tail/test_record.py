"""Verify exact record-tail evidence against direct enumeration."""

import math
from fractions import Fraction

import numpy as np
import pytest
from record import Bank


def _oracle(maxima, score, *, mode="rank", u=0, width=None):
    """Direct equations with linear rank counting and explicit bin endpoints."""
    s = Fraction(score)
    u = Fraction(u)
    totals = len(maxima) + 1
    rank = Fraction(1 + sum(Fraction(x) >= s for x in maxima if x != -math.inf), totals)
    excesses = [Fraction(x) - u for x in maxima if x != -math.inf and Fraction(x) > u]
    if mode == "rank" or not excesses or s - u <= max(excesses):
        return rank, rank
    lower = s - u
    if mode == "bins":
        width = Fraction(width)

        def bins(x):
            low, high = x // width, x // width + 1
            return (low - 1, low) if x == low * width else (low, high)

        new_bin = bins(lower)
        old_bins = [bins(x) for x in excesses]
        if any(new_bin[1] <= old_bin[1] for old_bin in old_bins):
            return rank, rank
        lower = new_bin[0] * width
        excesses = [upper * width for _, upper in old_bins]
    k = len(excesses)
    candidate = Fraction(k + 1, totals) / (1 + lower / sum(excesses)) ** k
    return rank, min(rank, candidate)


@pytest.mark.parametrize("mode", ["rank", "point", "bins"])
def test_oracle_and_monotonicity_over_ties_and_bin_edges(mode):
    maxima = [7 / 4, -math.inf, 9 / 4, 17 / 8, 7 / 4, -2, 0, 3 / 2]
    settings = {"mode": mode, "u": 3 / 2, "width": 1 / 4 if mode == "bins" else None}
    bank = Bank(iter(maxima), **settings)
    scores = sorted(
        {Fraction(i, 8) for i in range(-32, 65)}
        | {math.nextafter(v, direction) for v in (1.5, 1.75, 2.0, 2.25, 2.5) for direction in (-math.inf, math.inf)}
    )
    previous = Fraction(1)
    for score in scores:
        expected = _oracle(maxima, score, **settings)
        evidence = bank.evaluate(score)
        assert (evidence.rank, evidence.p) == expected
        assert evidence.extrapolated == (expected[1] < expected[0])
        assert evidence.p <= previous
        previous = evidence.p


def test_only_strict_bin_records_get_extrapolation():
    maxima = [Fraction(9, 8), 3 / 4, -math.inf]
    bank = Bank(maxima, mode="bins", u=1, width=1 / 4)
    for score in (9 / 8, math.nextafter(9 / 8, math.inf), 1.25):
        ev = bank.evaluate(score)
        assert ev.p == ev.rank and not ev.extrapolated
    first_next_bin = bank.evaluate(math.nextafter(1.25, math.inf))
    assert first_next_bin.rank == Fraction(1, 4)
    assert first_next_bin.p == Fraction(1, 4)
    second_next_bin = bank.evaluate(math.nextafter(1.5, math.inf))
    assert second_next_bin.p == Fraction(1, 6)
    assert second_next_bin.extrapolated


def test_point_formula_from_proof_and_raw_rank_for_exact_record_tie():
    maxima = [1] * 10 + [-math.inf] * 50
    bank = Bank(maxima, mode="point")
    assert bank.evaluate(1).rank == bank.evaluate(1).p == Fraction(11, 61)
    evidence = bank.evaluate(9)
    assert evidence.rank == Fraction(1, 61)
    assert evidence.p == Fraction(11, 61) * Fraction(10, 19) ** 10
    assert evidence.as_dict()["p"] == pytest.approx(0.00029412154635095466, rel=1e-14)


@pytest.mark.parametrize("settings", [{"mode": "rank"}, {"mode": "point"}, {"mode": "bins", "width": 0.25}])
def test_complete_flagless_periods_count_toward_rank_denominator(settings):
    bank = Bank([-math.inf, -math.inf, -math.inf], **settings)
    assert bank.size == 3 and bank.k == 0
    assert bank.evaluate(-1000).p == bank.evaluate(1000).p == Fraction(1, 4)
    no_exceedances = Bank([-math.inf, -1, 0], **settings)
    assert no_exceedances.evaluate(42).p == Fraction(1, 4)


@pytest.mark.parametrize(
    "maxima", [[], np.ma.array([1.0, -np.inf], mask=[0, 1]), [np.ma.masked], [np.nan], [np.inf], [True], [None], ["1"]]
)
def test_invalid_or_incomplete_periods_are_rejected(maxima):
    with pytest.raises((TypeError, ValueError)):
        Bank(maxima)


@pytest.mark.parametrize(
    "settings",
    [
        {"mode": "unknown"},
        {"mode": "point", "width": 0.25},
        {"mode": "bins"},
        {"mode": "bins", "width": 0},
        {"mode": "bins", "width": -0.25},
        {"mode": "bins", "width": np.inf},
        {"u": np.nan},
        {"u": True},
    ],
)
def test_invalid_fixed_settings_are_rejected(settings):
    with pytest.raises((TypeError, ValueError)):
        Bank([1], **settings)


@pytest.mark.parametrize("score", [-np.inf, np.inf, np.nan, True, np.bool_(False), None, "1"])
def test_only_finite_scalar_flags_can_be_evaluated(score):
    with pytest.raises((TypeError, ValueError)):
        Bank([1]).evaluate(score)


def test_reported_probability_is_smallest_binary_float_not_below_exact_value():
    rows = (Bank([-1, 0]).evaluate(2), Bank([1] * 4, mode="point").evaluate(1e308))
    for row in rows:
        for field in ("rank", "p"):
            exact = getattr(row, field)
            reported = row.as_dict()[field]
            assert Fraction(reported) >= exact
            assert Fraction(math.nextafter(reported, -math.inf)) < exact
    assert rows[-1].as_dict()["p"] == math.nextafter(0, math.inf)


@pytest.mark.parametrize("settings", [{"mode": "rank"}, {"mode": "point"}, {"mode": "bins", "width": 0.25}])
def test_crossing_binary_search_matches_linear_oracle(settings):
    class ProbeList(list):
        reads = 0

        def __getitem__(self, index):
            self.reads += 1
            return super().__getitem__(index)

    maxima = [1 / 8, 1 / 4, 7 / 8, 1, 1, -math.inf, -math.inf]
    bank = Bank(maxima, **settings)
    scores = [Fraction(i, 16) for i in range(-32, 220)]
    probabilities = [_oracle(maxima, s, **settings)[1] for s in scores]
    for q in (Fraction(1, 10**12), Fraction(1, 2000), Fraction(1, 9), Fraction(1, 8), Fraction(3, 5), Fraction(7, 8)):
        expected = next((i for i, p in enumerate(probabilities) if p <= q), len(scores))
        ordered = ProbeList(scores)
        assert bank.crossing_index(ordered, q) == expected
        assert ordered.reads <= len(scores).bit_length()
        if q >= Fraction(1, len(maxima) + 1):
            assert [p <= q for p in probabilities] == [_oracle(maxima, s)[0] <= q for s in scores]
    assert bank.crossing_index([], Fraction(1, 2000)) == 0


@pytest.mark.parametrize("q", [0, 1, -0.1, 1.1, np.inf, np.nan, True])
def test_crossing_requires_a_proper_probability(q):
    with pytest.raises((TypeError, ValueError)):
        Bank([1]).crossing_index([1, 2], q)
