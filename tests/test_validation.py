from dataclasses import replace
from datetime import date, timedelta

import pytest

from fleetcal import CandidateCalibration, ValidationDay, validate_transfer


def test_support_counts_ties_positions_and_missing_without_confusing_a_sample_maximum_with_a_bound():
    cal = CandidateCalibration([[], [None, 2], [2, 2], [-4]])
    limited = cal.support(0.5, ordinal=2, score_ceiling=2)
    assert (limited.reference_periods, limited.periods_with_scores, limited.scored_flags) == (4, 3, 4)
    assert (limited.matching_periods, limited.flags_at_ceiling, limited.periods_at_ceiling) == (2, 3, 2)
    assert limited.period_floor == 0.6 and limited.candidate_floor == 1
    assert not limited.period_reachable and not limited.candidate_reachable
    unbounded = cal.support(0.2)
    assert unbounded.period_reachable and unbounded.flags_at_ceiling is None
    rare = cal.support(0.05, ordinal=5)
    assert rare.matching_periods == 0 and rare.candidate_floor == 1
    with pytest.raises(ValueError):
        cal.support(0.05, score_ceiling=1)


REF = {date(2020, 1, 1) + timedelta(days=i): [2] for i in range(20)}
DAY = ValidationDay(
    date(2021, 1, 1), ("observed", "unsupported", "observed", "observed"), True, {0: 3, 1: None, 3: 8}, (2,), ((2, 4),)
)


def test_evaluation_counts_first_publication_and_missing_support():
    quiet = replace(
        DAY,
        day=DAY.day + timedelta(days=1),
        slots=("missing",) * 4,
        normal_proxy=False,
        flags={},
        baseline_flags=(),
        episodes=(),
    )
    audit = validate_transfer(REF, [DAY, quiet])
    first = audit.days[0]
    assert (first.first_alert, first.baseline_alert, first.native_opportunities, first.hits, first.baseline_hits) == (
        0,
        2,
        1,
        0,
        1,
    )
    assert (first.scored, first.candidates, first.unsupported, audit.days[1].missing) == (2, 3, 1, 4)
    assert audit.normal_days == 1 and audit.normal_alert_days == 1
    assert audit.normal_rate_interval is None and not audit.supported_gain


@pytest.mark.parametrize(
    "changes",
    [
        {"day": date(2020, 1, 20)},
        {"flags": {4: 1}},
        {"flags": {1: 3}},
        {"baseline_flags": (0, 0)},
        {"episodes": ((2, 4), (3, 4))},
        {"slots": ("missing",) * 4},
        {"slots": ("invalid",) * 4},
    ],
)
def test_incompatible_inputs_fail(changes):
    with pytest.raises(ValueError):
        validate_transfer(REF, [replace(DAY, **changes)])


def test_ceiling_checks_late_scores_and_nonconsecutive_holdout():
    with pytest.raises(ValueError):
        validate_transfer(REF, [DAY], score_ceiling=5)
    with pytest.raises(ValueError):
        validate_transfer(REF, [DAY, replace(DAY, day=DAY.day + timedelta(days=2))])


def test_paired_bootstrap_is_reproducible_and_does_not_claim_gain_when_burdens_differ():
    days = [
        replace(DAY, day=DAY.day + timedelta(days=i), flags={0: 3} if i % 3 else {}, baseline_flags=())
        for i in range(60)
    ]
    v = validate_transfer(REF, days, block_days=2, resamples=200)
    assert v == validate_transfer(REF, days, block_days=2, resamples=200)
    assert v.burden_difference_interval[0] > 0.01 and not v.comparable_burden


def test_same_counts_on_different_episodes_are_not_retention():
    changed = replace(DAY, slots=("observed",) * 4, flags={0: 1, 3: 4}, episodes=((0, 1), (2, 4)))
    row = validate_transfer(REF, [changed]).days[0]
    assert (row.native_first_hits, row.hits, row.retained_first_hits) == (1, 1, 0)
    same = replace(changed, flags={0: 3, 3: 4})
    assert validate_transfer(REF, [same]).days[0].retained_first_hits == 1


@pytest.mark.parametrize("value", [2, "false", None])
def test_proxy_is_boolean(value):
    with pytest.raises(TypeError, match="boolean"):
        validate_transfer(REF, [replace(DAY, normal_proxy=value)])
