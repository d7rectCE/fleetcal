"""Check the panel JSONL interface against direct ranks and spending counts."""

import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest

HERE = Path(__file__).parent
REVIEWED = "--assume-exchangeable-dominating-panels"


def _header(names=("a", "b"), horizon=3, periods=39):
    return {
        "addresses": list(names),
        "horizon": horizon,
        "history": [dict.fromkeys(names) for _ in range(periods)],
    }


def _input(rows):
    return "".join((row if isinstance(row, str) else json.dumps(row)) + "\n" for row in rows)


def _cli(rows, reviewed=False):
    text = rows if isinstance(rows, str) else _input(rows)
    return subprocess.run(
        [sys.executable, "-B", "-X", "utf8", str(HERE / "panel_jsonl.py"), *([REVIEWED] if reviewed else [])],
        input=text,
        capture_output=True,
        encoding="utf-8",
        check=False,
        timeout=15,
    )


def _fraction_pair(num, den):
    ratio = Fraction(num, den)
    return [ratio.numerator, ratio.denominator]


def _oracle(header, ticks, reviewed):
    names = header["addresses"]
    history = header["history"]
    den = len(history) + 1
    budget = den // 20
    maxima = {}
    events = []
    for row in ticks:
        active = {name: score for name, score in row["scores"].items() if score is not None}
        maxima = {name: max(old, active.get(name, old)) for name, old in maxima.items()}
        for name in sorted(active, key=lambda a: (-active[a], names.index(a))):
            s = active[name]
            local = _fraction_pair(1 + sum(h[name] is not None and h[name] >= s for h in history), den)
            fleet = _fraction_pair(1 + sum(any(v is not None and v >= s for v in h.values()) for h in history), den)
            new = name not in maxima
            minimum = min(maxima.values(), default=s)
            if new:
                minimum = min(minimum, s)
            charge = (
                1 + len(maxima) + sum(v is not None and v >= minimum for h in history for v in h.values())
                if new
                else None
            )
            accepted = new and charge <= budget
            if accepted:
                maxima[name] = s
            events.append(
                {
                    "kind": "flag",
                    "tick": row["tick"],
                    "address": name,
                    "score": s,
                    "local_rank": local,
                    "fleet_rank": fleet,
                    "p_fleet": fleet if reviewed else None,
                    "issued": reviewed and accepted,
                    "would_issue": accepted,
                    "reason": "repeat" if not new else ("admitted" if accepted else "budget"),
                    "charge": charge,
                    "budget_units": budget,
                    "minimum": minimum,
                }
            )
    return [
        *events,
        {
            "kind": "end",
            "complete": True,
            "reviewed": reviewed,
            "history_periods": len(history),
            "ticks": header["horizon"],
            "flags": len(events),
            "would_issue": len(maxima),
            "issued": len(maxima) if reviewed else 0,
            "budget_units": budget,
        },
    ]


@pytest.mark.parametrize("reviewed", [False, True])
def test_bundled_cli_example_matches_independent_spending_oracle(reviewed):
    text = (HERE / "panel-example.jsonl").read_text(encoding="utf-8")
    header, *ticks = map(json.loads, text.splitlines())
    result = _cli(text, reviewed=reviewed)
    assert result.returncode == 0 and not result.stderr
    records = list(map(json.loads, result.stdout.splitlines()))
    assert records == _oracle(header, ticks, reviewed)
    assert [r["reason"] for r in records[:-1]] == ["admitted", "budget", "repeat", "admitted"]


def test_single_model_observed_null_tied_score_and_exact_rank():
    header = _header(names=("модель",), horizon=4, periods=19)
    header["history"][0]["модель"] = -2
    ticks = [
        {"tick": 1, "scores": {"модель": None}},
        {"tick": 2, "scores": {"модель": -2}},
        {"tick": 3, "scores": {"модель": -1.5}},
        {"tick": 4, "scores": {"модель": 3}},
    ]
    result = _cli("\ufeff" + _input([header, *ticks]), reviewed=True)
    assert result.returncode == 0 and not result.stderr
    records = list(map(json.loads, result.stdout.splitlines()))
    assert records == _oracle(header, ticks, True)
    assert [r["p_fleet"] for r in records[:-1]] == [[1, 10], [1, 20], [1, 20]]


def test_zero_with_large_exponent_is_not_classified_as_underflow():
    result = _cli([_header(names=("a",), horizon=1), '{"tick":1,"scores":{"a":0e999999999999999999999999}}'])
    assert result.returncode == 0 and not result.stderr
    event, summary = map(json.loads, result.stdout.splitlines())
    assert event["score"] == 0 and summary["complete"]


def test_synchronized_overlap_refreshes_peaks_before_higher_new_flags_and_uses_plan_order():
    header = _header(names=("a", "z", "b"))
    header["history"][0] = {"z": 2, "b": None, "a": None}
    ticks = [
        {"tick": 1, "scores": {"b": None, "z": None, "a": 1}},
        {"tick": 2, "scores": {"b": 5, "a": 4, "z": 5}},
        {"tick": 3, "scores": {"b": 6, "a": None, "z": 6}},
    ]
    result = _cli([header, *ticks], reviewed=True)
    assert result.returncode == 0 and not result.stderr
    records = list(map(json.loads, result.stdout.splitlines()))
    assert records == _oracle(header, ticks, True)
    assert [(r["tick"], r["address"]) for r in records[:-1] if r["issued"]] == [(1, "a"), (2, "z")]


@pytest.mark.parametrize(
    ("header", "message"),
    [
        (_header(names=("a", "a")), "duplicate address"),
        ({**_header(), "horizon": True}, "positive integer"),
        ({**_header(), "basis": "exchangeable_dominating_panels"}, "expected fields"),
        ({**_header(), "history": []}, "no complete historical panels"),
        ({**_header(), "history": [{"a": 1}]}, "explicit value per address"),
        ({**_header(), "history": [{"a": None, "b": False}]}, "real scalars"),
    ],
)
def test_invalid_header_cannot_emit_a_decision_or_completion(header, message):
    result = _cli([header])
    assert result.returncode == 2 and not result.stdout
    error = json.loads(result.stderr)
    assert error["line"] == 1 and not error["complete"] and message in error["error"]


@pytest.mark.parametrize(
    ("bad", "message"),
    [
        ({"tick": 3, "scores": {"a": 1, "b": 2}}, "missing, repeated"),
        ({"tick": 1, "scores": {"a": 1, "b": 2}}, "missing, repeated"),
        ({"tick": 2, "scores": {"a": 1, "unknown": None}}, "explicit value per address"),
        ({"tick": 2, "scores": {"a": 1}}, "explicit value per address"),
        ({"tick": 2, "scores": {"a": 1, "b": True}}, "real scalars"),
        ({"tick": 2, "scores": {"a": 1, "b": 2**53 + 1}}, "exactly representable"),
        ('{"tick":2,"scores":{"a":1,"b":1e-400}}', "outside binary64"),
        ('{"tick":2,"scores":{"a":1,"b":1e400}}', "outside binary64"),
        ('{"tick":2,"scores":{"a":1,"b":NaN}}', "outside binary64"),
        ('{"tick":2,"scores":{"a":1,"a":2,"b":null}}', "duplicate key"),
    ],
)
def test_late_invalid_line_preserves_prefix_without_completion(bad, message):
    result = _cli([_header(), {"tick": 1, "scores": {"a": 20, "b": None}}, bad])
    assert result.returncode == 2
    (prefix,) = map(json.loads, result.stdout.splitlines())
    assert prefix["kind"] == "flag" and prefix["tick"] == 1
    error = json.loads(result.stderr)
    assert error["line"] == 3 and not error["complete"] and message in error["error"]


@pytest.mark.parametrize("rows", [[], [_header()], [_header(), {"tick": 1, "scores": {"a": None, "b": None}}]])
def test_empty_or_truncated_stdin_has_no_completion_record(rows):
    result = _cli(rows)
    assert result.returncode == 2 and not result.stdout
    error = json.loads(result.stderr)
    assert error["line"] == len(rows) and not error["complete"] and "incomplete input" in error["error"]
