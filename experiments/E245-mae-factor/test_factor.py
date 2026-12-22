"""Independent temporal boundary, first-slot and protocol tests, without a network."""

import sys
from datetime import datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from factor_fetch import delay, parse
from factor_gate import pilot, synthetic
from factor_grid import DAYS, HALF, grid, plan, schedule, validate
from factor_path import RULES, firsts
from factor_summary import verdict
from schedule import iso


def test_pilot_and_source_plan():
    tasks = plan()
    assert tasks["old_keys"] == 784 and tasks["overlap"] == 0 and len(tasks["requests"]) == 272
    assert pilot()["constant_first"]["full"] == {"flags": 78, "standalone": 63}


@pytest.mark.parametrize(
    ("day", "expected"),
    [
        (DAYS[0], ("2022-04-14T23:00Z", "2022-04-14T22:30Z", "2022-04-14T21:30Z", "2022-04-14T13:00Z")),
        (DAYS[1], ("2022-11-15T00:00Z", "2022-11-14T23:30Z", "2022-11-14T22:30Z", "2022-11-14T13:00Z")),
    ],
)
def test_civil_anchor(day, expected):
    a, d, k, cuts = schedule(day, 145)
    assert (a, cuts["N"], cuts["B"], cuts["F"]) == tuple(map(datetime.fromisoformat, expected))
    assert d == str(day) and k == 1 and schedule(day, 336)[0] + HALF == a + 192 * HALF
    assert schedule(day, 144)[2] == 48 and schedule(day, 720)[2] == 48


def test_gap_is_permanent_and_first_publication_not_repaired():
    day = DAYS[1]
    records = synthetic(day)
    target = next(r for r in records if r["dataset"] == "INDO" and r["demand"] == 100)
    later = {**target, "publishTime": iso(datetime.fromisoformat(target["publishTime"]) + HALF)}
    target["demand"] = 0
    rows, cov = grid(day, [*records, later])
    assert not validate(day, rows, cov)
    assert cov["first_gap"]["errors"] == ["actual_invalid_demand"] and cov["valid"] == 4
    assert all(r["reveal"] is None for r in rows)


def test_duplicate_ambiguous_and_period_mismatch():
    day = DAYS[0]
    records = synthetic(day)
    rows, cov = grid(day, [*records, dict(records[0])])
    assert cov["raw"]["NDF_duplicates"] == 1 and len(validate(day, rows, cov)) == 4
    for extra, expected in (([{**records[0], "demand": 999}], "N_ambiguous"), ([], "N_settlement")):
        if not extra:
            records[0]["settlementPeriod"] = 2
        rows, cov = grid(day, [*records, *extra])
        assert rows[0]["errors"] == [expected] and cov["prefix"] == 0


def test_no_stale_flag_or_crossing():
    cases = [(1, True, False), (2, False, True), (3, True, True), (4, True, True)]
    result = firsts(
        [
            {"tick": i, "flags": ["ddm", "ph"] if flag else [], "crossing": dict.fromkeys(RULES, hit)}
            for i, flag, hit in cases
        ]
    )
    assert all(r == {"standalone": 2, "flags": 3} for r in result.values())


@pytest.mark.parametrize(
    ("available", "growth", "sw", "cur", "count", "flagged", "reason", "penalty"),
    [
        (False, False, 145, 145, 1, 1, "unavailable", 192),
        (True, False, 144, 144, 1, 1, "no_growth", 192),
        (True, True, 144, 144, 1, 1, "early", 192),
        (True, True, 145, 336, 1, 1, "current_by_T", 0),
        (True, True, None, None, 0, 0, "no_crossing", 192),
        (True, True, 337, None, 2, 0, "no_matching_flag", 192),
        (True, True, 336, 337, 1, 1, "success", 191),
    ],
)
def test_reason_order(available, growth, sw, cur, count, flagged, reason, penalty):
    first = {
        "tick": sw,
        "status": "none" if sw is None else "early" if sw < 145 else "timely" if sw <= 336 else "late",
        "publication_by_96h": True,
        "all_published_by_96h": True,
        "reveal_by_96h": False,
    }
    verdicts = verdict(
        available,
        growth,
        {"flags": {"tick": cur}},
        {"flags": first, "window_crossings": count, "window_flagged": flagged},
        "flags",
    )
    assert verdicts["reason"] == reason and verdicts["penalty_ticks"] == penalty
    assert not verdicts["reveal_96h"]


def test_request_validation_and_throttle():
    assert delay(1, "123") == 123 and delay(3, None) == 8
    req = {"dataset": "INDO", "date": "2024-04-13"}
    with pytest.raises(ValueError):
        parse(req, b'{"data":[{"dataset":"NDF"}]}')
    with pytest.raises(ValueError):
        parse(req, b'{"data":[{"dataset":"INDO","publishTime":"2024-04-16T00:00Z"}]}')
