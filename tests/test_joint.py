import pytest

from fleetcal import JointScore, PeriodCalibration, PeriodMonitor


@pytest.mark.parametrize("aggregation", ["max", "mean_positive"])
def test_group_requires_complete_ticks_and_reuses_period_result(aggregation):
    joint = JointScore([[3, 300], [4, 400], [5, 500]], aggregation=aggregation)
    monitor = PeriodMonitor(PeriodCalibration([0.0, 1.0, 2.0], horizon=4, level=0.25, minimum_observations=2))
    first = joint.observe([4, 400])
    assert first == 0
    assert not monitor.observe(first)
    assert not monitor.observe(joint.observe([10000, None]))
    assert not monitor.observe(joint.observe([4, 400]))
    assert monitor.result().observations == 2
    assert monitor.observe(joint.observe([8, 800]))
    assert monitor.result().status == "alarm"
    assert monitor.result().tail == 0.25
    joint.reset()
    assert joint.observe([4, 400]) == 0


def test_group_agrees_for_a_rescaling_above_the_floor():
    reference = [[1, 100], [3, 120], [5, 140]]
    first = JointScore(reference, aggregation="mean_positive")
    other = JointScore([[2 * a + 8, b] for a, b in reference], aggregation="mean_positive")
    for a, b in [(0, 101), (5, 140), (9, 105)]:
        assert first.observe([a, b]) == pytest.approx(other.observe([2 * a + 8, b]))
    with pytest.raises(ValueError, match="slot"):
        first.observe([3])
