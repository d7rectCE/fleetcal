"""Exact finite examples for the public native-score annotation contract."""

from collections import defaultdict
from fractions import Fraction
from itertools import combinations_with_replacement, product
from math import inf, nextafter

import pytest

from fleetcal.annotate import annotate
from fleetcal.period import strict_threshold


def _document(bank, query, scope):
    def period(period_id, path, normal):
        return {
            "period_id": period_id,
            "normal": normal,
            "ticks": [
                {"tick": tick, "observed": True, "flag": flag, "native_score": score}
                for tick, (flag, score) in enumerate(path, start=1)
            ],
        }

    return {
        "address_id": "address",
        "detector_identity": "frozen",
        "horizon": len(query),
        "score_scope": scope,
        "reference_pool": {
            "cohort_id": "bank",
            "periods": [period(f"bank-{i}", path, True) for i, path in enumerate(bank)],
        },
        "query": {"cohort_id": "query", "periods": [period("query", query, None)]},
    }


@pytest.mark.parametrize(
    ("scope", "maxima"),
    [("flags", (-inf, 1, 4, 4)), ("all_ticks", (9, 9, 4, 4))],
)
def test_every_query_role_in_small_tied_pools_agrees_with_the_strict_threshold(scope, maxima):
    paths = (
        ((False, 9), (False, 2)),
        ((True, 1), (False, 9)),
        ((True, 4), (True, 1)),
        ((True, 1), (True, 4)),
    )
    for size in range(2, 5):
        for pool in combinations_with_replacement(range(len(paths)), size):
            rejections_at_rank = [0] * size
            for position, role in enumerate(pool):
                bank = pool[:position] + pool[position + 1 :]
                ordered = sorted(maxima[i] for i in bank)
                document = _document([paths[i] for i in bank], paths[role], scope)
                annotated = annotate(document, reviewed_exchangeable_full_periods=True)
                query = annotated["query"]["periods"][0]
                expected_rank = sum(maxima[i] >= maxima[role] for i in pool)
                assert query["p_value"] == expected_rank / size

                for rank in range(1, size):
                    level = rank / size
                    rejects = query["p_value"] <= level
                    assert rejects == (maxima[role] > strict_threshold(ordered, level))
                    rejections_at_rank[rank] += rejects
                    below = nextafter(level, 0.0)
                    assert (query["p_value"] <= below) == (maxima[role] > strict_threshold(ordered, below))

            assert all(count <= rank for rank, count in enumerate(rejections_at_rank))


def test_iid_at_each_address_does_not_justify_conditioning_on_both_banks():
    # A bank at the second address reveals the first address's query.
    def period(value):
        return ((False, value),)

    local_events = defaultdict(list)
    panel_events = defaultdict(list)
    for first_bank, first_query, second_query in product(range(4), repeat=3):
        second_bank = first_query
        releases = []
        for bank, query, level, delta in (
            (first_bank, first_query, 0.75, 0.25),
            (second_bank, second_query, 0.05, 0.05),
        ):
            result = annotate(
                _document([period(bank)], period(query), "all_ticks"),
                reviewed_iid_full_periods=True,
                calibration_delta=delta,
            )
            releases.append(result["query"]["periods"][0]["fixed_bank_p_value"] <= level)
        local_events[first_bank].append(releases[0])
        panel_events[first_bank, second_bank].append(sum(releases))

    assert {bank: Fraction(sum(events), len(events)) for bank, events in local_events.items()} == {
        0: Fraction(3, 4),
        1: Fraction(1, 2),
        2: Fraction(1, 4),
        3: 0,
    }
    bad_banks = sum(Fraction(sum(events), len(events)) > Fraction(4, 5) for events in panel_events.values())
    assert Fraction(bad_banks, len(panel_events)) == Fraction(3, 8) > Fraction(3, 10)
