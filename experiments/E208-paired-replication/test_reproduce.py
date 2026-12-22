"""Regression tests for the standalone and PH+192 decision from paired evidence."""

import pytest
from reproduce import CASES, METHODS, SEEDS, Q, joint_decision


@pytest.mark.parametrize(
    ("level", "power", "standalone", "gated"),
    [
        ("rejected", "confirmed", "rejected", "inconclusive"),
        ("rejected", "inconclusive", "rejected", "inconclusive"),
        ("rejected", "rejected", "rejected", "rejected"),
        ("inconclusive", "confirmed", "inconclusive", "inconclusive"),
        ("inconclusive", "inconclusive", "inconclusive", "inconclusive"),
        ("inconclusive", "rejected", "rejected", "rejected"),
        ("confirmed", "confirmed", "confirmed", "confirmed"),
        ("confirmed", "inconclusive", "inconclusive", "inconclusive"),
        ("confirmed", "rejected", "rejected", "rejected"),
    ],
)
def test_joint_decision(level, power, standalone, gated):
    level_bounds = {
        "confirmed": (Q / 2, Q),
        "inconclusive": (Q, 2 * Q),
        "rejected": (1.5 * Q, 2 * Q),
    }
    power_bounds = {
        "confirmed": (0.8, 0.9),
        "inconclusive": (0.7, 0.8),
        "rejected": (0.6, 0.7),
    }
    null_lo, null_hi = level_bounds[level]
    alt_lo, alt_hi = power_bounds[power]
    series = {}
    for seed in SEEDS:
        by_case = series[str(seed)] = {}
        for _, name, _, _, deadline in CASES:
            if deadline is None:
                rows = {"standalone": {"probability": {"lower": null_lo, "upper": null_hi}}}
            else:
                rows = {method: {"power": {"lower": alt_lo, "upper": alt_hi}} for method in METHODS}
            by_case[name] = {"methods": rows}

    decision = joint_decision(series)

    assert decision["level_status"] == level
    for scenario in decision["alternatives"].values():
        assert scenario["standalone"]["power_status"] == scenario["PH+192"]["power_status"] == power
        assert scenario["standalone"]["joint_status"] == standalone
        assert scenario["PH+192"]["joint_status"] == gated
