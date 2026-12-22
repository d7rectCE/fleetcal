"""Frozen gates, exact decisions and incomplete denominators in E240."""

from copy import deepcopy

import pytest
from field_report import aggregate, classify, report, summary_of
from policies import episode
from preflight import history
from reconcile import below, decision_check, publication_check
from schedule import CALENDAR, RIGHTS, N, join


def test_cutpoints():
    assert classify(5, 5) == "insufficient_coverage"
    assert classify(6, 4) == "met"
    assert classify(8, 3) == "not_met"
    assert below("1/2000") and not below("1/1999")
    assert below("1" + "0" * 4800 + "/2" + "0" * 4803)
    with pytest.raises(ValueError):
        below("0/2000")


@pytest.mark.parametrize("k", [0, 1, 2])
def test_three_grids(k):
    day, records = history(k)
    grid, cov = join(day, records)
    assert publication_check(day, grid, reversed(records)) == 3 * N
    result = episode(grid, cov)
    checks = decision_check(result, grid)
    assert checks["rational_fixed"] == (2 if k < 2 else 0)
    assert checks["first_decisions"] == 28
    assert result["primary"]["success"] == (k == 0)
    assert result["quality"]["early"]["different_bits"] == 0
    assert result["quality"]["post"]["different_bits"] == (192 if k < 2 else 0)
    corrupted = deepcopy(result)
    corrupted["arms"]["switched"]["planned"]["decisions"]["or"]["tick"] = 145
    with pytest.raises(ValueError, match="first issue"):
        decision_check(corrupted, grid)
    grid[0]["far"]["published"] = grid[0]["now"]["published"]
    with pytest.raises(ValueError, match="wrong selected timestamp"):
        publication_check(day, grid, records)


def test_missing_reference_is_not_a_negative_decision():
    cases = []
    for d in CALENDAR:
        grid, cov = join(d, [])
        c = episode(grid, cov)
        assert not decision_check(c, grid)["first_decisions"]
        cases.append(summary_of(c))
    s = aggregate(cases)
    assert s["available_T"] == s["complete_H"] == 0
    assert s["policies"]["planned"]["or"]["current"]["first"]["incomplete"] == 8
    assert s["conditions"]["no_current"] == 0
    assert s["verdict"] == "insufficient_coverage"
    s["inputs"] = {"protocol": "x", "cache_index": "z", "responses": 512}
    assert RIGHTS in report(s).decode()


def test_source_and_arrival_are_separate():
    day, records = history(0)
    grid, cov = join(day, records)
    a = grid[864]["actual"]["published"]
    assert a == grid[865]["available"] == grid[866]["available"]
    assert a > grid[865]["actual"]["published"]
    assert cov["early_INDO_instants"] == 1
    assert grid[0]["now_cut"] == grid[0]["now"]["published"]
    assert grid[0]["far_cut"] == grid[0]["far"]["published"]
    assert grid[0]["current"] == grid[0]["switched"] == 0
