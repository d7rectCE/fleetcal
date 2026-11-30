"""Fail-closed metadata gate for E145; it has no download, draw, or replay stage."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
REPORT = HERE / "report" / "REPORT.md"
SOURCE_AUDIT = RESULTS / "source-audit.json"
PREREGISTRATION = RESULTS / "preregistration.json"
STOP = RESULTS / "stopped-receipt.json"

ARTICLE_URL = "https://pmc.ncbi.nlm.nih.gov/articles/PMC9959070/"
ARTICLE_DOI = "10.3390/polym15040978"
REPOSITORY_URL = "https://github.com/sc4t1m/scatimdata"
README_URL = "https://github.com/sc4t1m/scatimdata/blob/main/README.md"
README_BLOB = "8e7e09c51c5d24d998a7ba98a96aaee86e71ddb5"
README_SIZE = 816
DATASET_PATH = "dataset2.zip"
DATASET_SIZE = 8_708_313
DATASET_BLOB = "f271b73093612d21d153dbbe3f7f7b2457206941"
DATASET_URL = "https://raw.githubusercontent.com/sc4t1m/scatimdata/main/dataset2.zip"
DEV_CYCLES = tuple(range(90, 120))
POOL_CYCLES = tuple(range(120, 188))


def canonical_bytes(value: object) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
    ).encode("utf-8")


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_new(path: Path, value: object) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = canonical_bytes(value)
    descriptor = os.open(
        path,
        os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0),
        0o600,
    )
    try:
        view = memoryview(data)
        while view:
            view = view[os.write(descriptor, view) :]
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return sha_bytes(data)


def build_source_audit(audited_utc: str) -> dict:
    return {
        "schema": "fleetcal.e145.source-audit.v1",
        "audited_utc": audited_utc,
        "decision": "STOP_BEFORE_SIGNAL",
        "article": {
            "doi": ARTICLE_DOI,
            "url": ARTICLE_URL,
            "data_availability_repository": REPOSITORY_URL,
            "physical_unit": "one machine cycle uniquely assigned to one molded part",
            "stacking_box_i_samples": 829,
            "documented_block": {
                "cycles": [90, 187],
                "day": 1,
                "machine_state": "running",
                "average_moisture_percent": 0.097,
                "mold_temperature_c": 90,
            },
            "documented_channels": {
                "injection_pressure_curve": {"ticks": 2049, "sampling_step_ms": 6},
                "injection_flow_curve": {"ticks": 2049, "sampling_step_ms": 6},
            },
        },
        "data_license": {
            "status": "PASS",
            "scope_wording": "This data set is licensed under a Creative Commons Attribution 4.0 International License",
            "license": "CC BY 4.0",
            "local_research_use_allowed": True,
            "attribution_required": True,
            "readme_url": README_URL,
            "readme_git_blob_sha1": README_BLOB,
            "readme_size_bytes": README_SIZE,
        },
        "repository_metadata": {
            "status": "PASS",
            "public": True,
            "account_required": False,
            "candidate_path": DATASET_PATH,
            "candidate_size_bytes": DATASET_SIZE,
            "candidate_git_blob_sha1": DATASET_BLOB,
            "anonymous_download_url_not_requested": DATASET_URL,
            "size_limit_bytes": 25_000_000,
            "within_size_limit": DATASET_SIZE <= 25_000_000,
        },
        "exact_mapping_and_schema_gate": {
            "status": "FAIL",
            "dataset2_to_stacking_box_i_explicitly_documented": False,
            "archive_member_manifest_published": False,
            "injection_pressure_member_and_columns_published": False,
            "cycle_identifier_column_published": False,
            "completeness_check_possible_without_signal_inference": False,
            "reason": (
                "author README/API expose only generic dataset1.zip, dataset2.zip, dataset3.zip; no authored mapping "
                "from dataset2.zip to Stacking Box I and no internal member/column schema"
            ),
        },
        "access_audit": {
            "zip_get_requests": 0,
            "zip_body_bytes_received": 0,
            "archive_members_opened": [],
            "signal_previews_requested": 0,
            "signal_rows_or_values_parsed": 0,
            "cycles_opened": 0,
            "role_receipt_preexisting": False,
            "uniform_role_draws": 0,
            "smoke_runs": 0,
            "measured_replays": 0,
        },
        "stop_reasons": [
            "dataset2.zip is not explicitly mapped by author metadata to Stacking Box Data Set I",
            "no public internal member/column schema identifies the cycle counter and injection-pressure samples",
            "opening the ZIP to infer that mapping would violate the metadata-first freeze gate",
        ],
    }


def build_preregistration(source: dict) -> dict:
    return {
        "schema": "fleetcal.e145.preregistration.v1",
        "experiment": "E145-molding-native-rank",
        "status": "frozen_but_not_activated_due_to_metadata_stop",
        "protocol_sha256": sha_file(HERE / "README.md"),
        "code_sha256": sha_file(Path(__file__)),
        "source_audit_sha256": sha_bytes(canonical_bytes(source)),
        "unit": "one complete physical molded part / machine cycle",
        "development_cycles": list(DEV_CYCLES),
        "pool_cycles": list(POOL_CYCLES),
        "pool_size": len(POOL_CYCLES),
        "intended_channel": {
            "name": "injection_pressure_curve",
            "ticks": 2049,
            "sampling_step_ms": 6,
            "activation": False,
            "reason": "archive member and columns are not documented",
        },
        "detector": {
            "river_version": "0.26.1",
            "scaler": "MinMaxScaler fit on development only, frozen for pool",
            "model": {
                "class": "river.anomaly.HalfSpaceTrees",
                "n_trees": 10,
                "height": 8,
                "window_size": 250,
                "seed": 42,
            },
            "tick_order": "score_one before learn_one",
            "pool_start": "independent deepcopy of the same warm development HST state",
            "native_scalar_score_unchanged": True,
        },
        "randomization": {
            "planned": "one secrets.randbelow(68) after preregistration and smoke, before signal bytes",
            "durability": "O_CREAT|O_EXCL plus flush/fsync",
            "reroll": False,
            "performed": False,
        },
        "rank_rule": {
            "reference_maximum": "M_k=max_{1<=u<=2049} s_ku for each complete reference cycle",
            "tick_p": "(1 + number of 67 reference M_k >= s_jt) / 68",
            "period_p": "min over 2049 tick p-values",
            "ties": ">=",
            "resolution": 1 / 68,
            "full_role_enumeration_after_primary_only": True,
        },
        "scope": {
            "fixed_pool_uniform_role_only": True,
            "independence_claim": False,
            "future_production_claim": False,
            "conditional_after_flag_or_tick_claim": False,
            "performance_or_hvac_claim": False,
            "raw_signals_saved": False,
        },
        "resume_allowed": False,
    }


def render_report(source: dict, prereg: dict, stop: dict) -> str:
    reasons = "\n".join(f"- {reason}" for reason in source["stop_reasons"])
    return f"""# E145. STOP metadata gate Stacking Box I

## Результат

Статус: `{stop["status"]}`. Лицензия данных прошла: авторский README явно лицензирует data set под CC BY 4.0. Первичная статья документирует physical cycle/part binding, block 90…187 (`running`, day 1, 0.097%, 90 °C) и две curves по 2049 samples с шагом 6 ms.

GitHub API документирует candidate `dataset2.zip`: {source["repository_metadata"]["candidate_size_bytes"]:,} bytes, Git blob `{source["repository_metadata"]["candidate_git_blob_sha1"]}`; размер меньше 25 MB. Но ни README, ни API, ни статья не дают явного authored mapping `dataset2.zip ↔ Stacking Box I` и внутреннего member/column schema.

Причины STOP:

{reasons}

ZIP/CSV GET не выполнялся, preview сигналов не запрашивался, archive members/cycles не открывались, smoke и role draw не выполнялись. До начала работы E145 role receipt отсутствовал; повторной роли нет.

## Неактивированный дизайн

Development cycles 90…119; fixed finite pool 120…187, `N=68`. Intended channel — injection-pressure curve, 2049×6 ms, но он не активирован без точного manifest. River 0.26.1: dev-only fixed scaler и `HalfSpaceTrees(n_trees=10,height=8,window_size=250,seed=42)`, `score_one` до `learn_one`, одна common warm state с independent deep copies.

Плановый tick p: `(1 + # reference complete-cycle maxima >= s_t)/68`; closed p — минимум по 2049 тактам, равный рангу query maximum. Это только finite-pool uniform-role boundary, не conditional p после выбора такта, не independence/future-production/performance/HVAC claim.

## Счётчики и bindings

- ZIP GET: `{source["access_audit"]["zip_get_requests"]}`;
- signal bytes: `{source["access_audit"]["zip_body_bytes_received"]}`;
- cycles opened: `{source["access_audit"]["cycles_opened"]}`;
- role draws: `{source["access_audit"]["uniform_role_draws"]}`;
- measured replays: `{source["access_audit"]["measured_replays"]}`;
- source audit SHA-256 `{stop["bindings"]["source_audit_sha256"]}`;
- preregistration SHA-256 `{stop["bindings"]["preregistration_sha256"]}`;
- protocol SHA-256 `{stop["bindings"]["protocol_sha256"]}`;
- code SHA-256 `{stop["bindings"]["code_sha256"]}`.

E145 нельзя возобновлять или угадывать schema по сигналу. Нужен новый протокол после публикации авторского mapping/manifest; источник и набор здесь не заменяются.
"""


def stage_stop() -> dict:
    if any(path.exists() for path in (SOURCE_AUDIT, PREREGISTRATION, STOP, REPORT)):
        checks = stage_verify()
        return {"status": "existing_valid_stop", "checks": len(checks), "stop_sha256": sha_file(STOP)}

    source = build_source_audit(datetime.now(UTC).isoformat().replace("+00:00", "Z"))
    prereg = build_preregistration(source)
    source_sha = write_new(SOURCE_AUDIT, source)
    prereg_sha = write_new(PREREGISTRATION, prereg)
    stop = {
        "schema": "fleetcal.e145.stop.v1",
        "status": "STOP_BEFORE_SIGNAL",
        "stopped_utc": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        "reasons": source["stop_reasons"],
        "bindings": {
            "source_audit_sha256": source_sha,
            "preregistration_sha256": prereg_sha,
            "protocol_sha256": sha_file(HERE / "README.md"),
            "code_sha256": sha_file(Path(__file__)),
        },
        "counters": {
            "zip_get_requests": 0,
            "signal_bytes": 0,
            "cycles_opened": 0,
            "random_role_draws": 0,
            "measured_replays": 0,
            "enumerated_roles": 0,
        },
        "license_gate": "PASS",
        "mapping_schema_gate": "FAIL",
        "replacement_source": None,
        "reroll": False,
        "resume_allowed": False,
    }
    stop_sha = write_new(STOP, stop)
    report = render_report(source, prereg, stop)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    with REPORT.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(report)
        stream.flush()
        os.fsync(stream.fileno())
    return {
        "status": stop["status"],
        "license_gate": "PASS",
        "mapping_schema_gate": "FAIL",
        "zip_get_requests": 0,
        "signal_bytes": 0,
        "role_draws": 0,
        "stop_sha256": stop_sha,
    }


def stage_verify() -> dict:
    required = (SOURCE_AUDIT, PREREGISTRATION, STOP, REPORT)
    if not all(path.exists() for path in required):
        raise RuntimeError("run --stop first")
    source = read_json(SOURCE_AUDIT)
    prereg = read_json(PREREGISTRATION)
    stop = read_json(STOP)
    checks = {
        "stop_status": stop["status"] == "STOP_BEFORE_SIGNAL",
        "license_pass": source["data_license"]["status"] == "PASS" and source["data_license"]["license"] == "CC BY 4.0",
        "block_documented": source["article"]["documented_block"]["cycles"] == [90, 187]
        and source["article"]["documented_block"]["machine_state"] == "running",
        "channel_documented": source["article"]["documented_channels"]["injection_pressure_curve"]
        == {"ticks": 2049, "sampling_step_ms": 6},
        "file_metadata": source["repository_metadata"]["candidate_path"] == DATASET_PATH
        and source["repository_metadata"]["candidate_size_bytes"] == DATASET_SIZE
        and source["repository_metadata"]["candidate_git_blob_sha1"] == DATASET_BLOB,
        "size_cap": source["repository_metadata"]["within_size_limit"],
        "mapping_schema_fail": source["exact_mapping_and_schema_gate"]["status"] == "FAIL",
        "no_zip_get": source["access_audit"]["zip_get_requests"] == 0
        and source["access_audit"]["zip_body_bytes_received"] == 0,
        "no_signal_preview": source["access_audit"]["signal_previews_requested"] == 0
        and source["access_audit"]["signal_rows_or_values_parsed"] == 0,
        "no_prior_receipt": source["access_audit"]["role_receipt_preexisting"] is False,
        "no_draw": stop["counters"]["random_role_draws"] == 0,
        "no_replay": stop["counters"]["measured_replays"] == 0,
        "fixed_cycles": prereg["development_cycles"] == list(DEV_CYCLES) and prereg["pool_cycles"] == list(POOL_CYCLES),
        "fixed_rank": prereg["rank_rule"]["resolution"] == 1 / 68,
        "source_binding": stop["bindings"]["source_audit_sha256"] == sha_file(SOURCE_AUDIT),
        "prereg_binding": stop["bindings"]["preregistration_sha256"] == sha_file(PREREGISTRATION),
        "protocol_binding": stop["bindings"]["protocol_sha256"] == sha_file(HERE / "README.md"),
        "code_binding": stop["bindings"]["code_sha256"] == sha_file(Path(__file__)),
        "source_to_prereg": prereg["source_audit_sha256"] == sha_file(SOURCE_AUDIT),
        "canonical_results": all(
            path.read_bytes() == canonical_bytes(read_json(path)) for path in (SOURCE_AUDIT, PREREGISTRATION, STOP)
        ),
        "results_inventory": set(RESULTS.iterdir()) == {SOURCE_AUDIT, PREREGISTRATION, STOP},
        "no_raw_files": not any(HERE.rglob("*.zip"))
        and not any(HERE.rglob("*.csv"))
        and not any(HERE.rglob("*.parquet"))
        and not any(HERE.rglob("*.npz")),
        "report_exact": REPORT.read_text(encoding="utf-8") == render_report(source, prereg, stop),
        "read_only": True,
    }
    failed = {key: value for key, value in checks.items() if not value}
    if failed:
        raise AssertionError(failed)
    return checks


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_mutually_exclusive_group(required=True)
    stages.add_argument("--stop", action="store_true")
    stages.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    result = stage_stop() if args.stop else stage_verify()
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
