"""Focused logic tests for E147 benchmark policy helpers."""

from __future__ import annotations

import math

import benchmark
import numpy as np
import pytest
from scipy.stats import beta, binom


def _plus_one_rejects(calibration: np.ndarray, values: np.ndarray, q: float) -> np.ndarray:
    """Independent conservative empirical-tail decision, including ties."""
    return np.array([(1 + np.count_nonzero(calibration >= value)) / (len(calibration) + 1) <= q for value in values])


@pytest.mark.parametrize(
    ("maxima", "q", "queries"),
    [
        (np.array([-np.inf, -np.inf, 0.0, 0.0, 2.0]), 0.5, np.array([-np.inf, -1.0, 0.0, 1.0, 2.0, 3.0])),
        (np.array([-np.inf, -3.0, -3.0, 1.0, 4.0]), 1 / 3, np.array([-np.inf, -3.0, -2.0, 1.0, 4.0, 5.0])),
        (np.array([-np.inf, 0.0, 1.0]), 0.01, np.array([-np.inf, 0.0, 1.0, 2.0])),
    ],
)
def test_period_rank_threshold_matches_independent_plus_one_tail(
    maxima: np.ndarray, q: float, queries: np.ndarray
) -> None:
    threshold, floor = benchmark.cutoff(maxima, q, "period_rank")
    assert floor == pytest.approx(1 / (len(maxima) + 1))
    assert np.array_equal(queries > threshold, _plus_one_rejects(maxima, queries, q))
    simple, simple_floor = benchmark.cutoff(maxima, q, "simple_threshold")
    assert simple == threshold
    assert simple_floor == floor


def test_wilks_boundary_is_reachable_at_59_but_not_58() -> None:
    q = delta = 0.05
    assert binom.cdf(0, 59, q) <= delta
    assert binom.cdf(0, 58, q) > delta
    assert benchmark.wilks_rank(59, q, delta) == 1
    assert benchmark.wilks_rank(58, q, delta) == 0
    values = np.arange(59, dtype=float)
    assert benchmark.cutoff(values, q, "wilks", delta)[0] == 58.0
    assert math.isinf(benchmark.cutoff(values[:-1], q, "wilks", delta)[0])


def test_bates_simes_boundary_is_reachable_at_118_but_not_117() -> None:
    q = delta = 0.05
    rank_118 = np.count_nonzero(np.asarray(benchmark.conditional_rank_bounds(118, delta)) <= q)
    rank_117 = np.count_nonzero(np.asarray(benchmark.conditional_rank_bounds(117, delta)) <= q)
    assert rank_118 == 1
    assert rank_117 == 0
    assert benchmark.cutoff(np.arange(118, dtype=float), q, "bates_simes", delta)[0] == 117.0
    assert math.isinf(benchmark.cutoff(np.arange(117, dtype=float), q, "bates_simes", delta)[0])


@pytest.mark.parametrize("method", ["period_rank", "simple_threshold", "bates_simes", "wilks", "model_replay"])
def test_underresolved_calibration_returns_infinite_cutoff(method: str) -> None:
    cut, _ = benchmark.cutoff(np.array([-np.inf, 0.2, 1.0]), 0.05, method)
    assert math.isinf(cut) and cut > 0


def test_native_comparator_is_explicit_for_each_detector() -> None:
    scores = np.array([[0.1, 0.1000000000001, 0.05], [0.1, 0.05, 0.2]])
    assert np.array_equal(
        benchmark.maxima(scores, 0.1, "native_flags", inclusive=True), np.array([0.1000000000001, 0.2])
    )
    assert np.array_equal(
        benchmark.first_crossings(scores, 0.05, 0.1, "native_flags", inclusive=True), np.array([0, 0])
    )
    assert np.array_equal(
        benchmark.maxima(scores, 0.1, "native_flags", inclusive=False), np.array([0.1000000000001, 0.2])
    )
    assert np.array_equal(
        benchmark.first_crossings(scores, 0.05, 0.1, "native_flags", inclusive=False), np.array([1, 2])
    )


@pytest.mark.parametrize("bad", [np.array([[0.1, np.nan]]), np.array([[0.1, np.inf]])])
def test_maxima_rejects_incomplete_or_infinite_scores(bad: np.ndarray) -> None:
    with pytest.raises(ValueError, match="incomplete score path"):
        benchmark.maxima(bad, 0.1, "all_chunks")


def test_rate_record_uses_one_sided_clopper_pearson_and_expected_status() -> None:
    values = np.array([True, False, False, False])
    result = benchmark.rate_record(values, q=0.5)
    assert result == {
        "count": 1,
        "n": 4,
        "rate": 0.25,
        "lower95": pytest.approx(beta.ppf(0.05, 1, 4)),
        "upper95": pytest.approx(beta.isf(0.05, 2, 3)),
        "fixed_bank_status": "inconclusive",
    }
    assert benchmark.rate_record(np.zeros(1000, dtype=bool), q=0.05)["fixed_bank_status"] == "within_fixed_bank_bound"
    assert benchmark.rate_record(np.ones(10, dtype=bool), q=0.05)["fixed_bank_status"] == "above_fixed_bank_bound"


def test_first_crossings_respect_strict_calibration_and_native_gate() -> None:
    scores = np.array([[0.1, 0.2, 0.3], [0.05, 0.1, 0.1], [0.3, 0.2, 0.1]])
    assert np.array_equal(benchmark.first_crossings(scores, 0.1, 0.1, "all_chunks"), np.array([1, -1, 0]))
    assert np.array_equal(benchmark.first_crossings(scores, 0.1, 0.1, "native_flags"), np.array([1, -1, 0]))
    assert np.array_equal(benchmark.first_crossings(scores, 0.2, 0.1, "native_flags"), np.array([2, -1, 0]))
