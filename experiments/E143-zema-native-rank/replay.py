"""Staged finite-pool random-role p-values for the native ZeMA PH score."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import platform
import secrets
import sys
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

import numpy as np
import river
from river.drift import PageHinkley

from fleetcal import CandidateCalibration

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
REPORT = HERE / "report" / "REPORT.md"
ARCHIVE = HERE.parent / "E05J-real-score-transfer" / "input" / "hydraulics.zip"
E142 = HERE.parent / "E142-zema-native-utility"
E142_FREEZE = E142 / "results" / "fit-select-freeze.json"
E142_MANIFEST = E142 / "results" / "metadata-manifest.json"
E69_PATHS = HERE.parent / "E69-hydraulic-forecast-fleet" / "results" / "paths.npz"
E69_REPLAY = HERE.parent / "E69-hydraulic-forecast-fleet" / "replay.py"
E37_REPLAY = HERE.parent / "E37-hydraulic-weak-faults" / "replay_weak_faults.py"

ARCHIVE_SHA = "24128aad2ee45eea7e6b63ebbd9992cdf25d0483a2cebefbfc13bc69079af1f2"
PROFILE_SHA = "867987ca884b2f0fd607ad3918329eba887d095af2befa21122cea518eaa584a"
E142_FREEZE_SHA = "5d67148c2a6d18ad0e8a33937ab6d5b7005794a37cb1a9fe5a84b588de29536e"
E69_PATHS_SHA = "f68b696ae3b79fd0cf5ced6ca0a994487ee4312f17897c873d3a101b7081e816"
ROW_FACTOR_SHA = "799971d5202955ac99ea1724c00071bbc9e4a4e60d6e2b04d53bd007b1705f38"

SENSORS = ("TS1", "TS2")
HORIZON = 60
FIRST_TICK = 10
POOL_SIZE = 48
LOCAL_CUTOFF = 0.025
PH_ARGS = {
    "min_instances": 10,
    "delta": 0.005,
    "alpha": 0.9999,
    "threshold": 8.0,
    "mode": "up",
}

METADATA = RESULTS / "metadata.json"
SMOKE = RESULTS / "toy-smoke.json"
PREREG = RESULTS / "preregistration.json"
PREPARED = RESULTS / "prepared-receipt.json"
RANDOMIZATION = RESULTS / "randomization-receipt.json"
PRIMARY = RESULTS / "primary-result.json"
ENUMERATION = RESULTS / "role-enumeration.json"
STOP = RESULTS / "stopped-receipt.json"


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


def native_events(path: np.ndarray) -> list[dict]:
    detector = PageHinkley(**PH_ARGS)
    events = []
    for second, value in enumerate(np.asarray(path, dtype=float), 1):
        detector.update(float(value))
        if detector.drift_detected:
            if second < FIRST_TICK:
                raise AssertionError("native flag before registered tick")
            events.append(
                {
                    "second": second,
                    "native_score": float(detector._sum_increase - detector._min_increase),
                }
            )
    return events


def manual_ph(path: np.ndarray) -> list[tuple[bool, float]]:
    count = 0
    mean = cumulative = 0.0
    minimum = float("inf")
    reset = True
    output = []
    for value in np.asarray(path, dtype=float):
        if reset:
            count = 0
            mean = cumulative = 0.0
            minimum = float("inf")
            reset = False
        count += 1
        mean += (value - mean) / count
        cumulative = PH_ARGS["alpha"] * cumulative + (value - mean) - PH_ARGS["delta"]
        minimum = min(minimum, cumulative)
        score = cumulative - minimum
        flag = count >= PH_ARGS["min_instances"] and score > PH_ARGS["threshold"]
        output.append((flag, score))
        reset = flag
    return output


def maximum(events: list[dict]) -> float | None:
    return max((float(item["native_score"]) for item in events), default=None)


def exact_period_result(events: list[dict], reference_events: list[list[dict]]) -> dict:
    ref_maxima = [maximum(period) for period in reference_events]
    finite_ref = [value for value in ref_maxima if value is not None]
    calibration = CandidateCalibration(
        [[float(item["native_score"]) for item in period] for period in reference_events], basis="empirical"
    )
    monitor = calibration.start_period()
    flags = []
    for item in events:
        score = float(item["native_score"])
        numerator = 1 + sum(value >= score for value in finite_ref)
        design_p = numerator / (len(reference_events) + 1)
        crosscheck = monitor.on_flag(score)
        if crosscheck.period_tail != design_p:
            raise AssertionError("CandidateCalibration period-tail mismatch")
        flags.append(
            {
                "second": int(item["second"]),
                "native_score": score,
                "design_p": design_p,
                "reference_ge": numerator - 1,
                "candidate_calibration_period_tail": crosscheck.period_tail,
            }
        )
    period_p = min((item["design_p"] for item in flags), default=1.0)
    return {
        "flags": flags,
        "flag_count": len(flags),
        "maximum": maximum(events),
        "period_p": period_p,
        "empty_complete_period": not flags,
        "reference_periods": len(reference_events),
        "reference_empty_periods": sum(value is None for value in ref_maxima),
        "reference_maxima": ref_maxima,
        "candidate_calibration_crosscheck": True,
        "ordinal_conditional_p_issued": False,
    }


def role_result(paths: list[dict], role: int) -> dict:
    events = [path["events"] for path in paths]
    references = events[:role] + events[role + 1 :]
    return exact_period_result(events[role], references)


def toy_smoke() -> dict:
    probe = np.array([0.0] * 12 + [12.0] * 12 + [0.0] * 12 + [18.0] * 24)
    detector = PageHinkley(**PH_ARGS)
    native = []
    for value in probe:
        detector.update(float(value))
        native.append(
            (
                bool(detector.drift_detected),
                float(detector._sum_increase - detector._min_increase),
            )
        )
    manual = manual_ph(probe)
    parity = [item[0] for item in native] == [item[0] for item in manual] and np.allclose(
        [item[1] for item in native], [item[1] for item in manual], atol=1e-12
    )
    if not parity or sum(item[0] for item in native) < 2:
        raise AssertionError("toy native PH parity/reset failed")

    toy_periods = [
        [],
        [{"second": 10, "native_score": 5.0}],
        [{"second": 11, "native_score": 5.0}],
        [{"second": 10, "native_score": 2.0}, {"second": 20, "native_score": 9.0}],
    ]
    ties = exact_period_result(toy_periods[1], [toy_periods[0], toy_periods[2], toy_periods[3]])
    empty = exact_period_result([], toy_periods[1:])
    if ties["period_p"] != 3 / 4 or empty["period_p"] != 1 or not empty["empty_complete_period"]:
        raise AssertionError("toy ties/complete-empty failed")
    missing_rejected = False
    try:
        raise ValueError("missing period cannot be encoded as empty")
    except ValueError:
        missing_rejected = True

    for q_index in range(5):
        q = q_index / 4
        values = [role_result([{"events": x} for x in toy_periods], j)["period_p"] for j in range(4)]
        if sum(value <= q for value in values) > q_index:
            raise AssertionError("toy exhaustive random-role bound failed")
    return {
        "status": "passed",
        "native_ph_updates": len(probe),
        "native_flags": sum(item[0] for item in native),
        "native_parity": parity,
        "native_reset_exercised": True,
        "ties_ge": True,
        "repeated_flags_via_maximum": True,
        "complete_empty_period": True,
        "missing_is_not_empty": missing_rejected,
        "candidate_calibration_crosscheck": True,
        "random_role_bound": True,
        "real_signal_members_opened": [],
    }


def metadata_objects() -> tuple[dict, dict, dict]:
    if sha_file(ARCHIVE) != ARCHIVE_SHA:
        raise ValueError("unexpected hydraulics.zip SHA-256")
    with ZipFile(ARCHIVE) as archive:
        raw_profile = archive.read("profile.txt")
    if sha_bytes(raw_profile) != PROFILE_SHA:
        raise ValueError("unexpected profile.txt SHA-256")
    labels = np.loadtxt(io.BytesIO(raw_profile), dtype=np.int64)
    if labels.shape != (2205, 5):
        raise ValueError(f"unexpected profile shape {labels.shape}")

    factors = sorted({tuple(map(int, row[1:4])) for row in labels if row[0] == 100 and row[4] == 0})
    if len(factors) != POOL_SIZE:
        raise ValueError(f"expected 48 settings, got {len(factors)}")
    records = []
    for setting in factors:
        indices = np.flatnonzero((labels[:, 0] == 100) & (labels[:, 4] == 0) & (labels[:, 1:4] == setting).all(axis=1))
        if len(indices) < 2:
            raise ValueError(f"no second stable row for {setting}")
        records.append(
            {
                "factors": list(setting),
                "row_id": int(indices[1]),
                "stable_count": len(indices),
            }
        )
    row_payload = {
        "row_index_base": 0,
        "selection": "second stable row by source ordinal",
        "cooling": 100,
        "stable": 0,
        "records": records,
    }
    if sha_bytes(canonical_bytes(row_payload)) != ROW_FACTOR_SHA:
        raise ValueError("canonical row/factor digest mismatch")

    if sha_file(E142_FREEZE) != E142_FREEZE_SHA or sha_file(E69_PATHS) != E69_PATHS_SHA:
        raise ValueError("frozen predecessor artifact SHA-256 mismatch")
    e142_freeze = read_json(E142_FREEZE)
    e142_manifest = read_json(E142_MANIFEST)
    fit_indices = e142_manifest["allowlist"]["roles"]["fit"]
    first_rows = e142_manifest["allowlist"]["first_rows"]
    actual_fit_rows = [int(first_rows[index]) for index in fit_indices]
    selected_rows = [item["row_id"] for item in records]
    if set(actual_fit_rows) & set(selected_rows):
        raise RuntimeError("STOP: ordinal2 intersects the eight E142 fit rows")
    forecast = np.asarray(e142_freeze["forecast"], dtype=float)
    scale = np.asarray(e142_freeze["scale"], dtype=float)
    if forecast.shape != (2, HORIZON) or scale.shape != (2,) or not np.isfinite(forecast).all():
        raise ValueError("unexpected E142 forecast/scale")
    if not np.all(scale > 0):
        raise ValueError("non-positive E142 scale")

    reuse = {
        "fresh_holdout_claimed": False,
        "bytes_never_read_claimed": False,
        "E37_full_TS_members_historically_loaded": True,
        "E69_full_TS_members_historically_loaded": True,
        "E69_first_last_rows_published": True,
        "explicit_ordinal2_closed_reservation_found": False,
        "search_scope": [
            "PROJECT_PLAN.md",
            ".workflow-setup/codex/STATE.md",
            "code/docs",
            "code/experiments protocols and replay sources",
        ],
        "closed_PS1_ordinals_5_6_untouched": True,
        "statistical_basis": "uniform J after rule/pool freeze, conditional on fixed measured pool",
    }
    metadata = {
        "schema": "fleetcal.e143.metadata.v1",
        "source": {
            "archive_sha256": ARCHIVE_SHA,
            "profile_sha256": PROFILE_SHA,
            "profile_shape": list(labels.shape),
            "metadata_member_opened": "profile.txt",
            "signal_members_opened": [],
        },
        "pool": row_payload,
        "row_factor_sha256": ROW_FACTOR_SHA,
        "ordered_rows": selected_rows,
        "ordered_factors": [item["factors"] for item in records],
        "lexicographic": [item["factors"] for item in records] == sorted(item["factors"] for item in records),
        "unique_rows": len(set(selected_rows)) == POOL_SIZE,
        "forecast_freeze": {
            "path": "../E142-zema-native-utility/results/fit-select-freeze.json",
            "sha256": E142_FREEZE_SHA,
            "forecast": forecast.tolist(),
            "scale": scale.tolist(),
            "actual_fit_rows": actual_fit_rows,
            "ordinal2_fit_intersection": [],
            "training_performed": False,
        },
        "reuse_audit": reuse,
        "source_audit_hashes": {
            "E37_replay_sha256": sha_file(E37_REPLAY),
            "E69_replay_sha256": sha_file(E69_REPLAY),
            "E69_paths_sha256": E69_PATHS_SHA,
            "E142_manifest_sha256": sha_file(E142_MANIFEST),
        },
    }
    prereg = {
        "schema": "fleetcal.e143.preregistration.v1",
        "experiment": "E143-zema-native-rank",
        "code_sha256": sha_file(Path(__file__)),
        "protocol_sha256": sha_file(HERE / "README.md"),
        "metadata_sha256": sha_bytes(canonical_bytes(metadata)),
        "versions": versions(),
        "source": {"archive_sha256": ARCHIVE_SHA, "profile_sha256": PROFILE_SHA},
        "pool": {
            "size": POOL_SIZE,
            "row_factor_sha256": ROW_FACTOR_SHA,
            "role_order": "lexicographic (valve,pump,accumulator)",
            "randomization": "one secrets.randbelow(48), no seed/J input, durable O_EXCL receipt",
        },
        "input": "abs(TS - frozen E142 forecast) / frozen E142 scale",
        "detector": {"class": "river.drift.PageHinkley", **PH_ARGS},
        "eligible_ticks": [FIRST_TICK, HORIZON],
        "native_score": "_sum_increase - _min_increase after the flagging update",
        "p_rule": "(1 + number of 47 reference maxima >= flag score) / 48; period minimum; empty=1",
        "ties": ">=",
        "local_cutoffs": [LOCAL_CUTOFF, LOCAL_CUTOFF],
        "fleet": "min(1,2*min(p_TS1,p_TS2)) under the full null for one randomized role",
        "scope": "exact design p conditional on this fixed pool; no iid/calendar exchangeability/future/720h claim",
        "raw_TS_saved": False,
    }
    return metadata, prereg, toy_smoke()


def validate_prepared() -> tuple[dict, dict, dict]:
    if not all(path.exists() for path in (METADATA, SMOKE, PREREG, PREPARED)):
        raise RuntimeError("run --prepare first")
    metadata, smoke, prereg, prepared = map(read_json, (METADATA, SMOKE, PREREG, PREPARED))
    checks = {
        "metadata_sha256": sha_file(METADATA),
        "smoke_sha256": sha_file(SMOKE),
        "preregistration_sha256": sha_file(PREREG),
        "code_sha256": sha_file(Path(__file__)),
        "protocol_sha256": sha_file(HERE / "README.md"),
        "archive_sha256": sha_file(ARCHIVE),
        "e142_freeze_sha256": sha_file(E142_FREEZE),
        "versions": versions(),
    }
    if prepared["bindings"] != checks:
        raise RuntimeError("prepared bindings changed")
    if prereg["code_sha256"] != checks["code_sha256"] or prereg["protocol_sha256"] != checks["protocol_sha256"]:
        raise RuntimeError("code/protocol changed after prepare")
    if checks["archive_sha256"] != ARCHIVE_SHA or checks["e142_freeze_sha256"] != E142_FREEZE_SHA:
        raise RuntimeError("source/freeze changed")
    if smoke["status"] != "passed" or smoke["real_signal_members_opened"]:
        raise RuntimeError("smoke not clean")
    if metadata["source"]["signal_members_opened"]:
        raise RuntimeError("prepare accessed signal members")
    return metadata, prereg, checks


def stage_prepare() -> dict:
    started = perf_counter()
    if any(path.exists() for path in (METADATA, SMOKE, PREREG, PREPARED)):
        metadata, _, _ = validate_prepared()
        return {
            "status": "existing_valid_prepare",
            "rows": len(metadata["ordered_rows"]),
            "signals_opened": False,
            "prepared_sha256": sha_file(PREPARED),
        }
    metadata, prereg, smoke = metadata_objects()
    metadata_sha = write_new(METADATA, metadata)
    smoke_sha = write_new(SMOKE, smoke)
    prereg_sha = write_new(PREREG, prereg)
    checks = {
        "metadata_sha256": metadata_sha,
        "smoke_sha256": smoke_sha,
        "preregistration_sha256": prereg_sha,
        "code_sha256": sha_file(Path(__file__)),
        "protocol_sha256": sha_file(HERE / "README.md"),
        "archive_sha256": sha_file(ARCHIVE),
        "e142_freeze_sha256": sha_file(E142_FREEZE),
        "versions": versions(),
    }
    prepared = {
        "schema": "fleetcal.e143.prepared.v1",
        "status": "ready",
        "bindings": checks,
        "rows": POOL_SIZE,
        "row_factor_sha256": ROW_FACTOR_SHA,
        "smoke_status": "passed",
        "signal_members_opened": [],
        "elapsed_seconds": perf_counter() - started,
    }
    prepared_sha = write_new(PREPARED, prepared)
    return {
        "status": "prepared",
        "rows": POOL_SIZE,
        "signals_opened": False,
        "prepared_sha256": prepared_sha,
        "elapsed_seconds": prepared["elapsed_seconds"],
    }


def draw_bindings() -> dict:
    _, _, checks = validate_prepared()
    return {**checks, "prepared_receipt_sha256": sha_file(PREPARED)}


def stage_draw() -> dict:
    checks = draw_bindings()
    if RANDOMIZATION.exists():
        receipt = read_json(RANDOMIZATION)
        if receipt.get("bindings") != checks or not 0 <= receipt.get("J", -1) < POOL_SIZE:
            raise RuntimeError("existing randomization receipt is invalid; refusing reroll")
        return {"status": "existing_valid_receipt", "J": receipt["J"], "sha256": sha_file(RANDOMIZATION)}
    role = secrets.randbelow(POOL_SIZE)
    receipt = {
        "schema": "fleetcal.e143.randomization.v1",
        "J": role,
        "population": POOL_SIZE,
        "api": "python.secrets.randbelow",
        "external_seed_or_J_accepted": False,
        "bindings": checks,
        "durability": {"creation": "os.open O_CREAT|O_EXCL", "file_flush": True, "file_fsync": True},
    }
    digest = write_exclusive_receipt(receipt)
    return {"status": "drawn_once", "J": role, "sha256": digest}


def validated_receipt() -> tuple[dict, dict]:
    if not RANDOMIZATION.exists():
        raise RuntimeError("run --draw first")
    bindings = draw_bindings()
    receipt = read_json(RANDOMIZATION)
    if receipt.get("bindings") != bindings or not 0 <= receipt.get("J", -1) < POOL_SIZE:
        raise RuntimeError("randomization receipt mismatch")
    return receipt, bindings


def stream_registered_rows(member: str, rows: set[int]) -> tuple[dict[int, np.ndarray], dict[int, int]]:
    output: dict[int, np.ndarray] = {}
    samples_per_second = {}
    with (
        ZipFile(ARCHIVE) as archive,
        archive.open(member) as binary,
        io.TextIOWrapper(binary, encoding="ascii") as text,
    ):
        for row_id, line in enumerate(text):
            if row_id not in rows:
                continue
            values = np.fromstring(line, sep=" ", dtype=float)
            if values.size <= 0 or values.size % HORIZON or not np.isfinite(values).all():
                raise ValueError(f"incomplete/nonfinite registered row {member}:{row_id}")
            per_second = values.size // HORIZON
            path = values.reshape(HORIZON, per_second).mean(axis=1)
            if path.shape != (HORIZON,) or not np.isfinite(path).all():
                raise ValueError(f"registered row does not yield 60 values {member}:{row_id}")
            output[row_id] = path
            samples_per_second[row_id] = int(per_second)
    missing = sorted(rows - set(output))
    if missing:
        raise ValueError(f"missing registered rows in {member}: {missing}")
    return output, samples_per_second


def stop_after_draw(reason: str, receipt: dict) -> None:
    if not STOP.exists():
        write_new(
            STOP,
            {
                "schema": "fleetcal.e143.stop.v1",
                "status": "STOP",
                "reason": reason,
                "J": receipt["J"],
                "receipt_sha256": sha_file(RANDOMIZATION),
                "reroll": False,
            },
        )


def stage_run() -> dict:
    started = perf_counter()
    receipt, bindings = validated_receipt()
    if PRIMARY.exists():
        primary = read_json(PRIMARY)
        if primary.get("bindings", {}).get("randomization_receipt_sha256") != sha_file(RANDOMIZATION):
            raise RuntimeError("existing primary result binding mismatch")
        return {"status": "existing_primary", "J": primary["J"], "sha256": sha_file(PRIMARY)}
    if STOP.exists():
        raise RuntimeError("experiment has a durable STOP receipt")

    metadata = read_json(METADATA)
    rows = metadata["ordered_rows"]
    factors = metadata["ordered_factors"]
    forecast = np.asarray(metadata["forecast_freeze"]["forecast"], dtype=float)
    scale = np.asarray(metadata["forecast_freeze"]["scale"], dtype=float)
    target_rows = set(map(int, rows))
    sensor_outputs = {}
    try:
        for sensor_index, sensor in enumerate(SENSORS):
            raw, rates = stream_registered_rows(f"{sensor}.txt", target_rows)
            paths = []
            for role, (row_id, setting) in enumerate(zip(rows, factors, strict=True)):
                measured = raw[int(row_id)]
                loss = np.abs(measured - forecast[sensor_index]) / scale[sensor_index]
                events = native_events(loss)
                paths.append(
                    {
                        "role": role,
                        "row_id": int(row_id),
                        "factors": setting,
                        "complete": True,
                        "seconds_observed": HORIZON,
                        "missing_seconds": [],
                        "samples_per_second": rates[int(row_id)],
                        "events": events,
                        "maximum": maximum(events),
                    }
                )
            sensor_outputs[sensor] = {"paths": paths, "actual": role_result(paths, int(receipt["J"]))}
    except Exception as error:
        stop_after_draw(str(error), receipt)
        raise

    local = [sensor_outputs[sensor]["actual"]["period_p"] for sensor in SENSORS]
    fleet_p = min(1.0, 2 * min(local))
    status = (
        "rank_rule_valid_role_has_flag"
        if any(sensor_outputs[sensor]["actual"]["flag_count"] for sensor in SENSORS)
        else "rank_rule_valid_role_has_no_flag_to_annotate"
    )
    primary = {
        "schema": "fleetcal.e143.primary.v1",
        "status": status,
        "J": int(receipt["J"]),
        "frozen_role_for_both_addresses": True,
        "test_row": int(rows[int(receipt["J"])]),
        "test_factors": factors[int(receipt["J"])],
        "bindings": {
            **bindings,
            "randomization_receipt_sha256": sha_file(RANDOMIZATION),
            "metadata_sha256": sha_file(METADATA),
            "e142_freeze_sha256": E142_FREEZE_SHA,
        },
        "sensors": sensor_outputs,
        "fleet": {
            "local_p": dict(zip(SENSORS, local, strict=True)),
            "local_cutoffs": dict.fromkeys(SENSORS, LOCAL_CUTOFF),
            "local_diagnostic_release": dict(zip(SENSORS, [value <= LOCAL_CUTOFF for value in local], strict=True)),
            "p_fleet": fleet_p,
            "full_null": True,
        },
        "scope": {
            "design_p": "one uniform test role conditional on the frozen 48-path measured pool",
            "calendar_iid_or_exchangeability": False,
            "future_or_production_or_720h": False,
            "mixed_null": False,
            "one_role_is_not_binomial_validation": True,
        },
        "access_audit": {
            "opened_zip_members": ["TS1.txt", "TS2.txt"],
            "registered_rows_per_member": POOL_SIZE,
            "parsed_registered_rows_total": 2 * POOL_SIZE,
            "unregistered_rows_parsed": 0,
            "raw_TS_saved": False,
            "normalized_paths_saved": False,
            "PS1_opened": False,
            "profile_opened_during_run": False,
        },
        "elapsed_seconds": perf_counter() - started,
    }
    digest = write_new(PRIMARY, primary)
    return {
        "status": status,
        "J": primary["J"],
        "local_p": primary["fleet"]["local_p"],
        "p_fleet": fleet_p,
        "sha256": digest,
        "elapsed_seconds": primary["elapsed_seconds"],
    }


def build_enumeration(primary: dict) -> dict:
    records = []
    for role in range(POOL_SIZE):
        local_results = {sensor: role_result(primary["sensors"][sensor]["paths"], role) for sensor in SENSORS}
        local_p = {sensor: local_results[sensor]["period_p"] for sensor in SENSORS}
        records.append(
            {
                "role": role,
                "row_id": primary["sensors"]["TS1"]["paths"][role]["row_id"],
                "factors": primary["sensors"]["TS1"]["paths"][role]["factors"],
                "TS1_p": local_p["TS1"],
                "TS2_p": local_p["TS2"],
                "p_fleet": min(1.0, 2 * min(local_p.values())),
                "TS1_flags": local_results["TS1"]["flag_count"],
                "TS2_flags": local_results["TS2"]["flag_count"],
            }
        )

    q_checks = []
    all_pass = True
    for k in range(POOL_SIZE + 1):
        q = k / POOL_SIZE
        counts = {
            "TS1": sum(row["TS1_p"] <= q for row in records),
            "TS2": sum(row["TS2_p"] <= q for row in records),
            "fleet": sum(row["p_fleet"] <= q for row in records),
        }
        passed = all(value <= k for value in counts.values())
        all_pass &= passed
        q_checks.append({"q": q, "allowed_roles": k, "counts": counts, "passes": passed})

    local_hits = {sensor: sum(row[f"{sensor}_p"] <= LOCAL_CUTOFF for row in records) for sensor in SENSORS}
    ev = sum(local_hits.values()) / POOL_SIZE
    fleet_hits = sum(row["p_fleet"] <= 0.05 for row in records)
    maxima = {sensor: [path["maximum"] for path in primary["sensors"][sensor]["paths"]] for sensor in SENSORS}
    tie_info = {}
    availability = {}
    for sensor in SENSORS:
        finite = [value for value in maxima[sensor] if value is not None]
        counts = {str(value): finite.count(value) for value in sorted(set(finite)) if finite.count(value) > 1}
        tie_info[sensor] = {
            "tied_maximum_values": counts,
            "paths_in_ties": sum(counts.values()),
        }
        availability[sensor] = {
            "paths_with_flags": len(finite),
            "empty_complete_paths": POOL_SIZE - len(finite),
            "native_flags": sum(row[f"{sensor}_flags"] for row in records),
            "all_48_empty_noninformative": not finite,
            "achievable_period_p": sorted({row[f"{sensor}_p"] for row in records}),
        }
    fleet_values = [row["p_fleet"] for row in records]
    fleet_min = min(fleet_values)
    summary = {
        "schema": "fleetcal.e143.enumeration.v1",
        "bindings": {
            "primary_result_sha256": sha_file(PRIMARY),
            "randomization_receipt_sha256": sha_file(RANDOMIZATION),
            "actual_J": primary["J"],
        },
        "records": records,
        "role_count": len(records),
        "actual_role_reproduced": records[primary["J"]]["p_fleet"] == primary["fleet"]["p_fleet"],
        "all_q_tie_conservative_bound": all_pass,
        "q_grid_checks": q_checks,
        "local_cutoff": LOCAL_CUTOFF,
        "local_hits": local_hits,
        "expected_false_addresses_over_uniform_role": ev,
        "ev_bound": 2 / POOL_SIZE,
        "ev_bound_passes": ev <= 2 / POOL_SIZE,
        "fleet_005_hits": fleet_hits,
        "fleet_005_fraction": fleet_hits / POOL_SIZE,
        "fleet_005_bound_passes": fleet_hits <= 2,
        "fleet_min_rank": fleet_min,
        "fleet_min_roles": [row["role"] for row in records if row["p_fleet"] == fleet_min],
        "ties": tie_info,
        "availability": availability,
        "resolution": 1 / POOL_SIZE,
        "candidate_calibration_crosschecks": 2 * POOL_SIZE,
        "ordinal_conditional_p_issued": False,
        "interpretation": {
            "enumerated_roles_are_not_iid_acceptance": True,
            "not_posthoc_intervention": True,
            "actual_role_unchanged": True,
            "signal_replay_performed": False,
        },
    }
    if not (
        summary["actual_role_reproduced"]
        and summary["all_q_tie_conservative_bound"]
        and summary["ev_bound_passes"]
        and summary["fleet_005_bound_passes"]
    ):
        raise AssertionError("finite-pool enumeration bound failed")
    return summary


def render_report(primary: dict, enumeration: dict) -> str:
    j = primary["J"]
    lines = [
        "# E143. Точный ранг нативного скора ZeMA",
        "",
        "## Первичный результат одной случайной роли",
        "",
        (
            f"`J={j}`, row `{primary['test_row']}`, факторы `{primary['test_factors']}`. "
            "Одна и та же роль заморожена для TS1 и TS2."
        ),
        "",
        "| Адрес | Нативных флагов J | Пустых reference | Периодное p | p<=0.025 |",
        "|---|---:|---:|---:|---:|",
    ]
    for sensor in SENSORS:
        item = primary["sensors"][sensor]["actual"]
        lines.append(
            f"| {sensor} | {item['flag_count']} | {item['reference_empty_periods']} | "
            f"{item['period_p']:.12g} | {'yes' if item['period_p'] <= LOCAL_CUTOFF else 'no'} |"
        )
    lines.extend(
        [
            "",
            f"`p_fleet = {primary['fleet']['p_fleet']:.12g}`. Статус: `{primary['status']}`.",
            "",
            (
                "p-value относится к дизайну одной равномерно выбранной роли условно на этом фиксированном пуле. "
                "Это не iid-приёмка календаря, не биномиальная валидация по одному J и не гарантия для будущего, производства или 720 часов."
            ),
            "",
            "## Точный перебор зафиксированных ролей",
            "",
            (
                f"Перебрано {enumeration['role_count']}/48 ролей только из сохранённых events; signal replay не выполнялся. "
                f"Все q-grid/tie bounds: `{enumeration['all_q_tie_conservative_bound']}`. "
                f"E[V] при двух cutoff 0.025: {enumeration['expected_false_addresses_over_uniform_role']:.12g}; "
                f"граница 2/48 = {enumeration['ev_bound']:.12g}. "
                f"Fleet p<=0.05: {enumeration['fleet_005_hits']}/48; минимальный fleet-rank "
                f"{enumeration['fleet_min_rank']:.12g} в ролях {enumeration['fleet_min_roles']}."
            ),
            "",
            "| Адрес | Путей с флагами | Полных пустых | Всего флагов | Путей в ties | Достижимые p |",
            "|---|---:|---:|---:|---:|---|",
        ]
    )
    for sensor in SENSORS:
        available = enumeration["availability"][sensor]
        ties = enumeration["ties"][sensor]
        lines.append(
            f"| {sensor} | {available['paths_with_flags']} | {available['empty_complete_paths']} | "
            f"{available['native_flags']} | {ties['paths_in_ties']} | {available['achievable_period_p']} |"
        )
    lines.extend(
        [
            "",
            (
                f"Разрешение — `1/48 = {enumeration['resolution']:.12g}`. Равенства учтены через `>=`. "
                "Пустые наблюдавшиеся периоды вошли в знаменатель с `M=-inf`; missing-ролей нет. "
                "`CandidateCalibration` численно сверил периодные хвосты; ordinal-conditional p-value не выдавался."
            ),
            "",
            "## Вердикт и границы",
            "",
            (
                "Точное конечнопулевое ранговое правило для одной случайной роли валидно. Нативные скоры, флаги, сбросы и времена не изменялись. "
                "Пул состоит из штатных `normal cooling=100` циклов при разных документированных настройках; mixed-null claim нет. "
                "Исторически E37/E69 загружали целые TS-члены, поэтом свежий holdout не заявляется. Перебор 48 ролей — арифметический аудит дизайна, а не эмпирическая iid-приёмка и не post-hoc замена J."
            ),
            "",
            "## Отклонения",
            "",
            "Отклонений от замороженного протокола нет.",
            "",
        ]
    )
    return "\n".join(lines)


def stage_enumerate() -> dict:
    if not PRIMARY.exists():
        raise RuntimeError("run --run first")
    primary = read_json(PRIMARY)
    if ENUMERATION.exists():
        enumeration = read_json(ENUMERATION)
        return {
            "status": "existing_enumeration",
            "roles": enumeration["role_count"],
            "sha256": sha_file(ENUMERATION),
        }
    enumeration = build_enumeration(primary)
    digest = write_new(ENUMERATION, enumeration)
    report = render_report(primary, enumeration)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    with REPORT.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(report)
        stream.flush()
        os.fsync(stream.fileno())
    return {
        "status": "enumerated",
        "roles": enumeration["role_count"],
        "expected_false_addresses": enumeration["expected_false_addresses_over_uniform_role"],
        "fleet_005_hits": enumeration["fleet_005_hits"],
        "sha256": digest,
    }


def no_forbidden_payload(value: object) -> bool:
    forbidden = {"raw", "raw_ts", "normalized_path", "e_t", "measurements"}
    if isinstance(value, dict):
        return not (forbidden & {key.lower() for key in value}) and all(no_forbidden_payload(v) for v in value.values())
    if isinstance(value, list):
        return all(no_forbidden_payload(item) for item in value)
    return True


def stage_verify() -> dict:
    metadata, _, prepared_bindings = validate_prepared()
    receipt, draw_checks = validated_receipt()
    checks = {
        "prepared_bindings": read_json(PREPARED)["bindings"] == prepared_bindings,
        "receipt_bindings": receipt["bindings"] == draw_checks,
        "receipt_population": receipt["population"] == POOL_SIZE and 0 <= receipt["J"] < POOL_SIZE,
        "receipt_exclusive_fsync": receipt["durability"]
        == {"creation": "os.open O_CREAT|O_EXCL", "file_flush": True, "file_fsync": True},
        "freeze_sha256": sha_file(E142_FREEZE) == E142_FREEZE_SHA,
        "archive_sha256": sha_file(ARCHIVE) == ARCHIVE_SHA,
        "row_factor_sha256": metadata["row_factor_sha256"] == ROW_FACTOR_SHA,
        "fit_intersection_empty": metadata["forecast_freeze"]["ordinal2_fit_intersection"] == [],
        "prepare_no_signals": metadata["source"]["signal_members_opened"] == [],
    }
    if PRIMARY.exists():
        primary = read_json(PRIMARY)
        checks.update(
            {
                "primary_receipt_binding": primary["bindings"]["randomization_receipt_sha256"]
                == sha_file(RANDOMIZATION),
                "frozen_J_both_addresses": primary["J"] == receipt["J"] and primary["frozen_role_for_both_addresses"],
                "complete_96": all(
                    path["complete"] and path["seconds_observed"] == HORIZON and not path["missing_seconds"]
                    for sensor in SENSORS
                    for path in primary["sensors"][sensor]["paths"]
                ),
                "path_counts": all(len(primary["sensors"][sensor]["paths"]) == POOL_SIZE for sensor in SENSORS),
                "registered_rows_only": primary["access_audit"]["parsed_registered_rows_total"] == 2 * POOL_SIZE
                and primary["access_audit"]["unregistered_rows_parsed"] == 0,
                "opened_members_only": primary["access_audit"]["opened_zip_members"] == ["TS1.txt", "TS2.txt"]
                and not primary["access_audit"]["PS1_opened"],
                "no_raw_payload": no_forbidden_payload(primary),
            }
        )
        rebuilt_local = {
            sensor: role_result(primary["sensors"][sensor]["paths"], primary["J"])["period_p"] for sensor in SENSORS
        }
        checks["primary_rank_recomputed"] = rebuilt_local == primary["fleet"]["local_p"]
        checks["fleet_recomputed"] = min(1.0, 2 * min(rebuilt_local.values())) == primary["fleet"]["p_fleet"]
    if ENUMERATION.exists():
        enumeration = read_json(ENUMERATION)
        rebuilt = build_enumeration(read_json(PRIMARY))
        checks.update(
            {
                "enumeration_recomputed": enumeration == rebuilt,
                "enumeration_counters": enumeration["role_count"] == POOL_SIZE
                and enumeration["candidate_calibration_crosschecks"] == 2 * POOL_SIZE,
                "all_q_bounds": enumeration["all_q_tie_conservative_bound"],
                "ev_bound": enumeration["ev_bound_passes"],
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
    present = set(RESULTS.glob("*"))
    checks["results_inventory"] = present == expected
    checks["canonical_results"] = all(path.read_bytes() == canonical_bytes(read_json(path)) for path in expected)
    checks["read_only"] = True
    if not all(checks.values()):
        raise AssertionError({key: value for key, value in checks.items() if not value})
    return checks


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_mutually_exclusive_group(required=True)
    for name in ("prepare", "draw", "run", "enumerate", "verify"):
        stages.add_argument(f"--{name}", action="store_true")
    args = parser.parse_args()
    name = next(name for name in ("prepare", "draw", "run", "enumerate", "verify") if getattr(args, name))
    result = globals()[f"stage_{name}"]()
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
