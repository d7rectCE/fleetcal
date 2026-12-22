"""Boundary checks for E240 before the archive is acquired."""

from datetime import timedelta
from decimal import Decimal
from fractions import Fraction as F

import pytest
from download import elapsed_retry, parse
from policies import accepts, episode, status
from preflight import history
from schedule import CALENDAR, DAY, END, HALF, A, N, first, geometry, iso, join, miss, number, offset, requests_for, utc


def test_civil_calendar():
    urls = []
    for d in CALENDAR:
        start = first(d)
        delta = offset(d)
        a = start + A * HALF
        assert (a + delta).date() == d and (a + delta).hour == 0
        assert a + 192 * HALF == start + END * HALF
        assert geometry(a, delta) == (str(d), 1, a - HALF, utc(f"{d - DAY}T13:00Z"))
        assert geometry(a - HALF, delta)[:2] == (str(d - DAY), 48)
        assert d.month == 12 or d.weekday() == 0 and (d + 7 * DAY).month == 9
        urls.extend(q["url"] for q in requests_for(d))
    assert len(set(urls)) == len(urls) == 512


def test_exact_and_valid():
    assert not miss(F(98), 100) and not miss(102, 100)
    assert miss(number(Decimal("102.00000000000000001")), 100)
    assert miss(F(97), 100)
    for value in (True, False, "1", None, Decimal("NaN"), Decimal("Infinity")):
        assert number(value) is None
    with pytest.raises(ValueError):
        utc("2025-01-01T10:00")


def test_first_fact_never_repaired():
    day, rows = history(0)
    fact = next(r for r in rows if r["dataset"] == "INDO")
    rows.append({**fact, "publishTime": iso(utc(fact["publishTime"]) + HALF)})
    fact["demand"] = 0
    grid, coverage = join(day, rows)
    assert coverage["prefix"] == 0 and coverage["valid_total"] == N - 1
    assert grid[0]["errors"] == ["actual_invalid_demand"]
    assert grid[1]["available"] is None
    check = episode(grid, coverage)
    assert check["primary"]["switched"] is None and not check["primary"]["success"]
    assert check["arms"]["switched"]["missing_reference"] == 720
    rows.append({**fact, "demand": 1})
    assert join(day, rows)[0][0]["errors"] == ["actual_ambiguous"]


def test_early_and_invalid_metadata():
    day, rows = history(0)
    fact = next(r for r in rows if r["dataset"] == "INDO")
    fact["publishTime"] = iso(utc(fact["startTime"]) + timedelta(minutes=29, seconds=59))
    rows[0]["settlementPeriod"] = 2
    grid, coverage = join(day, rows)
    assert grid[0]["errors"] == ["far_settlement", "actual_only_early"]
    assert coverage["early_INDO_intervals"] == 2
    assert grid[0]["early_INDO"] == [fact["publishTime"]]
    assert coverage["through_T"] == coverage["through_H"] == 0


def test_after_deadline_and_gates():
    day, rows = history(1)
    grid, cov = join(day, rows)
    assert cov["through_H"] == 380 and cov["through_T"] == 336
    assert cov["available_T"] and not cov["available_H"]
    assert grid[1100]["errors"] == ["actual_missing"]
    assert status(None, 380, True) == "none" and status(None, 380, False) == "incomplete"
    assert [status(i, 720, False) for i in (144, 145, 336, 337)] == ["early", "timely", "timely", "late"]
    assert accepts("standalone", []) and not accepts("or", [])
    assert accepts("or", ["a", "b"]) and not accepts("b", ["a"])


def test_api_envelope():
    req = next(requests_for(CALENDAR[0]))
    assert parse(req, b'{"data":[]}') == []
    with pytest.raises(ValueError):
        parse(req, b'{"error":"server busy"}')
    assert elapsed_retry("25", 1) == 25 and elapsed_retry("invalid", 3) == 8
