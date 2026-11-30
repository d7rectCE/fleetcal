"""Profile tests for the fail-closed E144 source gate."""

from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("e144_replay", HERE / "replay.py")
assert SPEC and SPEC.loader
REPLAY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REPLAY)


def test_source_gate_stops_before_csv_or_randomization() -> None:
    source = REPLAY.read_json(REPLAY.SOURCE_AUDIT)
    stop = REPLAY.read_json(REPLAY.STOP)
    assert source["decision"] == "STOP_BEFORE_SIGNAL"
    assert source["reuse_gate"]["openmv_usage_restrictions"] == "Unknown"
    assert not source["reuse_gate"]["passes"]
    assert source["access_audit"]["csv_get_requests"] == 0
    assert source["access_audit"]["csv_body_bytes_received"] == 0
    assert not source["access_audit"]["preview_pool_17_36_exposed"]
    assert stop["counters"]["random_role_draws"] == 0
    assert stop["counters"]["measured_replays"] == 0
    assert not stop["resume_allowed"]


def test_documented_ids_and_frozen_unrun_recipe() -> None:
    source = REPLAY.read_json(REPLAY.SOURCE_AUDIT)
    prereg = REPLAY.read_json(REPLAY.PREREGISTRATION)
    assert source["documented_structure"]["normal_reference_ids"] == list(range(1, 37))
    assert prereg["development_batches"] == list(range(1, 17))
    assert prereg["pool_batches"] == list(range(17, 37))
    assert prereg["horizon"] == 100
    assert prereg["features_in_order"] == list(REPLAY.FEATURES)
    assert prereg["excluded_columns"] == ["batch_id", "time", "all label/quality columns"]
    assert prereg["detector"]["model"] == {
        "class": "river.anomaly.HalfSpaceTrees",
        "n_trees": 10,
        "height": 8,
        "window_size": 250,
        "seed": 42,
    }
    assert prereg["rank_rule"]["resolution"] == 0.05
    assert prereg["rank_rule"]["reference_statistic"] == ("M_k=max_{1<=u<=100} s_ku for each complete reference path")
    assert not prereg["randomization"]["performed"]


def test_pipeline_score_does_not_learn_current_sample() -> None:
    semantics = REPLAY.pipeline_semantics()
    assert semantics["score_one_calls_transform_without_learning"]
    assert not semantics["current_sample_updates_scaler_before_its_score"]
    assert semantics["registered_order"] == "pipeline.score_one(x), then pipeline.learn_one(x)"


def test_saved_artifacts_verify_read_only() -> None:
    checks = REPLAY.stage_verify()
    assert checks
    assert all(checks.values())
