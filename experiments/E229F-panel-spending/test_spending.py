"""Verify sequential panel spending with small complete reference banks."""

import math
from fractions import Fraction

import pytest
from spending import Panel

REVIEWED = "exchangeable_dominating_panels"


def _blank(n=39, channels=2):
    return [[None] * channels for _ in range(n)]


def _panel(history=None, *, basis=REVIEWED, horizon=5, addresses=None):
    return Panel(
        ["a", "b"] if addresses is None else addresses,
        _blank() if history is None else history,
        horizon=horizon,
        basis=basis,
    )


def _chosen(rows, key="issued"):
    return [row["address"] for row in rows if row[key]]


def test_previous_release_keeps_its_score_in_the_next_threshold():
    history = _blank()
    history[0][0] = 2
    panel = _panel(history)
    assert _chosen(panel.observe(1, {"a": 1})) == ["a"]
    assert _chosen(panel.observe(2, {"b": 3})) == []
    assert not panel.observe(3, {"a": 4})[0]["would_issue"]
    assert _chosen(panel.observe(4, {"b": 3})) == ["b"]
    assert not panel.observe(5, {"a": 6, "b": 6})[0]["issued"]


def test_improvement_on_this_tick_is_visible_even_when_new_flag_sorts_first():
    history = _blank()
    history[0][0] = 2
    panel = _panel(history)
    assert _chosen(panel.observe(1, {"a": 1})) == ["a"]
    rows = panel.observe(2, {"a": 4, "b": 5})
    assert [row["address"] for row in rows] == ["b", "a"]
    assert _chosen(rows) == ["b"]
    assert _chosen(rows, "would_issue") == ["b"]


def test_weaker_repeat_does_not_replace_a_previous_high_score():
    history = _blank()
    history[0][0] = 2
    panel = _panel(history)
    assert _chosen(panel.observe(1, {"a": 4})) == ["a"]
    assert _chosen(panel.observe(2, {"a": 1, "b": 3})) == ["b"]


@pytest.mark.parametrize(("periods", "expected"), [(18, []), (19, ["a"]), (38, ["a"]), (39, ["a", "b"])])
def test_spending_budget_changes_only_at_exact_period_count(periods, expected):
    panel = _panel(_blank(periods))
    assert _chosen(panel.observe(1, {"b": 1, "a": 1})) == expected


def test_higher_live_score_precedes_plan_order_when_only_one_slot_exists():
    panel = _panel(_blank(19))
    rows = panel.observe(1, {"a": 1, "b": 2})
    assert [row["address"] for row in rows] == ["b", "a"]
    assert _chosen(rows) == ["b"]


def test_historical_ties_count_per_address_while_fleet_rank_counts_per_period():
    history = _blank()
    history[0] = [2, 2]
    panel = _panel(history)
    (equal,) = panel.observe(1, {"a": 2})
    assert equal["local_rank"] == equal["fleet_rank"] == Fraction(2, 40)
    assert not equal["would_issue"]
    (higher,) = panel.observe(2, {"a": math.nextafter(2.0, math.inf)})
    assert higher["local_rank"] == higher["fleet_rank"] == Fraction(1, 40)
    assert higher["issued"]
    assert {"address", "score", "local_rank", "fleet_rank", "issued", "would_issue", "reason"} <= higher.keys()
    assert higher["score"] == math.nextafter(2.0, math.inf)


def test_empty_historical_periods_are_observed_and_not_numeric_zero():
    history = [[None, None] for _ in range(19)]
    history[0][1] = -1
    panel = _panel(history)
    (event,) = panel.observe(1, {"a": -0.5})
    assert event["issued"]
    assert event["local_rank"] == event["fleet_rank"] == Fraction(1, 20)
    assert isinstance(event["local_rank"], Fraction) and isinstance(event["fleet_rank"], Fraction)


def test_empirical_mode_tracks_the_same_potential_releases_without_issuing():
    reviewed = _panel()
    empirical = _panel(basis="empirical")
    streams = [{"a": 1}, {"a": 2, "b": 3}, {"a": 4, "b": 5}, {}]
    for tick, flags in enumerate(streams, 1):
        actual = reviewed.observe(tick, flags)
        shadow = empirical.observe(tick, flags)
        assert _chosen(shadow) == []
        assert _chosen(shadow, "would_issue") == _chosen(actual)
        assert [(r["local_rank"], r["fleet_rank"]) for r in shadow] == [
            (r["local_rank"], r["fleet_rank"]) for r in actual
        ]


def test_short_stream_matches_direct_threshold_and_rank_enumeration():
    addresses = ["c", "a", "b"]
    history = _blank(59, len(addresses))
    history[0] = [0, 3, 5]
    history[1] = [None, 2, None]
    panel = _panel(history, addresses=addresses)
    issued = set()
    best = {}
    ticks = [{"a": 0, "b": 1}, {"a": 4, "c": 2}, {"b": 6, "c": 3}, {"b": 7, "a": 8, "c": 4}, {"c": 5}]

    for tick, flags in enumerate(ticks, 1):
        for a, score in flags.items():
            best[a] = max(score, best.get(a, -math.inf))
        order = sorted(flags, key=lambda a: (-flags[a], addresses.index(a)))
        actual = panel.observe(tick, flags)
        assert [row["address"] for row in actual] == order
        for row in actual:
            address = row["address"]
            s = flags[address]
            i = addresses.index(address)
            tau = min([s, *(best[a] for a in issued)])
            old = sum(v is not None and v >= tau for hist in history for v in hist)
            expected = address not in issued and len(issued) + 1 + old <= (len(history) + 1) // 20
            assert row["issued"] == row["would_issue"] == expected
            if expected:
                issued.add(address)
            assert row["local_rank"] == Fraction(1 + sum(h[i] is not None and h[i] >= s for h in history), 60)
            assert row["fleet_rank"] == Fraction(1 + sum(any(v is not None and v >= s for v in h) for h in history), 60)


@pytest.mark.parametrize(
    "changes",
    [
        {"addresses": []},
        {"addresses": ["a", "a"]},
        {"addresses": ["a", ""]},
        {"addresses": ["a", True]},
        {"history": []},
        {"history": [[None]]},
        {"history": [None]},
        {"history": [[False, None]]},
        {"history": [[math.nan, None]]},
        {"history": [[math.inf, None]]},
        {"history": [[-math.inf, None]]},
        {"history": [["1", None]]},
        {"horizon": 0},
        {"horizon": True},
        {"basis": "unknown"},
    ],
)
def test_invalid_plan_arguments(changes):
    with pytest.raises((TypeError, ValueError)):
        _panel(**changes)


@pytest.mark.parametrize(
    ("tick", "flags"),
    [
        (0, {}),
        (2, {}),
        (True, {}),
        (1.0, {}),
        (1, []),
        (1, {"a": 3, "unknown": 2}),
        (1, {"a": 3, "b": None}),
        (1, {"a": 3, "b": True}),
        (1, {"a": 3, "b": math.nan}),
        (1, {"a": 3, "b": -math.inf}),
        (1, {"a": 3, "b": "2"}),
    ],
)
def test_rejected_observation_neither_advances_tick_nor_spends_capacity(tick, flags):
    panel = _panel(_blank(19), horizon=1)
    with pytest.raises((TypeError, ValueError)):
        panel.observe(tick, flags)
    assert _chosen(panel.observe(1, {"b": 1})) == ["b"]
    with pytest.raises((TypeError, ValueError)):
        panel.observe(2, {})


def test_missing_tick_is_rejected_but_empty_observed_tick_is_valid():
    panel = _panel(horizon=3)
    assert panel.observe(1, {}) == []
    with pytest.raises((TypeError, ValueError)):
        panel.observe(3, {"a": 2})
    assert panel.observe(2, {}) == []
    assert _chosen(panel.observe(3, {"a": 2})) == ["a"]
