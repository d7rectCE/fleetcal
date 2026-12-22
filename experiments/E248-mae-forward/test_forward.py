"""Deterministic technical checks. No network and no new E248 measurements."""

from datetime import timedelta
from decimal import Decimal
from fractions import Fraction as F

import pytest
from forward_decision import decision, episode, summarize
from forward_fetch import delay, parse
from forward_gate import gate, known_april, oracle, synthetic
from forward_grid import DAYS, HALF, RAW, anchor, grid, plan, schedule, validate
from forward_rule import ARMS, RATE, bracket, classify, compare, refine, replay
from schedule import read


def test_precommit():
    queries = gate(True)
    assert len(queries) == 276
    assert plan()["overlap"] == 0 and plan()["old_keys"] == 1056
    assert read(RAW / "pilot.json")["april_2023_by_336"] == known_april() == {"current": None, "switched": 305}


@pytest.mark.parametrize("day", DAYS)
def test_clock(day):
    delta = timedelta(hours=int(day.month >= 4))
    t, d, k, cuts = schedule(day, 145)
    assert k == 1 and d == str(day) and t == anchor(day)
    assert (t + delta).date() == day and (t + delta).hour == 0
    assert cuts["B"] == t - 3 * HALF and cuts["N"] == t - HALF
    assert cuts["F"].hour == 13 and cuts["F"].date() == day - timedelta(days=1)
    assert schedule(day, 720)[0] - schedule(day, 1)[0] == 719 * HALF


def test_gap_and_delay():
    day = DAYS[1]
    rows, cov = grid(day, synthetic(day))
    segment = validate(day, rows, cov)
    assert len(segment) == 4 and cov["valid"] == 5 and cov["delayed"] == 2
    assert rows[5]["reveal"] is None
    paths = {a: replay(segment, a) for a in ARMS}
    assert [r["Z"] for r in paths["current"]["events"]] == ["4", "-4", "4", "-4"]
    sample = episode({"coverage": cov, "rows": rows, "day": str(day), "paths": paths})
    assert sample["primary"]["penalty_ticks"] == 192 and not sample["available"]
    assert summarize([sample] * 8)["verdict"] == "inconclusive"


def test_ambiguous_and_invalid_versions():
    day = DAYS[2]
    base = synthetic(day)
    _, cov = grid(day, [*base, base[0]])
    assert cov["prefix"] == 4 and cov["raw"]["NDF_duplicates"] == 1
    rows, cov = grid(day, [*base, dict(base[0], demand=444)])
    assert cov["prefix"] == 0 and "error" in rows[0]["N"]
    base[0]["demand"] = None
    rows, cov = grid(day, base)
    assert cov["prefix"] == 0 and rows[0]["N"]["published"] == rows[0]["cuts"]["N"]


def test_boundary_and_recomputation():
    assert RATE == F(8919247, 19976275456)
    assert classify(Decimal(2000), Decimal(2000))
    assert classify(Decimal(1999), Decimal(2000)) is None
    assert not classify(Decimal(1999), Decimal("1999.999999999999999999999999999"))
    x = (2240 * RATE) ** 2 / 3
    base = 1 + 2240 * RATE + x
    lo, hi, prec = refine([(base, x)] * 15)
    assert prec == 100 and lo >= 2000
    a, b = bracket(base**15, x * 15, 48)
    assert a <= lo <= hi <= b


def test_slot_and_no_carried_decision():
    stream = [(F(2340), F(100), F(100), []) for _ in range(15)]
    stream.extend([(F(2340), F(100), F(2340), ["adwin"])] * 3)
    path = compare(stream)
    assert path["first"] == {"standalone": 15, "flags": None}
    assert path["events"][14]["crossing"] and not path["events"][15]["crossing"]
    oracle(path["events"])


def test_current_and_following_ties():
    log = compare([(F(2340), F(100), F(100), ["ph"])] * 15 + [(F(100), F(100), F(42), ["ph"])] * 3)
    assert log["first"] == {"standalone": 15, "flags": 15}
    assert all(r["crossing"] and not r["issued"] for r in log["events"][15:])
    assert log["events"][14]["W"] == log["events"][-1]["W"]


@pytest.mark.parametrize(
    ("current", "changed", "status", "growth", "reason"),
    [
        (None, 145, "timely", True, "success"),
        (None, 336, "timely", True, "success"),
        (337, 336, "timely", True, "success"),
        (336, 145, "timely", True, "current_by_T"),
        (None, 144, "early", True, "early"),
        (None, 305, "timely", False, "no_growth"),
        (None, None, "unresolved", True, "unresolved"),
    ],
)
def test_control_gate(current, changed, status, growth, reason):
    arms = {
        "current": {"first": {"flags": {"tick": current, "status": "none" if current is None else "late"}}},
        "switched": {
            "first": {
                "flags": {
                    "tick": changed,
                    "status": status,
                    "publication_by_96h": True,
                    "all_published_by_96h": True,
                    "reveal_by_96h": False,
                }
            },
            "window_crossings": 1,
            "window_flagged": 1,
        },
    }
    d = decision(True, growth, arms)
    assert d["reason"] == reason and d["success"] == (reason == "success")
    assert not d["timely_buffered"]
    assert d["penalty_ticks"] == (changed - 145 if status == "timely" else 192)


def test_public_metadata():
    req = {"dataset": "INDO", "date": "2026-03-15"}
    assert delay(1, "8") == 8 and delay(2, None) == 4
    assert parse(req, b'{"data":[]}') == []
    with pytest.raises(ValueError):
        parse(req, b'{"data":[{"dataset":"NDF"}]}')
