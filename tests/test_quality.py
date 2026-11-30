"""Check the identical loss replay rule used by calibration and live monitoring."""

import pytest

from fleetcal import LossPathPolicy


def test_scheduled_score_and_live_release_match_reference_replay():
    policy = LossPathPolicy(6, (2, 4, 6), minimum_targets=2)
    losses = (0, None, 6, None, 0, 0)
    assert tuple(policy.scores(losses)) == (None, None, None, 3.0, None, 1.5)
    calibration = policy.calibrate([(1,) * 6] * 39, level=0.025)
    assert calibration.period.threshold == 1.0
    monitor = calibration.start_period()
    assert [i for i, loss in enumerate(losses, 1) if monitor.observe(loss)] == [4]
    result = monitor.result()
    assert result.alarm_at == 4
    assert result.p_value is None
    assert result.rank_tail == 0.025
    assert monitor.observed_targets == 4


def test_unavailable_reference_stays_in_calendar_with_conservative_rank():
    policy = LossPathPolicy(3, (3,), minimum_targets=2)
    missing = ((None, 100, None),)
    normal = ((0, 0, 0),) * 38
    calibration = policy.calibrate((*normal, *missing), level=0.025, null_basis="exchangeable_maxima")
    assert calibration.reference_periods == 39
    assert calibration.scorable_periods == 38
    assert calibration.period.rank_floor == 0.05
    monitor = calibration.start_period()
    assert not any(monitor.observe(loss) for loss in (8, 8, 8))
    assert monitor.result().status == "insufficient_reference"
    assert monitor.result().p_value == 0.05


def test_missing_validation_has_no_p_value_and_bad_values_do_not_advance():
    policy = LossPathPolicy(3, (3,), minimum_targets=2)
    calibration = policy.calibrate([(0, 0, 0)] * 39, level=0.025, null_basis="exchangeable_maxima")
    monitor = calibration.start_period()
    with pytest.raises(ValueError, match="finite"):
        monitor.observe(float("nan"))
    assert monitor.result().elapsed == 0
    assert not any(monitor.observe(loss) for loss in (None, None, 8))
    result = monitor.result()
    assert result.status == "insufficient_observations"
    assert result.p_value is None
    with pytest.raises(ValueError, match="horizon"):
        monitor.observe(8)


def test_reference_lengths_and_policy_are_validated():
    with pytest.raises(ValueError, match="increasing"):
        LossPathPolicy(3, (2, 2))
    with pytest.raises(ValueError, match="attainable"):
        LossPathPolicy(3, (2,), minimum_targets=3)
    policy = LossPathPolicy(3, (2, 3))
    with pytest.raises(ValueError, match="exactly"):
        policy.calibrate([(0, 0)], level=0.05)
    with pytest.raises(ValueError, match="exceeds"):
        policy.calibrate([(0, 0, 0, 0)], level=0.05)


def test_integer_loss_ties_do_not_depend_on_observation_order():
    policy = LossPathPolicy(5, (5,), minimum_targets=5)
    reference = (1, 2, 0, 10, 0)
    reordered = (1, 2, 10, 0, 0)
    calibration = policy.calibrate([reference] * 39, level=0.025)
    monitor = calibration.start_period()
    assert not any(monitor.observe(loss) for loss in reordered)
    assert monitor.result().rank_tail == 1.0
    assert tuple(policy.scores(reordered))[-1] == 13 / 5


def test_calendar_window_expires_losses_and_applies_minimum_within_window():
    policy = LossPathPolicy(7, range(2, 8), minimum_targets=2, window_ticks=3)
    path = (8, 4, None, None, 2, 1, 1)
    assert tuple(policy.scores(path)) == (None, 6.0, 6.0, None, None, 1.5, 4 / 3)
    rule = policy.calibrate([(3,) * 7] * 39, level=0.025)
    monitor = rule.start_period()
    assert [i for i, loss in enumerate(path, 1) if monitor.observe(loss)] == [2]
    assert monitor.observed_targets == 5
    with pytest.raises(ValueError, match="window_ticks"):
        LossPathPolicy(7, (4,), minimum_targets=4, window_ticks=3)


def test_window_extremes_and_integer_ties_preserve_strict_comparison():
    import sys

    policy = LossPathPolicy(6, (6,), minimum_targets=5, window_ticks=5)
    first = (99, 1, 2, 0, 10, 0)
    second = (0, 1, 2, 10, 0, 0)
    rule = policy.calibrate([first] * 39, level=0.025)
    monitor = rule.start_period()
    assert not any(monitor.observe(loss) for loss in second)
    upper = sys.float_info.max
    assert tuple(policy.scores((None, upper, upper, upper, upper, upper)))[-1] == upper
    assert tuple(policy.scores((None, upper, upper, upper, upper, 0.25)))[-1] <= upper


def test_window_mean_rounding_cannot_exceed_its_loss_bound():
    policy = LossPathPolicy(4, (4,), minimum_targets=3, window_ticks=3, loss_upper_bound=0.1)
    path = (0.0, 0.1, 0.1, 0.1)
    assert tuple(policy.scores(path))[-1] == 0.1
    calibration = policy.calibrate([path] * 39, level=0.025)
    monitor = calibration.start_period()
    assert not any(monitor.observe(value) for value in path)
    assert monitor.result().status == "unreachable_threshold"


def test_window_constant_score_does_not_depend_on_coverage():
    policy = LossPathPolicy(3, (3,), window_ticks=3)
    rule = policy.calibrate([(0.173,) * 3] * 39, level=0.025)
    monitor = rule.start_period()
    assert not any(monitor.observe(value) for value in (0.173, None, None))
    assert rule.period.threshold == 0.173


def test_window_equal_nonconstant_means_do_not_cross_a_strict_rank_threshold():
    policy = LossPathPolicy(6, (6,), minimum_targets=2, window_ticks=6)
    rule = policy.calibrate([(0.001, 0.008) * 3] * 39, level=0.025)
    monitor = rule.start_period()
    assert not any(monitor.observe(value) for value in (None, None, 0.001, 0.008, None, None))
    assert monitor.result().rank_tail == 1.0


def test_closing_mean_bound_releases_on_a_scheduled_missing_tick():
    policy = LossPathPolicy(4, (2, 3, 4), minimum_targets=2, closing_mean_bound=True)
    closing = LossPathPolicy(4, (4,), minimum_targets=2, closing_mean_bound=True)
    reference = [(1, 1, 1, 1)] * 39
    rule = policy.calibrate(reference, level=0.025)
    assert rule.period == closing.calibrate(reference, level=0.025).period
    path = (3, 1, None, 0)
    assert tuple(policy.scores(path)) == (None, 1.0, 4 / 3, 4 / 3)
    monitor = rule.start_period()
    assert [i for i, loss in enumerate(path, 1) if monitor.observe(loss)] == [3]
    assert monitor.result().rank_tail == 0.025
    incomplete = rule.start_period()
    assert not any(incomplete.observe(loss) for loss in (10, None, None, None))
    assert incomplete.result().status == "insufficient_observations"


def test_closing_mean_bound_uses_identical_arithmetic_at_strict_ties():
    policy = LossPathPolicy(3, (1, 2, 3), closing_mean_bound=True)
    closing = LossPathPolicy(3, (3,), closing_mean_bound=True)
    reference = [(0.1, 0.0, 0.0)] * 39
    rule = policy.calibrate(reference, level=0.025)
    assert rule.period.threshold == closing.calibrate(reference, level=0.025).period.threshold
    assert rule.period.threshold == 0.1 / 3
    monitor = rule.start_period()
    assert not any(monitor.observe(loss) for loss in (0.0, 0.1, 0.0))
    assert monitor.result().rank_tail == 1.0


def test_closing_mean_bound_handles_extreme_losses_without_overflow():
    import sys

    maximum = sys.float_info.max
    policy = LossPathPolicy(3, (1, 3), loss_upper_bound=maximum, closing_mean_bound=True)
    path = (maximum, maximum, maximum)
    assert tuple(policy.scores(path)) == (maximum / 3, None, maximum)
    rule = policy.calibrate([path] * 39, level=0.025)
    monitor = rule.start_period()
    assert not any(monitor.observe(loss) for loss in path)
    assert monitor.result().status == "unreachable_threshold"


def test_closing_mean_bound_requires_closing_and_incompatible_window_is_rejected():
    with pytest.raises(ValueError, match="review at the horizon"):
        LossPathPolicy(3, (1, 2), closing_mean_bound=True)
    with pytest.raises(ValueError, match="no rolling window"):
        LossPathPolicy(3, (3,), window_ticks=3, closing_mean_bound=True)
