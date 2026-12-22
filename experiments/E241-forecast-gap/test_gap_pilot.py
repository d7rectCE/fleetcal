"""Synthetic-only tests. No archive or network required."""

from fractions import Fraction as F

import pytest
from acquire import parse
from gap_grid import DAYS, HALF, anchor, grid, requests, utc
from gap_path import as_input, exact_text, firsts, hit, replay
from pilot import synthetic


def test_calendar():
    urls = list(requests())
    assert len(urls) == len({r["url"] for r in urls}) == 272
    for d in DAYS:
        assert anchor(d).hour == (0 if d.month == 2 else 23)
        assert len([r for r in urls if r["episode"] == str(d)]) == (33 if d.month == 2 else 35)
    with pytest.raises(ValueError):
        parse(urls[0], b'{"error":"unavailable"}')


def test_conflict_stops_at_first_hole():
    d, recs = synthetic(2)
    rows, cov = grid(d, recs)
    assert cov["prefix"] == 204 and cov["valid"] == 718 and cov["through_T"] == 204
    assert rows[210]["errors"] == ["N_ambiguous"]
    assert rows[204]["reveal"] is None and rows[205]["reveal"] is None
    assert rows[50]["Y"]["published"] == rows[52]["Y"]["published"]
    assert utc(rows[51]["Y"]["published"]) == utc(rows[50]["Y"]["published"]) - HALF
    assert cov["delayed"] == 2


def test_invalid_first_fact_is_not_replaced():
    day, recs = synthetic(0)
    y = next(r for r in recs if r["dataset"] == "INDO")
    copy = {**y, "publishTime": "2022-02-12T00:31Z"}
    y["demand"] = 0
    rows, cov = grid(day, recs + [copy])
    assert cov["prefix"] == 0 and rows[0]["errors"] == ["actual_invalid_demand"]
    assert replay([], "current", "B", [])["first"]["gap"]["flags"] is None


def test_exact_tail_and_binary_gate():
    assert hit(exact_text(F(1, 2000)))
    assert not hit(exact_text(F(1, 2000) + F(1, 10**70)))
    assert hit(exact_text(F(1, 10**6000)))
    assert F(as_input("3/8")) == F(3, 8)
    log = [
        {"tick": 1, "flags": [], "p_binary": "1/2000"},
        {"tick": 2, "flags": ["ph"], "p_binary": "1"},
        {"tick": 3, "flags": ["cusum"], "p_binary": "1/2500"},
    ]
    first = firsts(log, "binary")
    assert first["standalone"] == 1 and first["flags"] == first["cusum"] == 3 and first["ph"] is None
