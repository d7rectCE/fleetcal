"""Verify stable-history selection and diagnostic safety on short streams."""

import json
import math
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest
from output_rank import OutputRank


def _feed(monitor, rows):
    return [monitor.observe(**row) for row in rows]


def _row(tick, *, changed=False, score=None):
    return {"tick": tick, "changed": changed, "score": score}


def _oracle(rows, horizon, guard, reviewed):
    bank = []
    events = []
    selected = []
    for start in range(0, len(rows), horizon):
        period = rows[start : start + horizon]
        period_number = start // horizon + 1
        used = False
        for row in period:
            s = row["score"]
            if s is None:
                events.append(None)
                continue
            num, den = 1 + sum(v is not None and v >= s for v in bank), len(bank) + 1
            crossing = len(bank) == 19 and Fraction(num, den) <= Fraction(1, 20)
            reason = "history" if len(bank) < 19 else "rank"
            if crossing:
                reason = "capacity" if used else "crossing"
                used = True
            events.append((row["tick"], period_number, s, [num, den], reason, reviewed and reason == "crossing"))
        eligible = guard is None or (
            start >= guard and not any(row["changed"] for row in rows[start - guard : start + horizon])
        )
        if eligible and len(period) == horizon and len(bank) < 19:
            bank.append(max((row["score"] for row in period if row["score"] is not None), default=None))
            selected.append(period_number)
    return events, bank, selected


@pytest.mark.parametrize("reviewed", [False, True])
@pytest.mark.parametrize("guard", [None, 0, 2])
def test_direct_oracle_for_every_flag_and_freezes_first_19_qualified_periods(guard, reviewed):
    rows = [
        _row(tick, changed=tick in {1, 5, 6, 9, 73}, score=tick % 5 if tick % 3 == 0 else None) for tick in range(1, 79)
    ]
    rows += [_row(79, score=4), _row(80, score=40, changed=True), _row(81, score=50), _row(82, score=100)]
    monitor = OutputRank(horizon=3, guard=guard, reviewed=reviewed)
    events = _feed(monitor, rows)
    expected, bank, selected = _oracle(rows, 3, guard, reviewed)
    assert monitor.bank == bank and monitor.period_ids == selected and len(bank) == 19
    for event, reference in zip(events, expected, strict=True):
        if reference is None:
            assert event is None
            continue
        assert tuple(event[key] for key in ("tick", "period", "score", "rank", "reason", "issued")) == reference
        assert event["would_issue"] == (event["reason"] == "crossing")
        if reviewed:
            p = Fraction(*event["rank"])
            assert Fraction(event["p_value"]) >= p
            assert Fraction(math.nextafter(event["p_value"], -math.inf)) < p
        else:
            assert event["p_value"] is None


@pytest.mark.parametrize(("change", "period_two_eligible"), [(1, True), (2, False), (6, False), (7, True)])
def test_guard_interval_and_period_are_left_closed_and_right_open(change, period_two_eligible):
    monitor = OutputRank(horizon=3, guard=2)
    _feed(monitor, [_row(t, changed=t == change) for t in range(1, 9)])
    assert 1 not in monitor.period_ids
    assert (2 in monitor.period_ids) == period_two_eligible
    assert 3 not in monitor.period_ids  # unfinished


def test_19th_period_finishing_flag_never_reads_its_own_or_future_maximum():
    prefix = [_row(tick) for tick in range(1, 56)]
    for late_score in (-1, 100):
        monitor = OutputRank(horizon=3, guard=0, reviewed=True)
        _feed(monitor, prefix)
        # Ticks 55–57 make up period 19; none can see it in the bank.
        first, last = _feed(monitor, [_row(56, score=1), _row(57, score=late_score)])
        assert first["rank"] == [1, 19] and first["reason"] == "history"
        assert last["rank"] == [1, 19] and last["reason"] == "history"
        future = monitor.observe(58, changed=True, score=2)
        assert future["rank"] == ([1, 20] if late_score == -1 else [2, 20])
        assert future["issued"] == (late_score == -1)


@pytest.mark.parametrize("reviewed", [False, True])
def test_repeat_and_test_period_change_do_not_remove_p_value_or_reset_capacity(reviewed):
    monitor = OutputRank(horizon=3, guard=0, reviewed=reviewed)
    _feed(monitor, [_row(tick) for tick in range(1, 58)])
    first, repeat, empty, new = _feed(
        monitor, [_row(58, score=2), _row(59, changed=True, score=2), _row(60), _row(61, score=2)]
    )
    assert empty is None
    assert [r["reason"] for r in (first, repeat, new)] == ["crossing", "capacity", "crossing"]
    assert [r["issued"] for r in (first, repeat, new)] == [reviewed, False, reviewed]
    assert [r["would_issue"] for r in (first, repeat, new)] == [True, False, True]
    assert all(r["p_value"] == (0.05 if reviewed else None) for r in (first, repeat, new))


@pytest.mark.parametrize(
    "invalid",
    [
        _row(True),
        _row(0),
        _row(2),
        _row(1, changed=0),
        _row(1, changed=None),
        _row(1, score=True),
        _row(1, score=math.nan),
        _row(1, score=math.inf),
        _row(1, score=-math.inf),
        _row(1, score=2**53 + 1),
        _row(1, score=10**400),
        _row(1, score="1"),
    ],
)
def test_invalid_observation_has_no_effect_on_tick_or_regime(invalid):
    monitor = OutputRank(horizon=2, guard=0)
    with pytest.raises((TypeError, ValueError, OverflowError)):
        monitor.observe(**{**invalid, "changed": True} if invalid["changed"] is False else invalid)
    assert monitor.observe(1, changed=False, score=None) is None
    with pytest.raises(ValueError, match="duplicated"):
        monitor.observe(1, changed=True, score=100)
    assert monitor.observe(2, changed=False, score=None) is None
    assert monitor.period_ids == [1] and monitor.bank == [None]


@pytest.mark.parametrize(
    "kwargs", [{"horizon": False}, {"horizon": 0}, {"guard": True}, {"guard": -1}, {"reviewed": 1}]
)
def test_bad_plan_options(kwargs):
    with pytest.raises((TypeError, ValueError)):
        OutputRank(**kwargs)


def _cli(rows, *args):
    script = Path(__file__).with_name("output_rank.py")
    text = "".join((row if isinstance(row, str) else json.dumps(row)) + "\n" for row in rows)
    return subprocess.run(
        [sys.executable, "-B", "-X", "utf8", str(script), "--horizon", "2", "--guard", "0", *args],
        input=text,
        capture_output=True,
        encoding="utf-8",
        check=False,
        timeout=15,
    )


@pytest.mark.parametrize("reviewed", [False, True])
def test_cli_mode_safety_and_unfinished_final_period(reviewed):
    rows = [_row(tick) for tick in range(1, 39)] + [_row(39, changed=True, score=3)]
    result = _cli(rows, *(["--assume-exchangeable-maxima"] if reviewed else []))
    assert result.returncode == 0 and not result.stderr
    event, summary = map(json.loads, result.stdout.splitlines())
    assert event["rank"] == [1, 20] and event["would_issue"]
    assert event["issued"] == reviewed and event["p_value"] == (0.05 if reviewed else None)
    assert summary == {"ticks": 39, "bank_periods": list(range(1, 20)), "complete": False, "reviewed": reviewed}


@pytest.mark.parametrize(
    ("bad", "error"),
    [
        (_row(3), "missing"),
        (_row(1), "duplicated"),
        ('{"tick":2,"tick":2,"score":null,"changed":false}', "duplicate key"),
        ({"tick": 2, "score": None}, "expected tick, score and changed"),
    ],
)
def test_cli_order_errors_produce_json_without_a_completion_record(bad, error):
    result = _cli([_row(1, score=1), bad])
    assert result.returncode == 2
    (event,) = map(json.loads, result.stdout.splitlines())
    assert event["tick"] == 1
    diagnostic = json.loads(result.stderr)
    assert diagnostic["line"] == 2 and error in diagnostic["error"]
