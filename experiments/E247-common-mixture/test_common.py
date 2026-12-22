"""Offline proof tests. No E245/E246 journals or tuning."""

from copy import deepcopy
from fractions import Fraction as F
from math import prod

import pytest
from certificate import ONE, THRESHOLD, UNIT, classify, curve, exp_pos, first_hit, integral, measure, negative, positive
from trial import technical


def series(x):
    power = total = F(1)
    for k in range(1, 151):
        power *= x / k
        total += power
    return total, total + power * x / 151 / (1 - x / 152)


@pytest.mark.parametrize("x", [F(0), F(1, 10000), F(1, 3), F(7, 5), F(12)])
def test_integer_bracket(x):
    lo, hi = exp_pos(x)
    a, b = series(x)
    assert 0 < F(lo, ONE) <= a <= b <= F(hi, ONE)


def test_pilot():
    r = technical()
    assert len(r) == 3 and r["blocked"]["first"] == 144
    assert r["incompatible"]["checked"]["upper_units"] < THRESHOLD


def test_scale_signs():
    terms = [(0, 0), (-2, 3), (4, 5), (1, 3)]
    p = curve(terms, "first_gap")
    q = curve(terms[1:], "one_MW")
    assert p.scale == 3 and q.scale == 1 and p.tail == 3 * q.tail
    for x in (F(0), F(1, 9), F(1, 5), F(2, 3)):
        low, high = p.at(3 * x)
        assert q.at(x) == (low, high)
        a, b = series(43 * x * x / 3)
        poly = prod(1 + z * x + (g * x) ** 2 / 3 for z, g in terms)
        assert F(low, UNIT) <= poly / b <= poly / a <= F(high, UNIT)
    assert q.at(F(100000)) == (0, UNIT)
    assert curve([(0, 0)], "first_gap").at(F(10)) == (UNIT, UNIT)


def test_inclusive_and_unresolved():
    assert not classify(THRESHOLD - 2, THRESHOLD - 1)
    assert classify(THRESHOLD, THRESHOLD)
    with pytest.raises(ArithmeticError):
        classify(THRESHOLD - 1, THRESHOLD)


@pytest.mark.parametrize("bad", [{}, {"0": "9/10"}, {"-1": "1"}, {"0": "2", "1": "-1"}, {"1": 1.0}, {"0": "2/2"}])
def test_bad_measures(bad):
    with pytest.raises(ValueError):
        measure(bad)


def test_slots_and_current_or():
    p = curve([(1, 1)] * 20, "first_gap")
    z = curve([(0, 0)], "first_gap")
    atoms = {"0": "1/10", "1": "9/10"}
    assert integral(p, measure(atoms))[0] > THRESHOLD
    assert first_hit({120: z, 145: z, 337: p}, measure(atoms))[0] == 337
    targets = {"x": {145: p}}
    for arm in (
        {"current": {336: p}, "switched": {145: p}},
        {"current": {}, "switched": {144: p, 145: p}},
        {"current": {}, "switched": {145: z}},
    ):
        with pytest.raises(ValueError):
            positive({"x": arm}, targets, atoms)
    assert positive({"x": {"current": {336: z}, "switched": {145: p}}}, targets, atoms)["x"]["both_conditions"]


def test_negative_rejects_tampering():
    proof = technical()["incompatible"]["proof"]
    targets = {d: {160: curve([(0, 1)] + [(s, s)] * 15, "first_gap")} for d, s in (("x", 1), ("y", 30))}
    negative(targets, proof)
    for edit in ("missing", "tail", "weight", "upper", "overlap", "equality"):
        p = deepcopy(proof)
        if edit == "missing":
            p["cells"].pop()
        elif edit == "tail":
            p["cutoff"] = "1"
        elif edit == "weight":
            p["date_weights"]["x"] = "2/3"
        elif edit == "upper":
            p["cells"][0][2] = 0
        elif edit == "equality":
            p["cells"][0][2] = THRESHOLD
        else:
            p["cells"].insert(0, p["cells"][0])
        with pytest.raises(ValueError):
            negative(targets, p)
