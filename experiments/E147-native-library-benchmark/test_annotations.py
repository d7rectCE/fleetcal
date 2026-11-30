"""Independent rank-oracle checks for the E147 illustrative journals."""

import benchmark  # Registers the project package path for experiment-local execution.
import numpy as np
import pytest
from annotations import annotate_paths


def test_current_rank_is_not_running_min_and_ties_are_conservative():
    bank = np.zeros((3, 4, 2))
    bank[:, :, 0] = np.array([0.2, 0.4, 0.8])[:, None]
    bank[:, :, 1] = np.array([1.0, 2.0, 3.0])[:, None]
    query = np.array([[[0.9, 4.0], [0.2, 1.0], [0.4, 2.0], [0.3, 0.5]]])
    records = annotate_paths(query, bank, 1.5, scope="all_chunks")
    for detector, record in enumerate(records):
        maxima = bank[:, :, detector].max(axis=1)
        for tick, score in zip(record["ticks"], query[0, :, detector], strict=True):
            expected = (1 + sum(value >= score for value in maxima)) / 4
            assert tick["current_p_value"] == expected
            assert tick["current_fixed_bank_p_value"] >= expected
        assert record["ticks"][1]["current_p_value"] == 1
        assert record["ticks"][1]["running_min_p_value"] == 0.25
        assert record["closed_period_p_value"] == 0.25


def test_flags_empty_period_and_denominator_preserve_all_observed_paths():
    bank = np.zeros((3, 4, 2))
    bank[0, 0] = [0.4, 3]
    query = np.zeros((2, 4, 2))
    query[0, 0] = [0.4, 3]
    records = annotate_paths(query, bank, 1, scope="native_flags")
    for record in records:
        if record["path"] == 1:
            assert record["closed_period_p_value"] == 1
            assert all(t["current_p_value"] is None for t in record["ticks"])
        else:
            assert record["ticks"][0]["current_p_value"] == 0.5
    query[0, 0, 0] = np.nan
    with pytest.raises(ValueError, match="incomplete"):
        annotate_paths(query, bank, 1, scope="native_flags")


def test_annotation_decisions_match_period_cutoff():
    rng = np.random.default_rng(42)
    bank, query = rng.random((118, 4, 2)), rng.random((20, 4, 2))
    for scope in ("all_chunks", "native_flags"):
        records = annotate_paths(query, bank, 0.8, scope=scope)
        for record in records:
            detector = 0 if record["detector"] == "evidently_w1" else 1
            threshold = 0.1 if detector == 0 else 0.8
            maxima = benchmark.maxima(bank[:, :, detector], threshold, scope, inclusive=detector == 0)
            score = benchmark.maxima(query[:, :, detector], threshold, scope, inclusive=detector == 0)[record["path"]]
            for method, field in (
                ("period_rank", "closed_period_p_value"),
                ("bates_simes", "closed_period_fixed_bank_p_value"),
            ):
                cut, _ = benchmark.cutoff(maxima, 0.05, method)
                assert (record[field] <= 0.05) == (score > cut)
