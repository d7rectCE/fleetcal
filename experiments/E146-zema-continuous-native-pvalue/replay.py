"""Staged random-role p-values for continuous native River HST scores."""

from __future__ import annotations

import argparse
import copy
import hashlib
import io
import json
import os
import platform
import secrets
import sys
from collections import Counter
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

import numpy as np
import river
from river.anomaly import HalfSpaceTrees

from fleetcal import PeriodCalibration, PeriodMonitor

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
REPORT = HERE / "report" / "REPORT.md"
ARCHIVE = HERE.parent / "E05J-real-score-transfer" / "input" / "hydraulics.zip"
E142_FREEZE = HERE.parent / "E142-zema-native-utility" / "results" / "fit-select-freeze.json"
E142_MANIFEST = HERE.parent / "E142-zema-native-utility" / "results" / "metadata-manifest.json"
E143_METADATA = HERE.parent / "E143-zema-native-rank" / "results" / "metadata.json"

ARCHIVE_SHA = "24128aad2ee45eea7e6b63ebbd9992cdf25d0483a2cebefbfc13bc69079af1f2"
E142_FREEZE_SHA = "5d67148c2a6d18ad0e8a33937ab6d5b7005794a37cb1a9fe5a84b588de29536e"
E142_MANIFEST_SHA = "0de68156aaf1dbec9c3b60b1df1a25e8bec9dc87868fd7c95970983bd3aa016a"
E143_METADATA_SHA = "2bd8a1932c2028b9dba335d5589b504d1b079d1855185077a8467eb2c8cc7a0f"
ROW_FACTOR_SHA = "799971d5202955ac99ea1724c00071bbc9e4a4e60d6e2b04d53bd007b1705f38"

HORIZON = 60
POOL_SIZE = 48
FIT_ROWS = 8
FEATURE = "abs_residual_scaled"
LEVEL = 0.05
RUN_LIMIT_SECONDS = 120.0
HST_ARGS = {
    "n_trees": 10,
    "height": 8,
    "window_size": 128,
    "seed": 42,
    "limits": {FEATURE: (0.0, 1.0)},
}

METADATA = RESULTS / "metadata.json"
SMOKE = RESULTS / "toy-smoke.json"
PREREG = RESULTS / "preregistration.json"
PREPARED = RESULTS / "prepared-receipt.json"
RANDOMIZATION = RESULTS / "randomization-receipt.json"
PRIMARY = RESULTS / "primary-result.json"
ENUMERATION = RESULTS / "role-enumeration.json"
STOP = RESULTS / "stopped-receipt.json"
AMENDMENT = RESULTS / "protocol-amendment.json"
AMENDMENT_2 = RESULTS / "protocol-amendment-2.json"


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
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    return sha_bytes(data)


def write_exclusive_receipt(value: object) -> str:
    RANDOMIZATION.parent.mkdir(parents=True, exist_ok=True)
    data = canonical_bytes(value)
    descriptor = os.open(
        RANDOMIZATION,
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


def versions() -> dict:
    return {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "river": river.__version__,
        "implementation": sys.implementation.name,
    }


def new_hst() -> HalfSpaceTrees:
    return HalfSpaceTrees(**HST_ARGS)


def validate_complete_path(values: np.ndarray) -> np.ndarray:
    path = np.asarray(values, dtype=float)
    if path.shape != (HORIZON,) or not np.isfinite(path).all():
        raise ValueError("path must contain exactly 60 finite measured seconds")
    return path


def train_hst(values: list[float]) -> HalfSpaceTrees:
    if len(values) != FIT_ROWS * HORIZON or not np.isfinite(values).all():
        raise ValueError("HST training requires exactly 480 finite values")
    detector = new_hst()
    for value in values:
        detector.learn_one({FEATURE: float(value)})
    return detector


def score_path(trained: HalfSpaceTrees, values: np.ndarray) -> list[float]:
    detector = copy.deepcopy(trained)
    output = []
    for value in validate_complete_path(values):
        features = {FEATURE: float(value)}
        output.append(float(detector.score_one(features)))
        detector.learn_one(features)
    if len(output) != HORIZON or not np.isfinite(output).all():
        raise ValueError("native HST replay did not yield 60 finite scores")
    return output


def rank_path(scores: list[float], reference_maxima: list[float]) -> dict:
    if len(scores) != HORIZON or len(reference_maxima) != POOL_SIZE - 1:
        raise ValueError("unexpected score/reference dimensions")
    calibration = PeriodCalibration(
        reference_maxima,
        horizon=HORIZON,
        level=LEVEL,
        null_basis="empirical",
    )
    monitor = PeriodMonitor(calibration)
    p_at_tick = []
    running_min = []
    reference_ge = []
    current = 1.0
    for score in scores:
        ge = sum(value >= score for value in reference_maxima)
        point = (1 + ge) / POOL_SIZE
        current = min(current, point)
        monitor.observe(score)
        result = monitor.result()
        if result.tail != current or result.rank_tail != current or result.p_value is not None:
            raise AssertionError("PeriodMonitor empirical-tail cross-check failed")
        reference_ge.append(ge)
        p_at_tick.append(point)
        running_min.append(current)
    period_p = running_min[-1]
    first_min_tick = next(index + 1 for index, value in enumerate(running_min) if value == period_p)
    return {
        "native_score": list(map(float, scores)),
        "reference_ge": reference_ge,
        "p_at_tick": p_at_tick,
        "running_min": running_min,
        "p_period": period_p,
        "first_final_min_tick": first_min_tick,
        "period_monitor_crosscheck": True,
        "period_calibration_null_basis": "empirical",
        "period_calibration_p_value": None,
    }


def role_rank(score_paths: list[list[float]], role: int) -> dict:
    maxima = [max(path) for path in score_paths]
    references = maxima[:role] + maxima[role + 1 :]
    result = rank_path(score_paths[role], references)
    result["reference_maxima"] = references
    return result


def toy_smoke() -> dict:
    train = [((index * 37) % 211) / 210 for index in range(256)]
    probe = np.asarray([((index * 19 + 7) % 101) / 100 for index in range(HORIZON)], dtype=float)

    trained = new_hst()
    for value in train:
        trained.learn_one({FEATURE: value})
    copied_scores = score_path(trained, probe)
    original_scores = []
    original = copy.deepcopy(trained)
    for value in probe:
        features = {FEATURE: float(value)}
        original_scores.append(float(original.score_one(features)))
        original.learn_one(features)
    state_copy_equivalence = copied_scores == original_scores

    independent = new_hst()
    for value in train:
        independent.learn_one({FEATURE: value})
    direct_scores = score_path(independent, probe)
    native_score_parity = copied_scores == direct_scores

    prefix = probe[:23]
    future_a = np.concatenate([prefix, np.zeros(HORIZON - len(prefix))])
    future_b = np.concatenate([prefix, np.ones(HORIZON - len(prefix))])
    future_prefix_invariance = (
        score_path(trained, future_a)[: len(prefix)] == score_path(trained, future_b)[: len(prefix)]
    )

    missing_rejected = incomplete_rejected = False
    try:
        validate_complete_path(np.r_[np.zeros(HORIZON - 1), np.nan])
    except ValueError:
        missing_rejected = True
    try:
        validate_complete_path(np.zeros(HORIZON - 1))
    except ValueError:
        incomplete_rejected = True

    toy_scores = [0.8] * HORIZON
    toy_references = [0.8, 0.8] + [0.2] * (POOL_SIZE - 3)
    ranked = rank_path(toy_scores, toy_references)
    ties_ge = ranked["p_at_tick"][0] == 3 / POOL_SIZE
    batch_min_distinct = ranked["p_at_tick"][-1] == ranked["running_min"][-1]
    passed = all(
        (
            state_copy_equivalence,
            native_score_parity,
            future_prefix_invariance,
            missing_rejected,
            incomplete_rejected,
            ties_ge,
            batch_min_distinct,
            ranked["period_monitor_crosscheck"],
        )
    )
    if not passed:
        raise AssertionError("HST toy smoke failed")
    return {
        "status": "passed",
        "state_copy_equivalence": state_copy_equivalence,
        "exact_native_score_parity_direct_river_replay": native_score_parity,
        "future_prefix_invariance": future_prefix_invariance,
        "missing_rejected": missing_rejected,
        "incomplete_rejected": incomplete_rejected,
        "ties_ge": ties_ge,
        "p_at_tick_running_min_batch_min_distinguished": batch_min_distinct,
        "period_monitor_crosscheck": True,
        "real_signal_members_opened": [],
    }


def metadata_objects() -> tuple[dict, dict, dict]:
    hashes = {
        "archive_sha256": sha_file(ARCHIVE),
        "e142_freeze_sha256": sha_file(E142_FREEZE),
        "e142_manifest_sha256": sha_file(E142_MANIFEST),
        "e143_metadata_sha256": sha_file(E143_METADATA),
    }
    expected = {
        "archive_sha256": ARCHIVE_SHA,
        "e142_freeze_sha256": E142_FREEZE_SHA,
        "e142_manifest_sha256": E142_MANIFEST_SHA,
        "e143_metadata_sha256": E143_METADATA_SHA,
    }
    if hashes != expected:
        raise ValueError({key: (hashes[key], expected[key]) for key in hashes if hashes[key] != expected[key]})

    freeze = read_json(E142_FREEZE)
    manifest = read_json(E142_MANIFEST)
    e143 = read_json(E143_METADATA)
    fit_indices = list(map(int, manifest["allowlist"]["roles"]["fit"]))
    first_rows = list(map(int, manifest["allowlist"]["first_rows"]))
    fit_settings = manifest["role_settings"]["fit"]
    fit_records = sorted(
        (
            {"row_id": first_rows[index], "factors": list(map(int, setting))}
            for index, setting in zip(fit_indices, fit_settings, strict=True)
        ),
        key=lambda item: item["row_id"],
    )
    pool_rows = list(map(int, e143["ordered_rows"]))
    pool_factors = [list(map(int, factors)) for factors in e143["ordered_factors"]]
    fit_rows = [item["row_id"] for item in fit_records]
    if len(fit_rows) != FIT_ROWS or len(set(fit_rows)) != FIT_ROWS:
        raise ValueError("E142 fit rows are not eight unique rows")
    if set(fit_rows) & set(pool_rows):
        raise RuntimeError("STOP: E142 train intersects E143 ordinal2 pool")
    if sorted(e143["forecast_freeze"]["actual_fit_rows"]) != fit_rows:
        raise ValueError("E142/E143 fit-row binding mismatch")
    if e143["row_factor_sha256"] != ROW_FACTOR_SHA or len(pool_rows) != POOL_SIZE:
        raise ValueError("E143 pool binding mismatch")
    if pool_factors != sorted(pool_factors) or len(set(pool_rows)) != POOL_SIZE:
        raise ValueError("E143 pool is not the unique lexicographic 48-role pool")
    forecast = np.asarray(freeze["forecast"][0], dtype=float)
    scale = float(freeze["scale"][0])
    if forecast.shape != (HORIZON,) or not np.isfinite(forecast).all() or not scale > 0:
        raise ValueError("unexpected frozen E142 TS1 phase/scale")

    metadata = {
        "schema": "fleetcal.e146.metadata.v1",
        "source": {
            **hashes,
            "signal_member_allowed": "TS1.txt",
            "signal_members_opened": [],
            "PS1_allowed": False,
            "TS2_allowed": False,
        },
        "train": {
            "selection": "E142 first stable cooling=100 fit rows",
            "records_sorted_by_row_id": fit_records,
            "rows": fit_rows,
            "values": FIT_ROWS * HORIZON,
        },
        "pool": {
            "selection": "E143 ordinal2 stable=0 cooling=100",
            "records": [
                {"role": role, "row_id": row, "factors": factors}
                for role, (row, factors) in enumerate(zip(pool_rows, pool_factors, strict=True))
            ],
            "ordered_rows": pool_rows,
            "ordered_factors": pool_factors,
            "row_factor_sha256": ROW_FACTOR_SHA,
            "size": POOL_SIZE,
        },
        "train_pool_intersection": [],
        "frozen_e142_ts1": {"forecast": forecast.tolist(), "scale": scale},
        "reuse_scope": {
            "historically_used_zema_rows": True,
            "fresh_unseen_future_iid_claim": False,
            "null_description": "stable=0 cooling=100, fixed varying settings, one TS1 address",
        },
    }
    prereg = {
        "schema": "fleetcal.e146.preregistration.v1",
        "experiment": "E146-zema-continuous-native-pvalue",
        "code_sha256": sha_file(Path(__file__)),
        "protocol_sha256": sha_file(HERE / "README.md"),
        "metadata_sha256": sha_bytes(canonical_bytes(metadata)),
        "versions": versions(),
        "input": "abs(TS1 - frozen E142 TS1 forecast) / frozen E142 TS1 scale",
        "scaler": {
            "fit_values": 480,
            "range": [0.0, 1.0],
            "rule": "(r-min_train)/(max_train-min_train)",
            "out_of_range": "linear extrapolation without clipping",
            "updates_on_measured_pool": False,
        },
        "detector": {"class": "river.anomaly.HalfSpaceTrees", **HST_ARGS},
        "training_order": "ascending E142 fit row-id, then seconds 1..60; learn_one only",
        "measured_replay": "deepcopy common trained HST; each tick score_one strictly before learn_one",
        "eligible_ticks": [1, HORIZON],
        "p_rule": "(1 + number of 47 reference path maxima >= current native score) / 48",
        "period_rule": "running minimum through tick 60",
        "ties": ">=",
        "randomization": "one secrets.randbelow(48), durable O_EXCL receipt, no reroll",
        "scope": "exact random-role design p conditional on fixed pool; not exchangeable/calendar/future/production/720h",
        "raw_or_residual_paths_saved": False,
    }
    return metadata, prereg, toy_smoke()


def validate_prepared(*, check_archive: bool = True) -> tuple[dict, dict, dict]:
    if not all(path.exists() for path in (METADATA, SMOKE, PREREG, PREPARED)):
        raise RuntimeError("run --prepare first")
    metadata, smoke, prereg, prepared = map(read_json, (METADATA, SMOKE, PREREG, PREPARED))
    current_bindings = {
        "metadata_sha256": sha_file(METADATA),
        "smoke_sha256": sha_file(SMOKE),
        "preregistration_sha256": sha_file(PREREG),
        "code_sha256": sha_file(Path(__file__)),
        "protocol_sha256": sha_file(HERE / "README.md"),
        "e142_freeze_sha256": sha_file(E142_FREEZE),
        "e142_manifest_sha256": sha_file(E142_MANIFEST),
        "e143_metadata_sha256": sha_file(E143_METADATA),
        "versions": versions(),
    }
    if check_archive:
        current_bindings["archive_sha256"] = sha_file(ARCHIVE)
    else:
        current_bindings["archive_sha256"] = ARCHIVE_SHA
    bindings = prepared["bindings"]
    differing = {key for key in bindings if bindings[key] != current_bindings[key]}
    if differing:
        if differing != {"code_sha256"} or not AMENDMENT.exists():
            raise RuntimeError(f"prepared bindings changed: {sorted(differing)}")
        amendment = read_json(AMENDMENT)
        last_code = amendment["new_code_sha256"]
        amendment_valid = (
            amendment["old_code_sha256"] == bindings["code_sha256"]
            and amendment["protocol_sha256"] == bindings["protocol_sha256"]
            and amendment["scientific_results_changed"] is False
            and amendment["signal_access"] is False
        )
        if AMENDMENT_2.exists():
            amendment_2 = read_json(AMENDMENT_2)
            amendment_valid = amendment_valid and (
                amendment_2["old_code_sha256"] == last_code
                and amendment_2["new_code_sha256"] == current_bindings["code_sha256"]
                and amendment_2["protocol_sha256"] == bindings["protocol_sha256"]
                and amendment_2["scientific_results_changed"] is False
                and amendment_2["signal_access"] is False
            )
        else:
            amendment_valid = amendment_valid and last_code == current_bindings["code_sha256"]
        if not amendment_valid:
            raise RuntimeError("verify-only amendment binding mismatch")
    if prereg["code_sha256"] != bindings["code_sha256"] or prereg["protocol_sha256"] != bindings["protocol_sha256"]:
        raise RuntimeError("code/protocol changed after prepare")
    if smoke["status"] != "passed" or smoke["real_signal_members_opened"]:
        raise RuntimeError("toy smoke not clean")
    if metadata["source"]["signal_members_opened"]:
        raise RuntimeError("prepare accessed a signal member")
    return metadata, prereg, bindings


def stage_prepare() -> dict:
    started = perf_counter()
    if any(path.exists() for path in (METADATA, SMOKE, PREREG, PREPARED)):
        metadata, _, _ = validate_prepared()
        return {"status": "existing_valid_prepare", "pool_rows": len(metadata["pool"]["ordered_rows"])}
    metadata, prereg, smoke = metadata_objects()
    metadata_sha = write_new(METADATA, metadata)
    smoke_sha = write_new(SMOKE, smoke)
    prereg_sha = write_new(PREREG, prereg)
    bindings = {
        "metadata_sha256": metadata_sha,
        "smoke_sha256": smoke_sha,
        "preregistration_sha256": prereg_sha,
        "code_sha256": sha_file(Path(__file__)),
        "protocol_sha256": sha_file(HERE / "README.md"),
        "e142_freeze_sha256": sha_file(E142_FREEZE),
        "e142_manifest_sha256": sha_file(E142_MANIFEST),
        "e143_metadata_sha256": sha_file(E143_METADATA),
        "versions": versions(),
        "archive_sha256": sha_file(ARCHIVE),
    }
    prepared = {
        "schema": "fleetcal.e146.prepared.v1",
        "status": "ready_before_signal_parse",
        "bindings": bindings,
        "fit_rows": FIT_ROWS,
        "pool_rows": POOL_SIZE,
        "train_pool_intersection": [],
        "smoke_status": "passed",
        "signal_members_opened": [],
        "elapsed_seconds": perf_counter() - started,
    }
    digest = write_new(PREPARED, prepared)
    return {"status": prepared["status"], "prepared_sha256": digest, "elapsed_seconds": prepared["elapsed_seconds"]}


def draw_bindings(*, check_archive: bool = True) -> dict:
    _, _, bindings = validate_prepared(check_archive=check_archive)
    return {**bindings, "prepared_receipt_sha256": sha_file(PREPARED)}


def stage_draw() -> dict:
    bindings = draw_bindings()
    if RANDOMIZATION.exists():
        receipt = read_json(RANDOMIZATION)
        if receipt.get("bindings") != bindings or not 0 <= receipt.get("J", -1) < POOL_SIZE:
            raise RuntimeError("invalid existing randomization receipt; refusing reroll")
        return {"status": "existing_valid_receipt", "J": receipt["J"], "sha256": sha_file(RANDOMIZATION)}
    receipt = {
        "schema": "fleetcal.e146.randomization.v1",
        "J": secrets.randbelow(POOL_SIZE),
        "population": POOL_SIZE,
        "api": "python.secrets.randbelow",
        "external_seed_or_J_accepted": False,
        "reroll_allowed": False,
        "bindings": bindings,
        "durability": {"creation": "os.open O_CREAT|O_EXCL", "file_flush": True, "file_fsync": True},
    }
    digest = write_exclusive_receipt(receipt)
    return {"status": "drawn_once", "J": receipt["J"], "sha256": digest}


def validated_receipt(*, check_archive: bool = True) -> tuple[dict, dict]:
    if not RANDOMIZATION.exists():
        raise RuntimeError("run --draw first")
    bindings = draw_bindings(check_archive=check_archive)
    receipt = read_json(RANDOMIZATION)
    if receipt.get("bindings") != bindings or not 0 <= receipt.get("J", -1) < POOL_SIZE:
        raise RuntimeError("randomization receipt mismatch")
    return receipt, bindings


def stream_registered_rows(rows: set[int]) -> tuple[dict[int, np.ndarray], dict[int, int]]:
    output: dict[int, np.ndarray] = {}
    samples_per_second: dict[int, int] = {}
    with (
        ZipFile(ARCHIVE) as archive,
        archive.open("TS1.txt") as binary,
        io.TextIOWrapper(binary, encoding="ascii") as text,
    ):
        for row_id, line in enumerate(text):
            if row_id not in rows:
                continue
            values = np.fromstring(line, sep=" ", dtype=float)
            if values.size <= 0 or values.size % HORIZON or not np.isfinite(values).all():
                raise ValueError(f"incomplete/nonfinite registered TS1 row {row_id}")
            per_second = values.size // HORIZON
            path = values.reshape(HORIZON, per_second).mean(axis=1)
            output[row_id] = validate_complete_path(path)
            samples_per_second[row_id] = int(per_second)
    missing = sorted(rows - set(output))
    if missing:
        raise ValueError(f"missing registered TS1 rows: {missing}")
    return output, samples_per_second


def stop_after_draw(reason: str, receipt: dict) -> None:
    if not STOP.exists():
        write_new(
            STOP,
            {
                "schema": "fleetcal.e146.stop.v1",
                "status": "STOP_BEFORE_PUBLICATION",
                "reason": reason,
                "J": receipt["J"],
                "receipt_sha256": sha_file(RANDOMIZATION),
                "reroll": False,
                "replacement_path": False,
            },
        )


def stage_run() -> dict:
    started = perf_counter()
    receipt, bindings = validated_receipt()
    if PRIMARY.exists():
        primary = read_json(PRIMARY)
        return {"status": "existing_primary", "J": primary["J"], "sha256": sha_file(PRIMARY)}
    if STOP.exists():
        raise RuntimeError("experiment has a durable STOP receipt")
    metadata = read_json(METADATA)
    train_records = metadata["train"]["records_sorted_by_row_id"]
    pool_records = metadata["pool"]["records"]
    all_rows = {int(item["row_id"]) for item in train_records + pool_records}
    try:
        measured, rates = stream_registered_rows(all_rows)
        forecast = np.asarray(metadata["frozen_e142_ts1"]["forecast"], dtype=float)
        phase_scale = float(metadata["frozen_e142_ts1"]["scale"])
        train_residuals = []
        for record in train_records:
            row = measured[int(record["row_id"])]
            train_residuals.extend((np.abs(row - forecast) / phase_scale).tolist())
        scaler_min = float(min(train_residuals))
        scaler_max = float(max(train_residuals))
        if not np.isfinite([scaler_min, scaler_max]).all() or not scaler_max > scaler_min:
            raise ValueError("fit-only minmax scaler has no finite positive range")

        scaled_train = [(value - scaler_min) / (scaler_max - scaler_min) for value in train_residuals]
        trained = train_hst(scaled_train)
        score_paths = []
        for record in pool_records:
            row = measured[int(record["row_id"])]
            residual = np.abs(row - forecast) / phase_scale
            scaled = (residual - scaler_min) / (scaler_max - scaler_min)
            score_paths.append(score_path(trained, scaled))
        actual = role_rank(score_paths, int(receipt["J"]))
        elapsed = perf_counter() - started
        if elapsed >= RUN_LIMIT_SECONDS:
            raise TimeoutError(f"measured run exceeded {RUN_LIMIT_SECONDS} seconds")
    except Exception as error:
        stop_after_draw(str(error), receipt)
        raise

    tick = actual["first_final_min_tick"]
    example = {
        "tick": tick,
        "native_score": actual["native_score"][tick - 1],
        "reference_ge": actual["reference_ge"][tick - 1],
        "p_at_tick": actual["p_at_tick"][tick - 1],
        "running_min": actual["running_min"][tick - 1],
    }
    primary = {
        "schema": "fleetcal.e146.primary.v1",
        "status": "primary_saved_before_role_enumeration",
        "J": int(receipt["J"]),
        "test_row": int(pool_records[int(receipt["J"])]["row_id"]),
        "test_factors": pool_records[int(receipt["J"])]["factors"],
        "bindings": {
            **bindings,
            "randomization_receipt_sha256": sha_file(RANDOMIZATION),
            "metadata_sha256": sha_file(METADATA),
        },
        "detector": {
            "class": "river.anomaly.HalfSpaceTrees",
            **HST_ARGS,
            "training_values": FIT_ROWS * HORIZON,
            "trained_state_summary": {
                "trees": len(trained.trees),
                "counter": trained.counter,
                "first_window": trained._first_window,
                "model_exported": False,
            },
        },
        "scaler": {
            "minimum": scaler_min,
            "maximum": scaler_max,
            "range": [0.0, 1.0],
            "clipped": False,
            "measured_updates": 0,
        },
        "score_paths": score_paths,
        "actual": actual,
        "actual_tick_example": example,
        "scope": {
            "design_p": "one uniform test role conditional on fixed measured 48-path pool",
            "calendar_iid_or_exchangeability": False,
            "future_or_production_or_720h": False,
            "single_address": "TS1",
            "all_paths_stable_cooling_100_varying_settings": True,
            "ordinal_p_value_issued": False,
        },
        "access_audit": {
            "opened_zip_members": ["TS1.txt"],
            "registered_fit_rows": FIT_ROWS,
            "registered_pool_rows": POOL_SIZE,
            "unique_registered_rows": len(all_rows),
            "unregistered_rows_parsed": 0,
            "PS1_opened": False,
            "TS2_opened": False,
            "raw_TS_saved": False,
            "residual_or_scaled_paths_saved": False,
            "samples_per_second_counts": dict(Counter(rates.values())),
        },
        "elapsed_seconds": elapsed,
        "run_limit_seconds": RUN_LIMIT_SECONDS,
    }
    digest = write_new(PRIMARY, primary)
    return {
        "status": primary["status"],
        "J": primary["J"],
        "p_period": actual["p_period"],
        "example": example,
        "elapsed_seconds": elapsed,
        "sha256": digest,
    }


def build_enumeration(primary: dict) -> dict:
    paths = primary["score_paths"]
    records = []
    for role in range(POOL_SIZE):
        ranked = role_rank(paths, role)
        records.append(
            {
                "role": role,
                "row_id": read_json(METADATA)["pool"]["records"][role]["row_id"],
                "factors": read_json(METADATA)["pool"]["records"][role]["factors"],
                "p_period": ranked["p_period"],
                "first_final_min_tick": ranked["first_final_min_tick"],
                "path_maximum": max(paths[role]),
            }
        )
    q_checks = []
    all_pass = True
    for k in range(POOL_SIZE + 1):
        q = k / POOL_SIZE
        hits = sum(item["p_period"] <= q for item in records)
        passed = hits <= k
        all_pass &= passed
        q_checks.append({"q": q, "allowed_roles": k, "hits": hits, "passes": passed})
    maxima_counts = Counter(item["path_maximum"] for item in records)
    tied = {str(value): count for value, count in sorted(maxima_counts.items()) if count > 1}
    period_values = [item["p_period"] for item in records]
    hits_005 = sum(value <= LEVEL for value in period_values)
    actual_reproduced = period_values[primary["J"]] == primary["actual"]["p_period"]
    distinct_ranks = sorted(set(period_values))
    status = (
        "completed_with_rank_variation" if len(distinct_ranks) > 1 else "completed_all_period_ranks_tied_noninformative"
    )
    summary = {
        "schema": "fleetcal.e146.enumeration.v1",
        "status": status,
        "bindings": {
            "primary_result_sha256": sha_file(PRIMARY),
            "randomization_receipt_sha256": sha_file(RANDOMIZATION),
            "actual_J": primary["J"],
        },
        "records": records,
        "p_period_by_role": period_values,
        "first_final_min_tick_by_role": [item["first_final_min_tick"] for item in records],
        "role_count": len(records),
        "actual_role_reproduced": actual_reproduced,
        "q_grid_checks": q_checks,
        "all_q_tie_conservative_superuniform": all_pass,
        "resolution": 1 / POOL_SIZE,
        "distinct_period_ranks": distinct_ranks,
        "distinct_period_rank_count": len(distinct_ranks),
        "ties": {
            "distinct_path_maxima": len(maxima_counts),
            "tied_maximum_groups": len(tied),
            "roles_in_tied_maximum_groups": sum(tied.values()),
            "tied_maximum_values": tied,
        },
        "design_probability_p_period_le_005": hits_005 / POOL_SIZE,
        "p_period_le_005_hits": hits_005,
        "p_period_le_005_bound_passes": hits_005 <= int(LEVEL * POOL_SIZE),
        "period_monitor_crosschecks": POOL_SIZE * HORIZON,
        "interpretation": {
            "signal_replay_performed": False,
            "new_role_drawn": False,
            "binomial_interval_or_power_claim": False,
            "park_or_720h_claim": False,
        },
    }
    if not (actual_reproduced and all_pass and summary["p_period_le_005_bound_passes"]):
        raise AssertionError("finite-role super-uniformity audit failed")
    return summary


def render_report(primary: dict, enumeration: dict) -> str:
    example = primary["actual_tick_example"]
    ties = enumeration["ties"]
    status_text = (
        "Итоговые ранги различаются; техническая p-value-аннотация воспроизведена."
        if enumeration["distinct_period_rank_count"] > 1
        else "Все итоговые ранги совпали: технический replay корректен, но полезной ранговой вариации нет."
    )
    if AMENDMENT_2.exists():
        deviation = (
            "После результата исправлены только три инвертированных boolean-флага read-only verify и "
            "сериализация одного `numpy.bool_` в его выводе; цепочка code SHA записана в двух "
            "protocol-amendment receipts. Signal replay, роль, скоры и ранги не менялись."
        )
    elif AMENDMENT.exists():
        deviation = (
            "После результата исправлены только три инвертированных boolean-флага read-only verify; "
            "старый и новый code SHA связаны `protocol-amendment.json`. Signal replay, роль, скоры и ранги не менялись."
        )
    else:
        deviation = "Отклонений от замороженного протокола нет."
    return "\n".join(
        [
            "# E146. Непрерывный нативный score HST на ZeMA",
            "",
            "## Первичный результат случайной роли",
            "",
            (
                f"`J={primary['J']}`, row `{primary['test_row']}`, факторы `{primary['test_factors']}`; "
                f"итоговый `p_period={primary['actual']['p_period']:.12g}` после 60 обязательных тактов."
            ),
            "",
            (
                f"Числовой пример фактического такта первичного J: tick `{example['tick']}`, "
                f"`native_score={example['native_score']:.17g}`, reference maxima `>=` score: "
                f"`{example['reference_ge']}`, `p_at_tick={example['p_at_tick']:.12g}`, "
                f"`running_min={example['running_min']:.12g}`."
            ),
            "",
            (
                f"Fit-only scaler: min `{primary['scaler']['minimum']:.17g}`, max "
                f"`{primary['scaler']['maximum']:.17g}`, без clipping и без measured updates. "
                f"HST обучен на 480 значениях; после fit counter `{primary['detector']['trained_state_summary']['counter']}`, "
                f"first_window `{primary['detector']['trained_state_summary']['first_window']}`."
            ),
            "",
            "## Точная enumeration 48 ролей",
            "",
            (
                f"Super-uniformity на всей сетке с консервативными ties: "
                f"`{enumeration['all_q_tie_conservative_superuniform']}`. "
                f"Различных периодных рангов: `{enumeration['distinct_period_rank_count']}` — "
                f"`{enumeration['distinct_period_ranks']}`. Различных максимумов пути: "
                f"`{ties['distinct_path_maxima']}`; tie-групп: `{ties['tied_maximum_groups']}`; "
                f"ролей в tie-группах: `{ties['roles_in_tied_maximum_groups']}`."
            ),
            "",
            (
                f"Design-based `P(p_period<=0.05) = {enumeration['p_period_le_005_hits']}/48 = "
                f"{enumeration['design_probability_p_period_le_005']:.12g}`. Это точная доля равновероятных "
                "ролей фиксированного пула, без биномиального интервала и без оценки мощности."
            ),
            "",
            f"Статус: `{enumeration['status']}`. {status_text}",
            "",
            "## Запуск и проверки",
            "",
            (
                f"Measured run занял `{primary['elapsed_seconds']:.6f}` с при лимите "
                f"`{primary['run_limit_seconds']:.0f}` с. Открыт только `TS1.txt`: 8 train и 48 pool rows; "
                "PS1/TS2 и незарегистрированные строки не разбирались. Primary сохранён до enumeration."
            ),
            "",
            (
                "Каждый `native_score` получен публичным `score_one` строго до `learn_one`; p на такте, "
                "running minimum и итоговый минимум сохранены раздельно. `PeriodMonitor` сверил все "
                "арифметические хвосты при `null_basis=empirical`, поэтому внутренний `p_value` не выдавался "
                "как exchangeable."
            ),
            "",
            "## Научные ограничения",
            "",
            (
                "Это техническая конечнопулевая проверка другого готового детектора на уже использованных ZeMA rows, "
                "а не новая промышленная репликация. Физические циклы не объявляются независимыми; равномерность "
                "следует только из однократного случайного назначения роли условно на фиксированном пуле. Нет claims "
                "для будущих периодов, iid-календаря, парка, 720 ч, мощности или улучшения detection. "
                "E144/E145 не изменялись и не возобновлялись."
            ),
            "",
            "## Отклонения",
            "",
            deviation,
            "",
        ]
    )


def stage_enumerate() -> dict:
    if not PRIMARY.exists():
        raise RuntimeError("run --run first")
    primary = read_json(PRIMARY)
    if ENUMERATION.exists():
        enumeration = read_json(ENUMERATION)
        return {"status": "existing_enumeration", "roles": enumeration["role_count"], "sha256": sha_file(ENUMERATION)}
    enumeration = build_enumeration(primary)
    digest = write_new(ENUMERATION, enumeration)
    report = render_report(primary, enumeration)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    with REPORT.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(report)
        stream.flush()
        os.fsync(stream.fileno())
    return {
        "status": enumeration["status"],
        "roles": enumeration["role_count"],
        "distinct_period_ranks": enumeration["distinct_period_rank_count"],
        "p_period_le_005_hits": enumeration["p_period_le_005_hits"],
        "sha256": digest,
    }


def no_forbidden_payload(value: object) -> bool:
    forbidden = {"raw", "raw_ts", "measurements", "residual_paths", "scaled_paths", "hst_model"}
    if isinstance(value, dict):
        return not (forbidden & {key.lower() for key in value}) and all(
            no_forbidden_payload(item) for item in value.values()
        )
    if isinstance(value, list):
        return all(no_forbidden_payload(item) for item in value)
    return True


def stage_amend() -> dict:
    if AMENDMENT.exists():
        amendment = read_json(AMENDMENT)
        current_code = sha_file(Path(__file__))
        if amendment["new_code_sha256"] == current_code and not AMENDMENT_2.exists():
            return {"status": "existing_verify_only_amendment", "sha256": sha_file(AMENDMENT)}
        if AMENDMENT_2.exists():
            amendment_2 = read_json(AMENDMENT_2)
            if amendment_2["new_code_sha256"] != current_code:
                raise RuntimeError("existing second amendment does not bind current code")
            return {"status": "existing_second_verify_only_amendment", "sha256": sha_file(AMENDMENT_2)}
        amendment_2 = {
            "schema": "fleetcal.e146.amendment.v1",
            "status": "verify_output_serialization_fix_after_scientific_results",
            "old_code_sha256": amendment["new_code_sha256"],
            "new_code_sha256": current_code,
            "protocol_sha256": amendment["protocol_sha256"],
            "reason": "Read-only verify completed its checks but returned one numpy.bool_, which json.dumps cannot serialize.",
            "fix": "cast the finite-score check to built-in bool",
            "signal_access": False,
            "role_redrawn": False,
            "scientific_results_changed": False,
            "primary_result_sha256": sha_file(PRIMARY),
            "enumeration_sha256": sha_file(ENUMERATION),
        }
        digest = write_new(AMENDMENT_2, amendment_2)
        report = render_report(read_json(PRIMARY), read_json(ENUMERATION))
        with REPORT.open("w", encoding="utf-8", newline="\n") as stream:
            stream.write(report)
            stream.flush()
            os.fsync(stream.fileno())
        return {"status": amendment_2["status"], "sha256": digest}
    if not PRIMARY.exists() or not ENUMERATION.exists() or not PREPARED.exists():
        raise RuntimeError("verify-only amendment requires completed primary and enumeration")
    prepared = read_json(PREPARED)
    amendment = {
        "schema": "fleetcal.e146.amendment.v1",
        "status": "verify_only_fix_after_scientific_results",
        "old_code_sha256": prepared["bindings"]["code_sha256"],
        "new_code_sha256": sha_file(Path(__file__)),
        "protocol_sha256": prepared["bindings"]["protocol_sha256"],
        "reason": (
            "Read-only verify encoded the true assertions 'zip not opened', "
            "'signal replay not performed', and 'role not drawn' as False values, "
            "while its all(checks.values()) aggregator requires positive booleans."
        ),
        "fix": "rename the three checks to positive assertions and set them True",
        "signal_access": False,
        "role_redrawn": False,
        "scientific_results_changed": False,
        "primary_result_sha256": sha_file(PRIMARY),
        "enumeration_sha256": sha_file(ENUMERATION),
    }
    digest = write_new(AMENDMENT, amendment)
    report = render_report(read_json(PRIMARY), read_json(ENUMERATION))
    with REPORT.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(report)
        stream.flush()
        os.fsync(stream.fileno())
    return {"status": amendment["status"], "sha256": digest}


def stage_verify() -> dict:
    metadata, _, prepared_bindings = validate_prepared(check_archive=False)
    receipt, draw_checks = validated_receipt(check_archive=False)
    checks = {
        "read_only": True,
        "zip_not_opened": True,
        "signal_replay_not_performed": True,
        "role_not_drawn": True,
        "prepared_bindings": read_json(PREPARED)["bindings"] == prepared_bindings,
        "receipt_bindings": receipt["bindings"] == draw_checks,
        "receipt_exclusive_fsync": receipt["durability"]
        == {"creation": "os.open O_CREAT|O_EXCL", "file_flush": True, "file_fsync": True},
        "train_pool_intersection_empty": metadata["train_pool_intersection"] == [],
        "prepare_no_signals": metadata["source"]["signal_members_opened"] == [],
    }
    if PRIMARY.exists():
        primary = read_json(PRIMARY)
        score_array = np.asarray(primary["score_paths"], dtype=float)
        actual = role_rank(primary["score_paths"], primary["J"])
        checks.update(
            {
                "score_shape_48x60": score_array.shape == (POOL_SIZE, HORIZON),
                "scores_finite": bool(np.isfinite(score_array).all()),
                "primary_receipt_binding": primary["bindings"]["randomization_receipt_sha256"]
                == sha_file(RANDOMIZATION),
                "actual_rank_from_saved_scores": actual == primary["actual"],
                "run_bounded": primary["elapsed_seconds"] < primary["run_limit_seconds"] == RUN_LIMIT_SECONDS,
                "opened_only_TS1": primary["access_audit"]["opened_zip_members"] == ["TS1.txt"]
                and not primary["access_audit"]["PS1_opened"]
                and not primary["access_audit"]["TS2_opened"],
                "registered_rows_only": primary["access_audit"]["unique_registered_rows"] == FIT_ROWS + POOL_SIZE
                and primary["access_audit"]["unregistered_rows_parsed"] == 0,
                "no_forbidden_payload": no_forbidden_payload(primary),
            }
        )
    if ENUMERATION.exists():
        enumeration = read_json(ENUMERATION)
        rebuilt = build_enumeration(read_json(PRIMARY))
        checks.update(
            {
                "enumeration_from_saved_scores": enumeration == rebuilt,
                "all_q_bounds": enumeration["all_q_tie_conservative_superuniform"],
                "p005_bound": enumeration["p_period_le_005_bound_passes"],
                "report_exact": REPORT.exists()
                and REPORT.read_text(encoding="utf-8") == render_report(read_json(PRIMARY), enumeration),
            }
        )
    expected = {METADATA, SMOKE, PREREG, PREPARED, RANDOMIZATION}
    if PRIMARY.exists():
        expected.add(PRIMARY)
    if ENUMERATION.exists():
        expected.add(ENUMERATION)
    if STOP.exists():
        expected.add(STOP)
    if AMENDMENT.exists():
        expected.add(AMENDMENT)
    if AMENDMENT_2.exists():
        expected.add(AMENDMENT_2)
    checks["results_inventory"] = set(RESULTS.glob("*")) == expected
    checks["canonical_results"] = all(path.read_bytes() == canonical_bytes(read_json(path)) for path in expected)
    if not all(checks.values()):
        raise AssertionError({key: value for key, value in checks.items() if not value})
    return checks


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_mutually_exclusive_group(required=True)
    for name in ("prepare", "draw", "run", "enumerate", "amend", "verify"):
        stages.add_argument(f"--{name}", action="store_true")
    args = parser.parse_args()
    name = next(name for name in ("prepare", "draw", "run", "enumerate", "amend", "verify") if getattr(args, name))
    output = globals()[f"stage_{name}"]()
    print(json.dumps(output, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
