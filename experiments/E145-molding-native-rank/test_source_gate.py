"""Profile tests for the fail-closed E145 metadata gate."""

from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("e145_source_gate", HERE / "source_gate.py")
assert SPEC and SPEC.loader
GATE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GATE)


def test_data_license_and_public_file_metadata_are_exact() -> None:
    source = GATE.read_json(GATE.SOURCE_AUDIT)
    assert source["data_license"]["license"] == "CC BY 4.0"
    assert source["data_license"]["local_research_use_allowed"]
    assert source["repository_metadata"]["candidate_path"] == "dataset2.zip"
    assert source["repository_metadata"]["candidate_size_bytes"] == 8_708_313
    assert source["repository_metadata"]["candidate_git_blob_sha1"] == ("f271b73093612d21d153dbbe3f7f7b2457206941")
    assert source["repository_metadata"]["within_size_limit"]


def test_article_block_and_channel_metadata_are_frozen() -> None:
    source = GATE.read_json(GATE.SOURCE_AUDIT)
    block = source["article"]["documented_block"]
    assert block == {
        "cycles": [90, 187],
        "day": 1,
        "machine_state": "running",
        "average_moisture_percent": 0.097,
        "mold_temperature_c": 90,
    }
    assert source["article"]["documented_channels"]["injection_pressure_curve"] == {
        "ticks": 2049,
        "sampling_step_ms": 6,
    }


def test_missing_authored_mapping_forces_stop_without_signal_or_draw() -> None:
    source = GATE.read_json(GATE.SOURCE_AUDIT)
    stop = GATE.read_json(GATE.STOP)
    gate = source["exact_mapping_and_schema_gate"]
    assert gate["status"] == "FAIL"
    assert not gate["dataset2_to_stacking_box_i_explicitly_documented"]
    assert not gate["archive_member_manifest_published"]
    assert source["access_audit"]["zip_get_requests"] == 0
    assert source["access_audit"]["signal_rows_or_values_parsed"] == 0
    assert not source["access_audit"]["role_receipt_preexisting"]
    assert stop["counters"]["random_role_draws"] == 0
    assert stop["counters"]["measured_replays"] == 0
    assert not stop["resume_allowed"]


def test_intended_design_is_fixed_but_inactive() -> None:
    prereg = GATE.read_json(GATE.PREREGISTRATION)
    assert prereg["development_cycles"] == list(range(90, 120))
    assert prereg["pool_cycles"] == list(range(120, 188))
    assert prereg["pool_size"] == 68
    assert prereg["intended_channel"]["ticks"] == 2049
    assert not prereg["intended_channel"]["activation"]
    assert prereg["rank_rule"]["resolution"] == 1 / 68
    assert not prereg["randomization"]["performed"]


def test_saved_artifacts_verify_read_only() -> None:
    checks = GATE.stage_verify()
    assert checks
    assert all(checks.values())
