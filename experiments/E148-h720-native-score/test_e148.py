import math

import numpy as np
import pytest
from kernel import chunk_mae, decisions
from run import read_config, reject_constant, unique_object

from fleetcal import CandidateCalibration, PeriodCalibration, PeriodMonitor
from fleetcal.period import empirical_tail, strict_threshold


def test_reg_config_and_strict_json():
    assert read_config()["bank_paths"] == 299
    with pytest.raises(ValueError, match="duplicate"):
        unique_object([("fit", 1), ("fit", 2)])
    with pytest.raises(ValueError, match="invalid JSON"):
        reject_constant("NaN")


def test_flags_rank_and_strict_threshold_at_ties():
    config = read_config()
    bank = np.full((1, 299), -np.inf)
    bank[0, -1] = 2.0
    query = np.ones((1, 30))
    query[0, :3] = [1.25, 2.0, 2.01]
    data = {"upper": np.array([1.0]), "bank_flags_max": bank, "bank_mae_mean_max": np.array([2.0]), "query": query}
    calibration = CandidateCalibration([[]] * 298 + [[2.0]], basis="exchangeable_periods")
    assert calibration.reference_periods == 299
    assert calibration.support(0.005).period_reachable
    monitor = calibration.start_period()
    public_ranks = [monitor.on_flag(value).period_pvalue for value in query[0, :3]]
    assert public_ranks == [2 / 300, 2 / 300, 1 / 300]
    threshold = strict_threshold(bank[0], 0.005)
    assert threshold == 2.0
    assert [empirical_tail(bank[0], value) for value in query[0, :3]] == public_ranks
    actual = decisions(data, "query", config)
    assert {name: value.item() for name, value in actual.items()} == {
        "native": 24,
        "rank": 72,
        "threshold": 72,
        "mean": 0,
    }
    assert not calibration.support(0.0005).period_reachable
    assert math.isinf(strict_threshold(bank[0], 0.0005))
    finite_bank = PeriodCalibration([2.0] * 299, horizon=30, level=0.0005)
    assert PeriodMonitor(finite_bank).result().status == "insufficient_reference"


def test_all_empty_bank_still_requires_native_flag():
    config = read_config()
    bank = np.full((2, 299), -np.inf)
    query = np.ones((2, 30))
    query[1, -1] = 1.1
    data = {"upper": np.ones(2), "bank_flags_max": bank, "bank_mae_mean_max": np.ones(2), "query": query}
    calibration = CandidateCalibration([[]] * 299, basis="exchangeable_periods")
    assert calibration.score_candidate(1, 1.1).period_pvalue == 1 / 300
    assert empirical_tail(bank[0], -math.inf) == 1.0
    assert strict_threshold(bank[0], 0.005) == -math.inf
    assert decisions(data, "query", config)["rank"].tolist() == [0, 720]


def test_incomplete_paths_are_not_empty_flags_paths():
    for path in (np.zeros(719), np.full(720, np.nan)):
        with pytest.raises(ValueError, match="complete finite"):
            chunk_mae(path, 720, 24)
    calibration = PeriodCalibration([0.5] * 299, horizon=30, level=0.005, minimum_observations=30)
    monitor = PeriodMonitor(calibration)
    for _ in range(29):
        assert not monitor.observe(0.0)
    assert monitor.result().status == "observing"
    assert not monitor.observe(None)
    assert monitor.result().status == "insufficient_observations"
