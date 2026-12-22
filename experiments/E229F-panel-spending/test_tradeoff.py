"""E25 vs adaptive. A sparse bank can make E25 abstain; use finite cutoffs in both directions."""

from run import EMPTY, compare_e25, replay


def test_one_slot_can_issue_when_adaptive_cannot():
    # The strongest archived panel contains both large scores.
    # Fixed cap 1 counts one score per panel. Adaptive counts both.
    archive = [(4, 3), (1, None)] + [EMPTY] * 37
    events = [{"a": 2}]
    assert compare_e25(archive, events, 1) == ["a"]
    assert replay(archive, events) == []


def test_adaptive_allows_a_second_strong_address():
    archive = [(4, 3), (1, None)] + [EMPTY] * 37
    events = [{"a": 5}, {"b": 6}]
    assert compare_e25(archive, events, 1) == ["a"]
    assert replay(archive, events) == ["a", "b"]


def test_fixed_two_slots_can_preserve_a_strong_late_address():
    archive = [(4, None), (1, None)] + [EMPTY] * 37
    events = [{"a": 2}, {"b": 6}]
    assert compare_e25(archive, events, 2) == ["b"]
    assert replay(archive, events) == ["a"]
