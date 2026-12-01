from benchmark_cost import (
    METHODS,
    build_annotation,
    build_threshold,
    check_paths,
    metrics,
    online_annotation,
    online_threshold,
)


def test_frozen_calibration_keeps_empty_reference_period_and_strict_ties():
    bank = ((0.0, 1.0, 0.1, 0.5), (2.0, 0.0, 1.0, 0.0), (0.0, 2.0, 0.0, 0.0))
    calibration = build_annotation(bank, 1.0, 0.25)
    cutoff = build_threshold(bank, 1.0, 0.25)
    assert calibration.maxima == (-1.0, 2.0, 2.0)
    assert calibration.threshold == cutoff == 2.0
    path = (1.0, 2.0, 3.0, 0.0)
    assert online_annotation(path, 1.0, calibration) == (
        (False, None, 1.0, None),
        (True, 0.75, 0.75, None),
        (True, 0.25, 0.25, 3),
        (False, None, 0.25, 3),
    )
    assert online_threshold(path, 1.0, cutoff) == 3
    assert check_paths((path, bank[0]), 1.0, calibration, cutoff) == {
        "current_rank_lookups": 2,
        "running_rank_lookups": 3,
        "empty_query_periods": 1,
    }


def test_current_rank_is_not_running_minimum_and_empty_does_not_inherit_state():
    calibration = build_annotation(((0.0, 2.0, 0.0, 0.0),), 1.0, 0.5)
    assert online_annotation((3.0, 2.0, 1.0, 1.0), 1.0, calibration)[1] == (True, 1.0, 0.5, 1)
    assert online_annotation((0.0, 1.0, 0.0, 1.0), 1.0, calibration) == ((False, None, 1.0, None),) * 4


def test_normalization_and_paired_wall_difference_use_declared_denominators():
    value = {
        "builds_per_sample": 2,
        "periods_per_online_sample": 4,
        "rounds": [
            {
                "samples": {
                    method: {"wall_ns": wall + (4000 if method == "online_annotation" else 0), "process_ns": 2000}
                    for method in METHODS
                }
            }
            for wall in (4000, 8000, 12000)
        ],
    }
    report = metrics(value)
    assert report["build_annotation"]["wall"] == {"min": 2.0, "median": 4.0, "max": 6.0}
    assert report["online_annotation"]["process"]["median"] == 0.5
    assert report["annotation_minus_threshold_wall_us_per_period"] == {"min": 1.0, "median": 1.0, "max": 1.0}
