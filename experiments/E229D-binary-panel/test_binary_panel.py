"""Verify the binary fleet replay on small complete synchronized panels."""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from binary_panel import BinaryPanel

from fleetcal import CappedFleetCalibration, CappedFleetMonitor

ADDRESSES = ["z", "a", "m", "b"]
REVIEWED = "exchangeable_dominating_panels"


def _plan(periods=19, cap=1, **changes):
    return {
        "addresses": ADDRESSES,
        "horizon": 3,
        "detector": "adwin",
        "cap": cap,
        "basis": REVIEWED,
        "history": [{"complete_ticks": 3, "flags": []} for _ in range(periods)],
        **changes,
    }


def test_cli_broken_pipe_reports_single_json_error():
    script = Path(__file__).with_name("binary_panel.py")
    rows = [_plan(), {"tick": 1, "flags": ["a"]}]
    with subprocess.Popen(
        [sys.executable, "-B", "-X", "utf8", str(script)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    ) as child:
        child.stdout.close()
        child.stdin.write(b"".join((json.dumps(item) + "\n").encode() for item in rows))
        child.stdin.close()
        assert child.wait(timeout=15) == 2
        report = json.loads(child.stderr.read())
        assert report["line"] == 2 and report["error"]


def _released(result):
    return [flag["address"] for flag in result["flags"] if flag["issued"]]


def _cli(rows):
    script = Path(__file__).with_name("binary_panel.py")
    text = "".join((row if isinstance(row, str) else json.dumps(row)) + "\n" for row in rows)
    return subprocess.run(
        [sys.executable, "-B", "-X", "utf8", str(script)],
        input=text,
        capture_output=True,
        encoding="utf-8",
        check=False,
        timeout=15,
    )


@pytest.mark.parametrize(("periods", "cap"), [(19, 1), (59, 3)])
@pytest.mark.parametrize("historical_flags", [[], ["a", "b"]])
def test_exact_bank_threshold_matches_numerical_capped_monitor(periods, cap, historical_flags):
    plan = _plan(periods, cap)
    plan["history"][0]["flags"] = historical_flags
    panel = BinaryPanel(plan)
    bank = np.array([[int(address in row["flags"]) for address in ADDRESSES] for row in plan["history"]])
    numerical = CappedFleetMonitor(
        CappedFleetCalibration(bank, max_alerts=cap, null_basis=REVIEWED), horizon=plan["horizon"]
    )
    first = panel.observe({"tick": 1, "flags": []})
    assert first["flags"] == [] and numerical.observe([0, 0, 0, 0]) == ()

    flags = ["b", "m", "a", "z"]
    second = panel.observe({"tick": 2, "flags": flags})
    expected = numerical.observe([int(a in flags) for a in ADDRESSES])
    assert _released(second) == [ADDRESSES[i] for i in expected]
    assert _released(second) == ([] if historical_flags else ADDRESSES[:cap])
    assert [flag["address"] for flag in second["flags"]] == ADDRESSES
    for flag in second["flags"]:
        assert flag["fleet_rank"] == flag["p_fleet"]
        assert flag["fleet_rank"]["num"] / flag["fleet_rank"]["den"] == (1 + bool(historical_flags)) / (periods + 1)
        assert flag["local_rank"]["value"] == (1 + (flag["address"] in historical_flags)) / (periods + 1)
    assert second["slots_left"] == (cap if historical_flags else 0)
    assert not _released(panel.observe({"tick": 3, "flags": flags}))
    assert numerical.observe([1, 1, 1, 1]) == ()


@pytest.mark.parametrize(("periods", "cap"), [(18, 1), (58, 3)])
def test_one_missing_reference_period_cannot_be_imputed_flagless(periods, cap):
    panel = BinaryPanel(_plan(periods, cap))
    result = panel.observe({"tick": 1, "flags": ["z"]})
    assert not _released(result)
    assert result["flags"][0]["fleet_rank"]["value"] == 1 / (periods + 1)
    assert result["slots_left"] == cap


def test_repeated_flags_leave_capacity_for_new_addresses_and_ties_use_plan_order():
    panel = BinaryPanel(_plan(59, 3))
    assert _released(panel.observe({"tick": 1, "flags": ["b"]})) == ["b"]
    result = panel.observe({"tick": 2, "flags": ["b", "m"]})
    assert _released(result) == ["m"]
    assert result["slots_left"] == 1
    assert _released(panel.observe({"tick": 3, "flags": ["a", "b", "z"]})) == ["z"]


def test_empirical_mode_reports_ranks_but_does_not_issue():
    panel = BinaryPanel(_plan(basis="empirical"))
    result = panel.observe({"tick": 1, "flags": ["z"]})
    (flag,) = result["flags"]
    assert flag["local_rank"]["value"] == flag["fleet_rank"]["value"] == 0.05
    assert flag["p_fleet"] is None and not flag["issued"]
    assert result["slots_left"] == 1


@pytest.mark.parametrize(
    "changes",
    [
        {"addresses": []},
        {"addresses": ["z", "z"]},
        {"addresses": [""]},
        {"addresses": [1]},
        {"cap": 5},
        {"cap": True},
        {"horizon": True},
        {"basis": "unknown"},
        {"detector": ["adwin", "ddm"]},
        {"history": []},
        {"history": [{"complete_ticks": 2, "flags": []}]},
        {"history": [{"complete_ticks": 3}]},
        {"history": [{"complete_ticks": 3, "flags": ["a", "a"]}]},
        {"history": [{"complete_ticks": 3, "flags": ["unknown"]}]},
    ],
)
def test_invalid_plan_or_history_is_rejected(changes):
    with pytest.raises((ValueError, TypeError)):
        BinaryPanel(_plan(**changes))


@pytest.mark.parametrize(
    "invalid",
    [
        {"tick": 1},
        {"tick": 1, "flags": None},
        {"tick": 1, "flags": ["a", "a"]},
        {"tick": 1, "flags": ["unknown"]},
        {"tick": True, "flags": []},
        {"tick": 2, "flags": []},
    ],
)
def test_invalid_tick_does_not_consume_period_or_capacity(invalid):
    panel = BinaryPanel(_plan())
    with pytest.raises((ValueError, TypeError)):
        panel.observe(invalid)
    assert _released(panel.observe({"tick": 1, "flags": ["z"]})) == ["z"]


def test_cli_accepts_stdin_and_requires_a_complete_period():
    rows = [_plan(), {"tick": 1, "flags": []}, {"tick": 2, "flags": ["a"]}, {"tick": 3, "flags": ["a"]}]
    result = _cli(rows)
    assert result.returncode == 0 and not result.stderr
    assert [_released(json.loads(row)) for row in result.stdout.splitlines()] == [[], ["a"], []]
    truncated = _cli(rows[:-1])
    assert truncated.returncode == 2
    assert json.loads(truncated.stderr) == {"line": 3, "error": "incomplete period or missing plan"}


@pytest.mark.parametrize(
    ("bad_row", "diagnostic"),
    [
        ('{"tick":1,"tick":1,"flags":[]}', "duplicate JSON key"),
        ({"tick": 2, "flags": []}, "invalid or missing tick"),
        ({"tick": 1, "flags": ["unknown"]}, "unknown address"),
    ],
)
def test_cli_reports_one_json_error_for_invalid_fact(bad_row, diagnostic):
    result = _cli([_plan(), bad_row])
    assert result.returncode == 2 and not result.stdout
    assert json.loads(result.stderr) == {"line": 2, "error": diagnostic}
