from fractions import Fraction
from math import inf, nextafter

import pytest

from fleetcal import PeriodCalibration, PeriodMonitor, ScheduledFleetMonitor


def test_different_window_calibrations_share_one_fleet_budget():
    fleet = ScheduledFleetMonitor(model_weights=[0.5, 0.5], window_weights=[[0.5, 0.5], [1]])
    short = PeriodMonitor(PeriodCalibration([0] * 79, horizon=1, level=0.0125, null_basis="exchangeable_maxima"))
    long = PeriodMonitor(PeriodCalibration([0] * 39, horizon=2, level=0.025, null_basis="exchangeable_maxima"))

    long.observe(2)
    with pytest.raises(ValueError, match="after its window closes"):
        fleet.submit_period(1, 0, long.result())
    short.observe(2)
    assert fleet.submit_period(0, 0, short.result())
    long.observe(3)
    assert fleet.submit_period(1, 0, long.result())
    assert not fleet.submit(0, 1, p_value=0.001)

    result = fleet.result()
    assert result.alerts == (0, 1)
    assert result.p_value == 0.004
    assert result.model_p_values == (0.002, 0.025)
    assert result.scheduled_windows == result.available_windows == result.submitted_windows == (2, 1)


def test_missing_and_empirical_windows_cannot_spend_a_neighbors_weight():
    fleet = ScheduledFleetMonitor(model_weights=[1], window_weights=[[0.5, 0.5]])
    empirical = PeriodMonitor(PeriodCalibration([0] * 99, horizon=1, level=0.025))
    empirical.observe(10)
    assert empirical.result().tail == 0.01
    assert not fleet.submit_period(0, 0, empirical.result())
    assert fleet.result().p_value is None
    assert not fleet.submit(0, 1, p_value=0.04)
    result = fleet.result()
    assert result.p_value == 0.08
    assert result.submitted_windows == (2,)
    assert result.available_windows == (1,)
    assert result.alerts == ()


@pytest.mark.parametrize(
    ("models", "windows"),
    [
        ([], []),
        ([0.6, 0.5], [[1], [1]]),
        ([1, 2**-54], [[1], [1]]),
        ([1], [[]]),
        ([1], [[1, 1]]),
        ([1], [[float("nan")]]),
        ([1, 0], [[1], [1]]),
    ],
)
def test_invalid_weights_are_rejected(models, windows):
    with pytest.raises(ValueError, match="budget weights"):
        ScheduledFleetMonitor(model_weights=models, window_weights=windows)


def test_invalid_submissions_and_duplicates_leave_the_state_unchanged():
    fleet = ScheduledFleetMonitor(model_weights=[1], window_weights=[[1]])
    initial = fleet.result()
    with pytest.raises(ValueError, match="outside the schedule"):
        fleet.submit(-1, 0, p_value=0)
    with pytest.raises(ValueError, match="between zero and one"):
        fleet.submit(0, 0, p_value=float("nan"))
    assert fleet.result() == initial
    assert not fleet.submit(0, 0, p_value=None)
    with pytest.raises(ValueError, match="already submitted"):
        fleet.submit(0, 0, p_value=0)
    assert fleet.result().p_value is None


@pytest.mark.parametrize(
    ("level", "model_weight", "window_weight", "cutoff"),
    [(0.0375, 0.7, 0.6, 0.01575), (0.05, 0.7, 0.8, 0.028), (0.05, Fraction(1, 3), 1, 0.016666666666666666)],
)
def test_cutoff_and_reported_p_agree_on_each_side_of_discrete_boundary(level, model_weight, window_weight, cutoff):
    for p_value, passes in ((cutoff, True), (nextafter(cutoff, inf), False)):
        fleet = ScheduledFleetMonitor(model_weights=[model_weight], window_weights=[[window_weight]], level=level)
        assert fleet.window_level(0, 0) == cutoff
        assert fleet.submit(0, 0, p_value=p_value) is passes
        assert (fleet.result().p_value <= level) is passes


@pytest.mark.parametrize("mixed", [False, True])
def test_finite_uniform_roles_respect_false_count_under_dependence(mixed):
    false_counts = 0
    for rank in range(1, 401):
        fleet = ScheduledFleetMonitor(model_weights=[0.5, 0.25, 0.25], window_weights=[[0.5, 0.5], [1], [1]])
        p = rank / 400
        fleet.submit(1, 0, p_value=(401 - rank) / 400)
        fleet.submit(0, 1, p_value=(401 - rank) / 400)
        fleet.submit(2, 0, p_value=0.0 if mixed else p)
        fleet.submit(0, 0, p_value=p)
        result = fleet.result()
        assert bool(result.alerts) == (result.p_value <= 0.05)
        false_counts += sum(not mixed or model != 2 for model in result.alerts)
    assert false_counts == (15 if mixed else 20)
