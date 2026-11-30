"""Check conditional qualification and deliberately descriptive cohorts."""

from math import isclose

import pytest
from scipy.stats import binom

from fleetcal import AlertCohort, audit_alert_budget


def family(periods, global_counts=(0, 0), mixed=(0, 0)):
    return {
        "global": AlertCohort(periods, global_counts),
        "first": AlertCohort(periods, (mixed[0], None)),
        "second": AlertCohort(periods, (None, mixed[1])),
    }


def test_sparse_family_crosses_best_case_at_174_for_four_cells():
    low = audit_alert_budget(family(173), (0.025, 0.025), basis="iid_fixed_policy")
    high = audit_alert_budget(family(174), (0.025, 0.025), basis="iid_fixed_policy")
    assert low.status == "insufficient_periods"
    assert high.status == "confirmed"
    assert all(c.minimum_periods_with_no_alerts == 174 for c in high.cohorts)
    assert high.cohorts[0].park_upper < 0.05
    assert high.cohorts[1].address_upper[1] is None


def test_a_mixed_cohort_can_fail_when_global_satisfies_the_budget():
    result = audit_alert_budget(family(600, (3, 4), (3, 20)), (0.025, 0.025), basis="iid_fixed_policy")
    assert result.status == "not_confirmed"
    assert result.cohorts[0].park_upper < 0.05
    last = result.cohorts[2]
    assert isclose(last.mean_false_addresses, 20 / 600)
    assert isclose(binom.cdf(20, 600, last.address_upper[1]), result.cell_error, rel_tol=1e-9)


def test_archived_counts_are_descriptive_unless_independence_is_established():
    result = audit_alert_budget({"jul-sep": AlertCohort(63, (0, 1))}, (0.025, 0.025))
    assert result.status == "descriptive"
    (cohort,) = result.cohorts
    assert cohort.minimum_periods_with_no_alerts == 146
    assert cohort.mean_false_addresses == 1 / 63
    assert cohort.address_upper == (None, None)
    assert cohort.park_upper is None


def test_zero_periods_and_invalid_counts_are_distinct():
    result = audit_alert_budget({"zero": AlertCohort(0, (0, None))}, (0.025, 0.025), basis="iid_fixed_policy")
    assert result.status == "insufficient_periods"
    assert result.cohorts[0].mean_false_addresses is None
    assert result.cohorts[0].address_upper == (1.0, None)
    with pytest.raises(ValueError, match="cohort size"):
        audit_alert_budget({"bad": AlertCohort(2, (0, 3))}, (0.025, 0.025))
    with pytest.raises(ValueError, match="sum"):
        audit_alert_budget(family(600), (0.025, 0.03))
    with pytest.raises(ValueError, match="healthy"):
        audit_alert_budget({"bad": AlertCohort(2, (None, None))}, (0.025, 0.025))


def test_numerical_boundaries_do_not_certify_a_risk_above_budget():
    for periods, count, level in ((59, 0, 0.049507609888226924), (98, 1, 0.047491903920603436)):
        cohort = {"boundary": AlertCohort(periods, (count,))}
        result = audit_alert_budget(cohort, (level,), basis="iid_fixed_policy")
        assert result.status != "confirmed"
    small_confidence = audit_alert_budget(
        {"one": AlertCohort(1, (0,))}, (1e-20,), confidence=1e-17, basis="iid_fixed_policy"
    )
    assert small_confidence.status == "insufficient_periods"


def test_budget_sum_and_rare_planning_level_do_not_round_down():
    from math import nextafter

    with pytest.raises(ValueError, match="sum"):
        audit_alert_budget(family(174), (0.025, nextafter(0.025, 1)))
    result = audit_alert_budget(family(0), (1e-18, 0.025))
    assert result.cohorts[0].minimum_periods_with_no_alerts == 4382026634673880409


def test_exact_equality_does_not_add_a_period_to_the_minimum():
    result = audit_alert_budget(
        {"one": AlertCohort(8, (0,))},
        (0.5,),
        fleet_budget=0.5,
        confidence=0.99609375,
        basis="iid_fixed_policy",
    )
    assert result.status == "confirmed"
    assert result.cohorts[0].minimum_periods_with_no_alerts == 8
