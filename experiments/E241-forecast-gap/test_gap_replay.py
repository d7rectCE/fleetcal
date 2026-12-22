"""Synthetic, independent checks of paired acceptance and calendar accounting."""

from copy import deepcopy
from datetime import timedelta

from gap_grid import T, anchor, grid, iso
from gap_summary import aggregate, compare, outcome, paired, timing
from pilot import synthetic
from reproduce import evaluate


def test_technical_primary_and_split():
    day, records = synthetic(0)
    rows, cov = grid(day, records)
    cases, log = evaluate(day, rows, cov, None, False)
    for name in ("new_B", "new_N"):
        case = cases[name]
        assert case["conditions"]["direction"]
        assert case["scores"]["gap"]["standalone"]["success"]
        assert case["arms"]["switched"]["gap"]["first"]["standalone"]["tick"] == 157
        assert case["arms"]["switched"]["windows"]["post"]["different_values"] == 192
        assert case["arms"]["current"]["windows"]["pre"]["different_values"] == 0
        assert compare(rows, cov, log["runs"][name], name[-1]) == {k: case[k] for k in ("arms", "scores", "conditions")}
    c = cases["new_B"]
    arms = deepcopy(c["arms"])
    arms["switched"]["gap"]["first"]["flags"] = {"tick": 120, "status": "early"}
    assert paired(arms, "gap", "flags", c["conditions"])["reason"] == "early"
    arms["switched"]["gap"]["first"]["flags"] = {"tick": None, "status": "none"}
    arms["switched"]["windows"]["post"]["gap"]["flagged_crossings"] = 0
    assert paired(arms, "gap", "flags", c["conditions"])["reason"] == "no_current_flag"


def test_incomplete_and_exact_deadline():
    day, records = synthetic(2)
    rows, cov = grid(day, records)
    cases, _ = evaluate(day, rows, cov, None, False)
    assert cases["new_N"]["conditions"] is None
    data = aggregate([cases["new_B"]] * 8)
    assert data["available"] == 0 and data["scores"]["gap"]["flags"]["losses"] == {"incomplete": 8}
    a = anchor(day)
    rows[T - 1]["reveal"] = iso(a + timedelta(hours=96))
    assert timing(T, rows, a)["calendar_timely"]
    rows[T - 1]["reveal"] = iso(a + timedelta(hours=96, seconds=1))
    assert not timing(T, rows, a)["calendar_timely"]
    assert outcome(5, 5) == "insufficient_coverage"
    assert outcome(6, 4) == "met" and outcome(8, 3) == "not_met"
