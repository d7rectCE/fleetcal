"""The selected-flag and calendar tails have distinct denominators."""

import pytest

from fleetcal import CandidateCalibration


def test_selected_position_with_ties_empty_days_and_missing_first_score():
    cal = CandidateCalibration([[], [-4.0, 5.0], [None, 5.0], [2.0]], basis="exchangeable_periods")
    monitor = cal.start_period()
    first = monitor.on_flag(None)
    assert first.status == "missing_score"
    second = monitor.on_flag(5.0)
    assert (second.ordinal, second.matching_periods) == (2, 2)
    assert second.candidate_pvalue == 1
    assert second.period_pvalue == 3 / 5
    third = monitor.on_flag(10.0)
    assert third.candidate_pvalue == 1 and third.period_pvalue == 1 / 5
    assert third.status == "no_matching_flags"
    assert cal.start_period().on_flag(-9).period_pvalue == 4 / 5


def test_exhaustive_random_test_role_for_conditional_and_period_risk():
    periods = [[], [None, 7], [-2, 8], [10], [9, 4], [4, 2], [3, 3], [], [3, None], [2]]
    records = []
    for i, path in enumerate(periods):
        cal = CandidateCalibration(periods[:i] + periods[i + 1 :], basis="exchangeable_periods")
        records.append([cal.score_candidate(j, s) for j, s in enumerate(path, 1) if s is not None])
    for q in (0.1, 0.25, 0.5, 0.75):
        assert sum(any(r.period_pvalue <= q for r in row) for row in records) / len(periods) <= q
        for j in (1, 2):
            selected = [r for row in records for r in row if r.ordinal == j]
            assert sum(r.candidate_pvalue <= q for r in selected) / len(selected) <= q


@pytest.mark.parametrize("basis", ["empirical", "fitted_model"])
def test_no_unverified_pvalue_and_bad_input_does_not_consume_flag(basis):
    monitor = CandidateCalibration([[], []], basis=basis).start_period()
    with pytest.raises(ValueError):
        monitor.on_flag(float("nan"))
    item = monitor.on_flag(-100)
    assert item.ordinal == 1 and item.period_tail == 1 / 3
    assert item.candidate_pvalue is None and item.period_pvalue is None
    with pytest.raises(ValueError):
        CandidateCalibration([])
    with pytest.raises(ValueError):
        CandidateCalibration([[float("inf")]])
