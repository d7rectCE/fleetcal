from dataclasses import asdict
from math import inf, nextafter

import pytest

from fleetcal import PeriodCalibration, PeriodMonitor


def test_strict_ties_and_latched_alarm_after_observed_coverage():
    monitor = PeriodMonitor(PeriodCalibration([8, 2, 8, 6], horizon=5, level=0.4, minimum_observations=3))
    assert monitor.calibration.threshold == 8
    assert not monitor.observe(8)
    assert monitor.result().tail == 0.6
    assert not monitor.observe(9)
    assert monitor.result().crossing_at == 2
    assert monitor.result().alarm_at is None
    assert not monitor.observe(None)
    assert monitor.observe(-1)
    assert not monitor.observe(9)
    assert monitor.result().status == "alarm"
    assert monitor.result().alarm_at == 4
    with pytest.raises(RuntimeError):
        monitor.observe(None)
    monitor.reset()
    assert monitor.result().elapsed == 0


def test_resolution_and_data_quality_have_separate_statuses():
    unresolved = PeriodMonitor(PeriodCalibration([1, 2, 3], horizon=2, level=0.05))
    assert not unresolved.observe(100)
    assert unresolved.result().status == "insufficient_reference"
    assert unresolved.result().tail == 0.25

    low_support = PeriodMonitor(PeriodCalibration([1, 2, 3], horizon=2, level=0.25, minimum_observations=2))
    assert not low_support.observe(100)
    assert not low_support.observe(None)
    assert low_support.result().status == "insufficient_observations"
    assert low_support.result().crossing_at == 1


def test_output_invariant_under_strictly_increasing_score_transform():
    scores = [None, -2.0, -1.0, 3.0, 2.0]
    ref = [-4, -2, -2, -1, 2, 3]
    moved = lambda x: 3 * x + 5
    old = PeriodMonitor(PeriodCalibration(ref, horizon=5, level=2 / 7))
    new = PeriodMonitor(PeriodCalibration(map(moved, ref), horizon=5, level=2 / 7))
    for score in scores:
        assert old.observe(score) == new.observe(None if score is None else moved(score))
        assert asdict(old.result()) == asdict(new.result())
    assert old.result().status == "alarm"


def test_bad_score_does_not_advance_tick():
    monitor = PeriodMonitor(PeriodCalibration([1, 2], horizon=1, level=1 / 3))
    with pytest.raises(ValueError, match="finite"):
        monitor.observe(float("nan"))
    assert monitor.result().elapsed == 0
    assert not monitor.observe(1)
    assert monitor.result().status == "no_alarm"


def test_physical_score_limit_distinguishes_ties_from_short_history():
    bank = PeriodCalibration([0] * 37 + [1, 1], horizon=2, level=0.05, score_upper_bound=1)
    assert bank.rank_floor == 1 / 40
    assert bank.minimum_tail == 3 / 40
    monitor = PeriodMonitor(bank)
    assert monitor.result().status == "unreachable_threshold"
    with pytest.raises(ValueError, match="score_upper_bound"):
        monitor.observe(1.01)
    with pytest.raises(ValueError, match="score_upper_bound"):
        bank.tails(1.01)
    assert monitor.result().elapsed == 0
    assert not monitor.observe(1)
    assert monitor.result().tail == 3 / 40
    short = PeriodCalibration([0] * 17, horizon=2, level=0.05, score_upper_bound=1)
    assert PeriodMonitor(short).result().status == "insufficient_reference"
    reachable = PeriodCalibration([0] * 38 + [1], horizon=2, level=0.05, score_upper_bound=1)
    assert PeriodMonitor(reachable).observe(1)
    with pytest.raises(ValueError, match="score_upper_bound"):
        PeriodCalibration([1.1], horizon=2, level=0.05, score_upper_bound=1)


def test_conditional_adjustment_support_ties_and_cutoff_equivalence():
    ref = [float(i // 2) for i in range(118)]
    rank = PeriodCalibration(ref, horizon=1, level=0.05)
    conditional = PeriodCalibration(ref, horizon=1, level=0.05, calibration_delta=0.05)
    assert conditional.threshold > rank.threshold
    assert conditional.minimum_tail == pytest.approx(1 - 0.05 ** (1 / 59))
    for x in (-1, 48, 57, 58, 58.5, 59):
        online = PeriodMonitor(conditional)
        alert = online.observe(x)
        output = online.result()
        assert alert == (output.tail <= conditional.level)
        assert output.tail >= output.rank_tail
        assert output.rank_tail == rank.tails(x)[0]
    unresolved = PeriodCalibration(ref[:-1], horizon=1, level=0.05, calibration_delta=0.05)
    assert PeriodMonitor(unresolved).result().status == "insufficient_reference"


def test_large_calibration_delta_does_not_deflate_marginal_rank():
    config = PeriodCalibration(range(100), horizon=1, level=0.05, calibration_delta=0.95)
    assert config.minimum_tail == 1 / 101
    with pytest.raises(ValueError, match="calibration_delta"):
        PeriodCalibration(range(100), horizon=1, level=0.05, calibration_delta=1.0)


def test_replacement_allowance_preserves_rank_and_accounts_for_ties():
    clean = PeriodCalibration(range(39), horizon=2, level=0.05, null_basis="exchangeable_maxima")
    guarded = PeriodCalibration(
        [*range(38), -1], horizon=2, level=0.05, null_basis="exchangeable_maxima", maximum_replacements=1
    )
    assert guarded.rank_floor == 2 / 40
    for value in (-2, 0, 36, 37, 37.5, 38, 39):
        monitor = PeriodMonitor(guarded)
        assert not monitor.observe(-2)
        alarm = monitor.observe(value)
        result = monitor.result()
        assert result.p_value >= clean.tails(value)[0]
        assert alarm == (result.p_value <= 0.05)
        assert result.maximum_replacements == 1
    assert guarded.tails(38) == (0.05, 0.025)
    assert guarded.tails(-2) == (1.0, 1.0)
    assert guarded.tails(37) == (0.075, 0.05)


def test_replacement_allowance_limits_resolution_and_preserves_empirical_scope():
    too_short = PeriodMonitor(PeriodCalibration(range(38), horizon=1, level=0.05, maximum_replacements=1))
    assert not too_short.observe(100)
    assert too_short.result().status == "insufficient_reference"
    assert too_short.result().p_value is None
    capped = PeriodCalibration([0] * 38 + [1], horizon=1, level=0.05, maximum_replacements=1, score_upper_bound=1)
    assert capped.minimum_tail == 3 / 40
    assert PeriodMonitor(capped).result().status == "unreachable_threshold"
    with pytest.raises(ValueError, match="maximum_replacements"):
        PeriodCalibration([1], horizon=1, level=0.05, maximum_replacements=2)
    with pytest.raises(ValueError, match="calibration_delta"):
        PeriodCalibration([1], horizon=1, level=0.05, maximum_replacements=1, calibration_delta=0.05)


def test_weighted_ranks_preserve_pairs_and_ties_with_authorized_null():
    level = nextafter(2 / 9, 1.0)
    calibration = PeriodCalibration(
        [3, 1, 3, 2],
        horizon=2,
        level=level,
        reference_weights=[4, 2, 1, 0],
        test_weight=2,
        null_basis="weighted_exchangeable_maxima",
    )
    assert calibration.reference_weights == (2, 0, 1, 4)
    assert calibration.threshold == 3
    assert calibration.tails(3) == pytest.approx((7 / 9, 3 / 5))
    monitor = PeriodMonitor(calibration)
    assert not monitor.observe(3)
    assert monitor.observe(4)
    result = monitor.result()
    assert result.p_value == level
    assert result.rank_tail == 1 / 5
    assert result.alarm_at == 2


def test_weighted_rank_distinguishes_empirical_tail_and_unreachable_levels():
    calibration = PeriodCalibration([0, 1], horizon=1, level=0.05, reference_weights=[1, 1], test_weight=4)
    monitor = PeriodMonitor(calibration)
    assert not monitor.observe(2)
    assert monitor.result().tail == pytest.approx(4 / 6)
    assert monitor.result().p_value is None
    assert monitor.result().status == "insufficient_reference"
    capped = PeriodCalibration(
        [0, 1], horizon=1, level=0.25, reference_weights=[3, 4], test_weight=1, score_upper_bound=1
    )
    assert capped.rank_floor == 1 / 8
    assert capped.minimum_tail == 5 / 8
    assert PeriodMonitor(capped).result().status == "unreachable_threshold"
    assert PeriodCalibration([1], horizon=1, level=0.05, reference_weights=[1e308], test_weight=5e-324).rank_floor > 0


def test_weighted_rank_rounds_up_before_checking_threshold():
    calibration = PeriodCalibration([0], horizon=1, level=0.5, reference_weights=[1], test_weight=nextafter(1.0, inf))
    assert calibration.rank_floor == nextafter(0.5, 1.0)
    monitor = PeriodMonitor(calibration)
    assert not monitor.observe(1)
    assert monitor.result().status == "insufficient_reference"


@pytest.mark.parametrize(
    "options",
    [
        {"reference_weights": [1, 2]},
        {"test_weight": 1},
        {"reference_weights": [1], "test_weight": 1},
        {"reference_weights": [1, -1], "test_weight": 1},
        {"reference_weights": [1, 1], "test_weight": 0},
        {"reference_weights": [1, 1], "test_weight": float("inf")},
        {"reference_weights": [1, 1], "test_weight": 1, "null_basis": "iid_maxima"},
        {"reference_weights": [1, 1], "test_weight": 1, "calibration_delta": 0.05},
        {"reference_weights": [1, 1], "test_weight": 1, "maximum_replacements": 1},
        {"null_basis": "weighted_exchangeable_maxima"},
    ],
)
def test_inconsistent_weighted_rank_configuration_rejected(options):
    with pytest.raises(ValueError):
        PeriodCalibration([1, 2], horizon=1, level=0.05, **options)


@pytest.mark.parametrize(
    "basis, delta, scope",
    [
        ("empirical", None, "empirical"),
        ("exchangeable_maxima", None, "marginal"),
        ("exchangeable_maxima", 0.05, "marginal"),
        ("iid_maxima", 0.05, "calibration_conditional"),
    ],
)
def test_result_distinguishes_rank_from_p_value(basis, delta, scope):
    config = PeriodCalibration(
        range(120), horizon=2, level=0.05, minimum_observations=2, null_basis=basis, calibration_delta=delta
    )
    monitor = PeriodMonitor(config)
    assert not monitor.observe(200)
    assert monitor.result().p_value is None
    assert monitor.observe(200)
    decision = monitor.result()
    assert decision.calibration_scope == scope
    assert decision.p_value == (decision.tail if scope != "empirical" else None)
