"""Fail-closed source/reuse audit for E144; no signal download or replay exists."""

from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import os
import platform
import sys
from datetime import UTC, datetime
from pathlib import Path

import river
from river import compose

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
REPORT = HERE / "report" / "REPORT.md"
SOURCE_AUDIT = RESULTS / "source-audit.json"
PREREGISTRATION = RESULTS / "preregistration.json"
STOP = RESULTS / "stopped-receipt.json"

PRIMARY_URL = "https://www.stat.cmu.edu/technometrics/90-00/vol-37-01/v3701041.pdf"
PRIMARY_DOI = "10.1080/00401706.1995.10485888"
ID_CONFIRMATION_URL = "https://www.sciencedirect.com/science/article/pii/S0003267016300198"
OPENMV_INFO_URL = "https://www.openmv.net/info/polymerization"
OPENMV_CSV_URL = "https://www.openmv.net/file/polymerization.csv"

FEATURES = (
    "TempR-1",
    "TempR-2",
    "TempR-3",
    "Press-1",
    "Flow-1",
    "TempH-1",
    "TempC-1",
    "Press-2",
    "Press-3",
    "Flow-2",
)
DEVELOPMENT_BATCHES = tuple(range(1, 17))
POOL_BATCHES = tuple(range(17, 37))
HORIZON = 100
POOL_SIZE = 20
HST_ARGS = {"n_trees": 10, "height": 8, "window_size": 250, "seed": 42}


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


def runtime_versions() -> dict:
    return {
        "python": platform.python_version(),
        "implementation": sys.implementation.name,
        "river": river.__version__,
    }


def pipeline_semantics() -> dict:
    score_source = inspect.getsource(compose.Pipeline.score_one)
    learn_source = inspect.getsource(compose.Pipeline.learn_one)
    score_has_learning_call = ".learn_one(" in score_source
    if score_has_learning_call:
        raise AssertionError("River Pipeline.score_one unexpectedly learns current sample")
    if "_transform_one" not in score_source or "step.learn_one" not in learn_source:
        raise AssertionError("unexpected River Pipeline implementation")
    return {
        "pipeline_score_one_sha256": sha_bytes(score_source.encode("utf-8")),
        "pipeline_learn_one_sha256": sha_bytes(learn_source.encode("utf-8")),
        "score_one_calls_transform_without_learning": True,
        "learn_one_updates_unsupervised_transformer_before_final_estimator": True,
        "registered_order": "pipeline.score_one(x), then pipeline.learn_one(x)",
        "current_sample_updates_scaler_before_its_score": False,
        "pipeline_expression": "preprocessing.MinMaxScaler() | anomaly.HalfSpaceTrees(**HST_ARGS)",
    }


def build_source_audit(audited_utc: str) -> dict:
    return {
        "schema": "fleetcal.e144.source-audit.v1",
        "audited_utc": audited_utc,
        "decision": "STOP_BEFORE_SIGNAL",
        "source_identity": {
            "primary_doi": PRIMARY_DOI,
            "primary_url": PRIMARY_URL,
            "openmv_info_url": OPENMV_INFO_URL,
            "declared_csv_url_not_requested": OPENMV_CSV_URL,
            "measured_industrial_origin": "confirmed by primary article: DuPont industrial batch polymerization reactor",
            "public_origin": "OpenMV metadata page publicly advertises a direct CSV GET endpoint",
            "publisher_authorization_chain": "not documented",
        },
        "documented_structure": {
            "physical_units": "55 batches",
            "batch_axis": "one physical batch per horizontal slice / batch_id in OpenMV schema",
            "time_axis": "100 aligned time intervals / time in OpenMV schema",
            "process_features": list(FEATURES),
            "feature_count": len(FEATURES),
            "normal_reference_count": 36,
            "normal_reference_ids": list(range(1, 37)),
            "normal_ids_status": "confirmed_documentary",
            "normal_ids_evidence": [
                "Nomikos-MacGregor 1995 section 3 selects 36 normal batches and Figure 6 labels the in-control reference 1..36",
                "Camacho et al. Data section explicitly states batches 1 through 36 are NOC and the remaining 19 are AOC",
            ],
        },
        "reuse_gate": {
            "openmv_usage_restrictions": "Unknown",
            "explicit_license_found": False,
            "local_research_use_confirmed": False,
            "redistribution_allowed": False,
            "primary_1995_availability_note": (
                "industrial data used in the article were not available at that time; authors offered similar data on request"
            ),
            "passes": False,
        },
        "access_audit": {
            "csv_get_requests": 0,
            "csv_body_bytes_received": 0,
            "csv_rows_parsed": 0,
            "signal_files_written": [],
            "search_index_preview_rows_exposed": 10,
            "preview_batch_ids": [1],
            "preview_pool_17_36_exposed": False,
            "preview_values_saved": False,
            "head_probe_attempted": True,
            "head_probe_body_bytes": 0,
            "uniform_role_draws": 0,
            "measured_detector_replays": 0,
        },
        "stop_reasons": [
            "OpenMV declares usage restrictions Unknown and provides no explicit license",
            "authorization chain from DuPont/authors to the OpenMV mirror is not documented",
            "strict no-signal-before-preregistration order was contaminated by a 10-row search-index preview of development batch 1",
        ],
        "sources": [
            {
                "kind": "primary article",
                "url": PRIMARY_URL,
                "locator": "pp. 41-47 and p. 57; Figure 6",
                "supports": "industrial origin, dimensions, reference selection, normal IDs, historical availability note",
            },
            {
                "kind": "later primary application",
                "url": ID_CONFIRMATION_URL,
                "locator": "Data section",
                "supports": "batches 1..36 NOC, remaining 19 AOC",
            },
            {
                "kind": "public catalog metadata",
                "url": OPENMV_INFO_URL,
                "locator": "description, data source, usage restrictions, schema preview",
                "supports": "public endpoint, batch_id/time schema, Usage restrictions: Unknown",
            },
        ],
    }


def build_preregistration(source_audit: dict) -> dict:
    return {
        "schema": "fleetcal.e144.preregistration.v1",
        "experiment": "E144-polymerization-native-rank",
        "status": "frozen_but_not_activated_due_to_source_stop",
        "protocol_sha256": sha_file(HERE / "README.md"),
        "code_sha256": sha_file(Path(__file__)),
        "source_audit_sha256": sha_bytes(canonical_bytes(source_audit)),
        "versions": runtime_versions(),
        "unit": "one complete measured physical batch",
        "development_batches": list(DEVELOPMENT_BATCHES),
        "pool_batches": list(POOL_BATCHES),
        "pool_size": POOL_SIZE,
        "horizon": HORIZON,
        "features_in_order": list(FEATURES),
        "excluded_columns": ["batch_id", "time", "all label/quality columns"],
        "detector": {
            "pipeline": "MinMaxScaler | HalfSpaceTrees",
            "scaler": {"class": "river.preprocessing.MinMaxScaler", "window_size": None},
            "model": {"class": "river.anomaly.HalfSpaceTrees", **HST_ARGS},
            "native_score_unchanged": True,
            "tick_order": "score_one before learn_one",
            "development_state": "batches 1..16 in documented order",
            "pool_state": "independent deepcopy of the same trained development state for every batch 17..36",
            "cross_path_state_links": False,
            "pipeline_semantics": pipeline_semantics(),
        },
        "completeness": {
            "required_panel": "each batch 1..36 has exactly ticks 1..100 and 10 finite process values per tick",
            "on_failure": "STOP, no replacement",
            "parse_filter": "if streaming is possible, rows outside batches 1..36 are skipped before float sensor parsing",
        },
        "randomization": {
            "planned": "one secrets.randbelow(20) after preregistration and smoke, before CSV GET",
            "durability": "O_CREAT|O_EXCL plus flush/fsync",
            "reroll": False,
            "performed": False,
        },
        "rank_rule": {
            "tick_score": "native HalfSpaceTrees score s_jt",
            "reference_statistic": "M_k=max_{1<=u<=100} s_ku for each complete reference path",
            "p_value": "(1 + number of 19 complete-path reference M_k >= s_jt) / 20",
            "period_minimum": "min_t p_jt equals the full-path maximum rank for the query role",
            "ties": ">=",
            "resolution": 1 / 20,
            "saved_if_run": ["native scores", "raw ranks", "current p", "running minimum p", "running maximum score"],
            "raw_signals_saved": False,
        },
        "primary_then_enumeration": {
            "primary_saved_before_enumeration": True,
            "roles": 20,
            "repeat_draw": False,
            "repeat_measured_replay": False,
            "checks": ["exact cutoff resolution", "ties", "super-uniformity on grid"],
        },
        "scope": {
            "uniform_role_randomization_on_fixed_paths": True,
            "future_iid": False,
            "causal_raw_operation": False,
            "sequential_conditional_after_tick_selection": False,
            "fwer_or_fleet_acceptance": False,
            "anomaly_degradation_utility_timeliness_claim": False,
            "hours_720_transfer": False,
        },
        "activation_gate": "explicit reuse permission and a new clean preregistration protocol are required; E144 cannot resume",
    }


def render_report(source: dict, prereg: dict, stop: dict) -> str:
    reasons = "\n".join(f"- {reason}" for reason in source["stop_reasons"])
    return f"""# E144. STOP до сигнала DuPont polymerization

## Результат source gate

Статус: `{stop["status"]}`. Измеренный replay не запускался, случайная роль не выбиралась, CSV GET не выполнялся.

Первичное документирование подтвердило физическое происхождение (DuPont industrial batch polymerization reactor), размерность 55 партий × 100 тактов × 10 переменных, отдельные оси batch/time и normal reference IDs 1…36. OpenMV публично рекламирует CSV endpoint, но указывает `Usage restrictions: Unknown`; лицензия и цепочка разрешения правообладателя не найдены.

Причины STOP:

{reasons}

Поисковый индекс показал только 10 preview-строк development batch 1; ни одна партия пула 17…36 не открывалась, значения не сохранялись и не анализировались. Это всё равно нарушает строгий preregistration gate и записано, а не скрыто.

## Замороженный дизайн, который не активирован

План: development 1…16, одна uniform роль из batches 17…36, `N=20`, `H=100`, 10 process features без `batch_id/time`, River {prereg["versions"]["river"]} `MinMaxScaler | HalfSpaceTrees(n_trees=10,height=8,window_size=250,seed=42)`, `score_one` до `learn_one`, независимые deep copies warm development state. Разрешение ранга было бы `1/20=0.05`; равенства должны были входить через `>=`.

Не заявляются anomaly/degradation, полезность, задержка, iid future validity, причинность сырой эксплуатации, FWER, парк или 720 часов. Возобновление E144 запрещено: требуется новый отдельный протокол с явным reuse permission и чистым preregistration gate; источник или параметры здесь не заменяются.

## Проверяемые границы

- `csv_get_requests = {source["access_audit"]["csv_get_requests"]}`;
- `csv_body_bytes_received = {source["access_audit"]["csv_body_bytes_received"]}`;
- `uniform_role_draws = {source["access_audit"]["uniform_role_draws"]}`;
- `measured_detector_replays = {source["access_audit"]["measured_detector_replays"]}`;
- source-audit SHA-256 `{stop["bindings"]["source_audit_sha256"]}`;
- preregistration SHA-256 `{stop["bindings"]["preregistration_sha256"]}`;
- protocol SHA-256 `{stop["bindings"]["protocol_sha256"]}`;
- code SHA-256 `{stop["bindings"]["code_sha256"]}`.
"""


def stage_stop() -> dict:
    if any(path.exists() for path in (SOURCE_AUDIT, PREREGISTRATION, STOP, REPORT)):
        checks = stage_verify()
        return {"status": "existing_valid_stop", "checks": len(checks), "stop_sha256": sha_file(STOP)}

    audited_utc = datetime.now(UTC).isoformat().replace("+00:00", "Z")
    source = build_source_audit(audited_utc)
    prereg = build_preregistration(source)
    source_sha = write_new(SOURCE_AUDIT, source)
    prereg_sha = write_new(PREREGISTRATION, prereg)
    stop = {
        "schema": "fleetcal.e144.stop.v1",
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
            "csv_get_requests": 0,
            "csv_body_bytes_received": 0,
            "pool_batches_opened": 0,
            "random_role_draws": 0,
            "measured_replays": 0,
            "enumerated_roles": 0,
        },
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
        "csv_get_requests": 0,
        "pool_batches_opened": 0,
        "random_role_draws": 0,
        "measured_replays": 0,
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
        "status": stop["status"] == "STOP_BEFORE_SIGNAL",
        "reuse_gate_failed": source["reuse_gate"]["passes"] is False,
        "normal_ids_confirmed": source["documented_structure"]["normal_reference_ids"] == list(range(1, 37)),
        "dimensions_documented": source["documented_structure"]["feature_count"] == 10,
        "source_binding": stop["bindings"]["source_audit_sha256"] == sha_file(SOURCE_AUDIT),
        "prereg_binding": stop["bindings"]["preregistration_sha256"] == sha_file(PREREGISTRATION),
        "protocol_binding": stop["bindings"]["protocol_sha256"] == sha_file(HERE / "README.md"),
        "code_binding": stop["bindings"]["code_sha256"] == sha_file(Path(__file__)),
        "source_to_prereg_binding": prereg["source_audit_sha256"] == sha_file(SOURCE_AUDIT),
        "river_version": prereg["versions"]["river"] == "0.26.1",
        "fixed_pool": prereg["development_batches"] == list(range(1, 17))
        and prereg["pool_batches"] == list(range(17, 37)),
        "fixed_recipe": prereg["detector"]["model"] == {"class": "river.anomaly.HalfSpaceTrees", **HST_ARGS},
        "score_before_learn": prereg["detector"]["pipeline_semantics"]["current_sample_updates_scaler_before_its_score"]
        is False,
        "no_csv_get": source["access_audit"]["csv_get_requests"] == 0
        and source["access_audit"]["csv_body_bytes_received"] == 0,
        "no_pool_signal": source["access_audit"]["preview_pool_17_36_exposed"] is False,
        "preview_disclosed": source["access_audit"]["search_index_preview_rows_exposed"] == 10,
        "no_randomization": stop["counters"]["random_role_draws"] == 0,
        "no_measured_replay": stop["counters"]["measured_replays"] == 0,
        "no_resume": stop["resume_allowed"] is False,
        "canonical_results": all(
            path.read_bytes() == canonical_bytes(read_json(path)) for path in (SOURCE_AUDIT, PREREGISTRATION, STOP)
        ),
        "results_inventory": set(RESULTS.iterdir()) == {SOURCE_AUDIT, PREREGISTRATION, STOP},
        "no_signal_or_csv_files": not any(HERE.rglob("*.csv"))
        and not any(HERE.rglob("*.parquet"))
        and not any(HERE.rglob("*.npz")),
        "report_exact": REPORT.read_text(encoding="utf-8") == render_report(source, prereg, stop),
        "read_only_verification": True,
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
