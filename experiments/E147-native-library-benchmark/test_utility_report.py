import math

import numpy as np
import pytest
from utility_report import (
    HERE,
    KEY,
    NATIVE,
    RANK,
    SIMPLE,
    aligned_row,
    expected_keys,
    first,
    grid,
    index_rates,
    joined,
    nanny_hits,
    native_key,
    ordinary_hits,
    paired_first,
    read_json,
    runtime,
    status,
)


@pytest.fixture
def config():
    return {
        "alternatives": ["bias"],
        "fleets": [10],
        "scopes": ["native_flags", "all_chunks"],
        "sizes": [19],
        "banks": 2,
        "null_paths": 5,
        "alternative_paths": 2,
        "alpha": 0.05,
        "horizon": 96,
        "window": 24,
        "model_paths": 3,
        "delta": 0.05,
    }


@pytest.fixture
def rate_rows(config):
    rows = []
    for key in expected_keys(0, "a", config):
        row = dict(zip((*KEY, "method"), key, strict=True))
        row.update(n="5" if row["scenario"] == "null" else "2", q="0.005", count="0")
        rows.append(row)
    return rows


def test_join_reuses_only_own_native_outcome_and_preserves_n(config, rate_rows):
    indexed = index_rates(rate_rows, 0, "a", config)
    keys = [group[:-1] for group in indexed if group[-1] == RANK and group[-2] == "null"]
    outcomes = [joined(indexed, key) for key in keys]
    assert len({(rank["bank"], rank["scope"]) for rank, _, _ in outcomes}) == 4
    assert len({id(upper) for _, upper, _ in outcomes}) == 1
    assert len({id(two_sided) for _, _, two_sided in outcomes}) == 1
    assert all(row["n"] == "5" for trio in outcomes for row in trio)
    assert all(upper["scope"] == "native" and upper["bank"] == "-1" for _, upper, _ in outcomes)


def test_missing_or_wrong_law_native_refused(config, rate_rows):
    indexed = index_rates(rate_rows, 0, "a", config)
    key = next(group[:-1] for group in indexed if group[-1] == RANK)
    native = native_key(key, NATIVE[0])
    indexed[(native[0], "other", *native[2:])] = indexed.pop(native)
    with pytest.raises(ValueError, match="missing method/counterpart"):
        joined(indexed, key)


def test_missing_entire_pair_and_duplicate_refused(config, rate_rows):
    with pytest.raises(ValueError, match="missing or unexpected rate counterpart"):
        index_rates([row for row in rate_rows if row["method"] not in {RANK, SIMPLE}], 0, "a", config)
    with pytest.raises(ValueError, match="duplicate rate key"):
        index_rates([*rate_rows, rate_rows[0]], 0, "a", config)


def test_wrong_denominator_or_nonmatching_detection_refused(config, rate_rows):
    indexed = index_rates(rate_rows, 0, "a", config)
    key = next(group[:-1] for group in indexed if group[-1] == RANK)
    upper = indexed[native_key(key, NATIVE[0])]
    original = upper["n"]
    upper["n"] = "7"
    with pytest.raises(ValueError, match="denominator"):
        joined(indexed, key)
    with pytest.raises(ValueError, match="denominator"):
        index_rates(rate_rows, 0, "a", config)
    upper["n"] = original
    indexed[(*key, SIMPLE)]["count"] = "1"
    with pytest.raises(ValueError, match="different stored rank/threshold outcomes"):
        joined(indexed, key)


def test_rank_and_strict_threshold_with_ties_and_native_gate():
    scores = np.array([[1.0, 2.0, 3.0, 4.0], [4.0, 3.0, 2.0, 1.0]])
    maxima = np.array([-math.inf, 2.0, 2.0])
    hits, cutoff = ordinary_hits(scores, maxima, scores > 3.0, 0.25)
    assert cutoff == 2.0
    assert hits.tolist() == [[False, False, False, True], [True, False, False, False]]
    all_ticks, _ = ordinary_hits(scores, maxima, np.ones_like(hits), 0.25)
    assert all_ticks.tolist() == [[False, False, True, True], [True, True, False, False]]
    unreachable, infinite = ordinary_hits(scores, maxima, scores > 3.0, 0.24)
    assert infinite == math.inf and not unreachable.any()


def test_two_sided_is_not_the_adverse_gate_and_api_boundaries_are_strict():
    scores = np.array([[0.0, 1.0, 2.0, 3.0, np.nan]])
    upper, two_sided = nanny_hits(scores, upper=2.0, lower=1.0)
    assert upper.tolist() == [[False, False, False, True, False]]
    assert two_sided.tolist() == [[True, False, False, True, False]]


def test_unreachable_is_abstention_in_both_columns(config, rate_rows):
    indexed = index_rates(rate_rows, 0, "a", config)
    key = next(group[:-1] for group in indexed if group[-1] == RANK and group[-2] == "null")
    trio = joined(indexed, key)
    for row in trio:
        row.update(
            early="0",
            post_change="0",
            median_delay_ticks_among_post_change="",
            lower95="0",
            upper95="0.001",
            fixed_bank_status="within_fixed_bank_bound",
            EV_homogeneous="0",
            EV_upper95="0.01",
        )
    rank = trio[0]
    rank.update(decision_status="unreachable", threshold="inf", empirical_bank_periods="19", grid_floor="0.05")
    fit = {
        "H_ticks": 96,
        "window_ticks": 24,
        "nannyml_version": "test",
        "score_fit_sha256": "test",
        "score_fit_rows": 4,
        "native_upper_cut": 2,
        "native_lower_cut": 0,
    }
    row = aligned_row(key, trio, fit)
    assert row["rank_threshold_decision_status"] == row["rank_threshold_fixed_bank_status"] == "abstention_unreachable"
    rank["count"] = "1"
    with pytest.raises(ValueError, match="cannot release"):
        status(rank)


def test_grid_at_rare_level_uses_only_budget_and_size(config):
    cfg = {**config, "sizes": [19, 1999], "fleets": [1, 100]}
    rows = {(row["m"], row["K"]): row for row in grid(cfg)}
    assert rows[19, 1][RANK]
    assert not rows[19, 100][RANK]
    assert rows[1999, 100][RANK]
    assert not rows[1999, 100]["bates_simes"] and not rows[1999, 100]["wilks"]


def test_absent_timers_are_not_zeros(config):
    result = runtime([{"cohort": 0, "law": "a", "timing": {"total_seconds": 2}}], [], [], config)
    assert result["full_api_combined"]["cells"][0]["total_seconds"] == 2
    assert result["parity_kernel_same_fixture_seconds"] is None
    assert result["native_nannyml_only_seconds"] is None
    assert result["wrapper_fit_overhead_seconds"] is None
    assert result["wrapper_inference_overhead_seconds"] is None
    assert result["simple_threshold_overhead_seconds"] is None
    assert result["annotation_score_only_timing_supplement"] == "../utility-cost/results.json"


def test_paired_first_keeps_presence_and_timing_denominators_separate():
    native = np.array([0, -1, 1, 1, 3, 2, 2, 3, -1])
    candidate = np.array([-1, 0, 2, 1, 0, 3, 2, 2, -1])
    result = paired_first(native, candidate, window=24, alternative=True)
    assert [result[key] for key in ("only_native", "only_candidate", "both", "neither")] == [1, 1, 6, 1]
    assert result["both_early"] == result["native_early_candidate_post"] == result["native_post_candidate_early"] == 1
    assert result["jointly_post_change"] == 3
    assert [result[key] for key in ("candidate_earlier", "same_time", "candidate_later")] == [1, 1, 1]
    assert result["median_candidate_minus_native_ticks"] == 0
    no_pair = paired_first(native, np.full_like(native, -1), window=24, alternative=True)
    assert no_pair["jointly_post_change"] == 0 and no_pair["median_candidate_minus_native_ticks"] is None
    null = paired_first(native, candidate, window=24, alternative=False)
    assert null["jointly_post_change"] is None and null["both"] == 6
    with pytest.raises(ValueError, match="same ordered paths"):
        paired_first(native, candidate[:-1], window=24, alternative=True)


def test_saved_ar_gaussian_bias_paired_delay_regression():
    results = HERE / "results"
    cfg = read_json(results / "freeze.json")["config"]
    with np.load(results / "scores-0-ar_gaussian.npz", allow_pickle=False) as scores:
        bias = scores["alternatives"][cfg["alternatives"].index("bias"), :, :, 1]
        bank = scores["bank"][0, :1999, :, 1]
        upper = float(scores["native_upper"])
    native = bias > upper
    flags, cutoff = ordinary_hits(bias, np.where(bank > upper, bank, -math.inf).max(axis=1), native, cfg["alpha"] / 10)
    np.testing.assert_array_equal(first(flags), first(native & (bias > cutoff)))
    report = paired_first(first(native), first(flags), window=cfg["window"], alternative=True)
    assert len(bias) == 1000 and report["jointly_post_change"] == 214
    assert report["candidate_later"] == report["difference_plus_one_window"] == 13
    assert report["same_time"] == 201 and report["candidate_earlier"] == 0
