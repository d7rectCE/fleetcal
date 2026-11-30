import numpy as np
import pytest

from fleetcal import CappedFleetCalibration, CappedFleetMonitor, PeriodCalibration


@pytest.mark.parametrize("size", [0, 18, 19, 39, 59, 99, 119])
def test_cap_one_matches_the_group_rank_including_ties(size):
    bank = np.random.default_rng(31).integers(-3, 10, size=(size, 5))
    fleet = CappedFleetCalibration(bank, max_alerts=1)
    group = PeriodCalibration(bank.max(axis=1), level=0.05, horizon=4)
    assert fleet.threshold == group.threshold


def test_cap_two_controls_the_count_and_can_be_less_strict_than_max_rank():
    bank = np.zeros((99, 3))
    bank[:4, 0] = [12, 11, 10, 9]
    fleet = CappedFleetCalibration(bank, max_alerts=2)
    group = PeriodCalibration(bank.max(axis=1), level=0.025, horizon=1)
    assert fleet.threshold == 9
    assert group.threshold == 11
    assert fleet.select([9, 9, 9]) == ()
    assert fleet.select([12, 13, 12]) == (1, 0)


def test_missing_paths_and_insufficient_reference_are_conservative():
    assert not CappedFleetCalibration(np.zeros((38, 3)), max_alerts=2).ready
    unavailable = CappedFleetCalibration(np.full((40, 3), -np.inf), max_alerts=1)
    assert not unavailable.ready
    assert unavailable.select([100, None, None]) == ()
    with pytest.raises(ValueError, match="one column"):
        CappedFleetCalibration([], max_alerts=1)


def test_stream_deduplicates_enforces_cap_and_advances_only_on_valid_input():
    fleet = CappedFleetCalibration(np.zeros((39, 3)), max_alerts=2)
    monitor = CappedFleetMonitor(fleet, horizon=4)
    assert not monitor.observe([None, None, None])
    with pytest.raises(ValueError, match="finite score"):
        monitor.observe([0, np.nan, 8])
    assert monitor.elapsed == 1
    assert monitor.observe([4, None, 2]) == (0, 2)
    assert not monitor.observe([0, 20, 4])
    assert not monitor.observe([1, None, 1])
    with pytest.raises(ValueError, match="closed"):
        monitor.observe([0, 0, 0])
    monitor.reset()
    assert monitor.observe([1, None, None]) == (0,)
    assert monitor.observe([5, 4, 3]) == (1,)


def test_stream_does_not_modify_shared_score_arrays():
    fleet = CappedFleetCalibration(np.zeros((39, 3)), max_alerts=2)
    monitor = CappedFleetMonitor(fleet, horizon=2)
    scores = np.array([1.0, 0.0, 0.0])
    monitor.observe(scores)
    monitor.observe(scores)
    np.testing.assert_array_equal(scores, [1.0, 0.0, 0.0])


def test_masked_numpy_values_cannot_emit_an_alert_or_enter_the_bank_unnoticed():
    bank = np.zeros((19, 3))
    with pytest.raises(ValueError, match="unavailable calibration"):
        CappedFleetCalibration(np.ma.masked_equal(bank, 0.0), max_alerts=1)
    fleet = CappedFleetCalibration(bank, max_alerts=1)
    monitor = CappedFleetMonitor(fleet, horizon=1)
    scores = np.ma.array([99.0, -1.0, -2.0], mask=[True, False, False])
    with pytest.raises(ValueError, match="unavailable scores"):
        monitor.observe(scores)
    assert monitor.elapsed == 0
    assert monitor.observe([None, -1, -2]) == ()


@pytest.mark.parametrize("cap", [1, 2, 3])
def test_finite_roles_respect_expected_false_count_when_healthy_scores_are_unchanged(cap):
    frames = np.random.default_rng(27).integers(0, 15, size=(100, 4))
    false = []
    for position, test in enumerate(frames):
        reference = np.delete(frames, position, axis=0)
        calibration = CappedFleetCalibration(reference, max_alerts=cap)
        mixed = test.copy()
        mixed[1:] += [1, 4, 2]
        false.append(int(0 in calibration.select(mixed)))
    assert np.mean(false) <= 0.05
