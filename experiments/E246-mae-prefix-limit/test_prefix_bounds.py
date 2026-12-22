"""Technical tests only. No E245 inputs are opened by the tests."""

from datetime import datetime
from decimal import ROUND_CEILING, ROUND_FLOOR, Context, Decimal, localcontext
from fractions import Fraction as F
from itertools import product
from math import prod

import prefix_bounds as bounds
import pytest
from prefix_bounds import BASE, PREC, QUOTA, TARGET, atom_mass, cover, diagnose, node
from prefix_pilot import pilot
from prefix_record import pinned, save
from reproduce import summarize_mode


def brute(x, total):
    """Enumerate all faces of the cube. Free coordinates share equal expenditure."""
    best = F()
    for free in product([False, True], repeat=len(x)):
        budget = total - sum(val for val, flag in zip(x, free, strict=True) if not flag)
        if not any(free):
            if budget >= 0:
                return F(1)
            continue
        if budget <= 0 or any(flag and not val for val, flag in zip(x, free, strict=True)):
            continue
        rates = [F(budget, sum(free) * val) for val, flag in zip(x, free, strict=True) if flag]
        if max(rates) <= 1:
            best = max(best, prod(rates))
    return best


def test_faces_and_attainment():
    total_count = 0
    for word in product([(0, 0), (1, 1), (-1, 1), (0, 2), (3, 5), (4, 4)], repeat=4):
        x = [z + d for z, d in word]
        total = sum(d for z, d in word)
        m = atom_mass(x, total)
        assert m.value == brute(x, total)
        r = [min(F(1), m.b / y) if m.b and y else F(1) for y in x]
        assert prod(r) == m.value
        # The conditional mean at the first mismatch still includes the match branch.
        for first in range(4):
            assert sum(v * y for v, y in zip(r[: first + 1], x[: first + 1], strict=True)) <= total
        total_count += 1
    assert total_count == 1296


def test_technical_groups():
    groups = pilot()
    assert len(groups) == 3
    assert F(groups["equality_and_exclusion"]["122"]["L"]) == QUOTA
    assert F(groups["negative_term_witness"]["U"]["W_lo"]) >= TARGET


def exp_negative(x):
    """Pure rational Taylor sandwich of exp(-x) for these small arguments."""
    assert 0 <= x < 90
    n = 205
    term = value = F(1)
    for k in range(1, n + 1):
        term *= x / k
        value += term
    tail = term * x / (n + 1) / (1 - x / (n + 2))
    return 1 / (value + tail), 1 / value


def exact_w_bracket(pairs, lam):
    p = prod(1 + lam * z + (lam * d) ** 2 / 3 for z, d in pairs)
    x = sum((lam * d) ** 2 for z, d in pairs) / 3
    lo, hi = exp_negative(x)
    return p * lo, p * hi


@pytest.mark.parametrize("lam", [F(), F(1, 257), F(2, 7), F(2, 3), F(3, 2)])
def test_directed_exp_and_products(lam):
    word = [(-1, 1), (1, 2), (0, 0), (0, 3), (-3, 3)]
    down, up = (Context(prec=PREC, rounding=way) for way in (ROUND_FLOOR, ROUND_CEILING))
    terms = [(z, d * d) for z, d in word if d]
    with localcontext(prec=3):
        lo, hi = node(terms, sum(d2 for _, d2 in terms), lam, down, up)
    a, b = exact_w_bracket(word, lam)
    assert 0 < F(lo) <= a <= b <= F(hi)


def test_pilot_node_and_all_intervals():
    positive = [(1, 1)] * 24 + [(-1, 1)]
    cert = diagnose(positive)["U"]
    lam = F(cert["lambda_per_mw"])
    assert lam == 3 * F(cert["index"], BASE << cert["level"])
    lo, hi = exact_w_bracket(positive, lam)
    assert TARGET <= F(cert["W_lo"]) <= lo <= hi <= F(cert["W_hi"])
    cert = diagnose([(1, 1)] * 11)["U"]
    assert cert["status"] == "covered" and not cert["splits"]
    # Independent bound per endpoint: exp(v*width²/8) times W(node).
    for i in range(BASE + 1):
        lam = F(3 * i, BASE)
        bonus = F(11 * 9, 8 * BASE**2)
        _, w = exact_w_bracket([(1, 1)] * 11, lam)
        lower, _ = exp_negative(bonus)
        assert w / lower <= F(cert["closed_upper"]) < TARGET


def test_outer_rounding_is_independent_of_global_context():
    word = [(1, 1)] * 11 + [(0, 0)]
    cert = diagnose(word)
    with localcontext(prec=2, rounding=ROUND_FLOOR):
        assert diagnose(word) == cert
        assert diagnose([(z * 10**12, d * 10**12) for z, d in word])["U"] == cert["U"]


def test_budget_does_not_authorize_exclusion(monkeypatch):
    # Analytic test stub with a tiny undecidable endpoint at t=1/2.
    def near(terms, v, lam, down, up):
        if lam == F(3, 2):
            return Decimal(1999), Decimal(2000)
        return Decimal(1), Decimal(1)

    monkeypatch.setattr(bounds, "node", near)
    for kwargs in ({"max_nodes": 66}, {"max_level": 1}):
        cert = cover([(1, 1)], 1, 1, **kwargs)
        assert cert["status"] == "unresolved" and len(cert["open"]) == 2
        assert len(cert["splits"]) == (1 if "max_nodes" in kwargs else 2)
        assert cert["nodes"] == BASE + 1 + len(cert["splits"])

    def constant(terms, v, lam, down, up):
        return Decimal(1999), Decimal(1999)

    monkeypatch.setattr(bounds, "node", constant)
    cert = cover([(1, 1)] * 4, 4, 4)
    assert cert["status"] == "covered" and len(cert["splits"]) == BASE
    assert F(cert["closed_upper"]) < TARGET


def test_bad_input():
    for pairs in [[(3, 1)], [(1, -3)], [(False, 1)], [(0, 1.0)]]:
        with pytest.raises(ValueError):
            diagnose(pairs)
    with pytest.raises(ValueError):
        atom_mass([9], 4)


def test_output_integrity_without_archive(tmp_path):
    target = tmp_path / "test.bin"
    pin = save(target, b"cert", False)
    assert pinned(target, pin) == b"cert"
    assert save(target, b"cert", True) == pin
    for readonly in (True, False):
        with pytest.raises(ValueError):
            save(target, b"different", readonly)
    with pytest.raises(ValueError):
        pinned(target, "1234")
    assert target.read_bytes() == b"cert"


@pytest.mark.parametrize(
    "old,issued,growth", [(None, 145, True), (None, 144, True), (336, 145, True), (None, 145, False)]
)
def test_occupation_is_relaxed_only_for_uppers(old, issued, growth):
    stamp = "2024-01-01T00:00:00Z"
    rows = [{"reveal": stamp, "Y": {"published": stamp}}] * 336
    data = {
        "current": {"full": {"flags": {"first": old}}},
        "switched": {"full": {"flags": {"first": issued, "window": 1}}},
    }
    prefixes = [
        {
            "tick": 145,
            "flags": ["ph"],
            "full": True,
            "L_possible": True,
            "U_possible": True,
            "U": {"status": "witness"},
        },
        {"tick": 146, "flags": [], "full": True, "L_possible": True, "U_possible": True, "U": {"status": "witness"}},
        {
            "tick": 147,
            "flags": ["zmax"],
            "full": False,
            "L_possible": True,
            "U_possible": True,
            "U": {"status": "unresolved"},
        },
    ]
    report = summarize_mode(prefixes, data, "flags", growth, rows, datetime.fromisoformat(stamp))
    assert report["eligible"] == 2 and report["U"]["unresolved"] == 1
    assert report["U"]["count"] == 2 and report["U"]["contributes"] == growth
    assert report["registered"]["success"] == (growth and issued == 145 and old is None)
