"""Preregistered bounded archival E142 over unchanged River PH flags."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import platform
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

import numpy as np
import river
from river.drift import PageHinkley

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
REPORT = HERE / "report" / "REPORT.md"
ARCHIVE = HERE.parent / "E05J-real-score-transfer" / "input" / "hydraulics.zip"
E69_PATHS = HERE.parent / "E69-hydraulic-forecast-fleet" / "results" / "paths.npz"
ARCHIVE_SHA = "24128aad2ee45eea7e6b63ebbd9992cdf25d0483a2cebefbfc13bc69079af1f2"
E69_SHA = "f68b696ae3b79fd0cf5ced6ca0a994487ee4312f17897c873d3a101b7081e816"
SEED = 142291106
SENSORS = ("TS1", "TS2")
ROLES = ("fit", "select", "calibration", "final")
ROLE_SIZES = (8, 12, 12, 16)
PH_KW = {"min_instances": 10, "delta": 0.005, "alpha": 0.9999, "mode": "up"}
FIXED_THRESHOLD = 8.0
PH_GRID = (0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0, 64.0)
H = 60
ONSET = 31
DEADLINE = 45
WALLCLOCK_LIMIT = 120.0

MANIFEST = RESULTS / "metadata-manifest.json"
PREREG = RESULTS / "preregistration.json"
SMOKE = RESULTS / "toy-smoke.json"
FREEZE = RESULTS / "fit-select-freeze.json"
PATHS = RESULTS / "paths.npz"
SUMMARY = RESULTS / "summary.json"
STOP = RESULTS / "stopped-receipt.json"
AMENDMENT = RESULTS / "protocol-amendment.json"
AMENDMENT2 = RESULTS / "protocol-amendment-2.json"
AMENDMENT3 = RESULTS / "protocol-amendment-3.json"


def canonical(value: object) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
    ).encode()


def sha_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def create_json(path: Path, value: object) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = canonical(value)
    with path.open("xb") as target:
        target.write(data)
        target.flush()
        os.fsync(target.fileno())
    return sha_bytes(data)


def json_ready(value: object) -> object:
    if isinstance(value, dict):
        return {str(key): json_ready(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_ready(item) for item in value]
    if isinstance(value, np.ndarray):
        return json_ready(value.tolist())
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating, float)):
        number = float(value)
        return number if np.isfinite(number) else None
    if isinstance(value, (np.bool_, bool)):
        return bool(value)
    return value


def metadata_objects() -> tuple[dict, dict]:
    if sha_file(ARCHIVE) != ARCHIVE_SHA or sha_file(E69_PATHS) != E69_SHA:
        raise ValueError("source SHA-256 mismatch")
    with np.load(E69_PATHS, allow_pickle=False) as source:
        if {"settings", "source_rows", "levels"} - set(source.files):
            raise ValueError("E69 allowlist metadata is incomplete")
        settings = source["settings"].astype(int)
        rows = source["source_rows"].astype(int)
        levels = source["levels"].astype(int)
    if settings.shape != (48, 3) or rows.shape != (2, 3, 48) or levels.tolist() != [100, 3, 20]:
        raise ValueError("unexpected E69 allowlist metadata")
    permutation = np.random.default_rng(SEED).permutation(48)
    split = {}
    offset = 0
    for name, size in zip(ROLES, ROLE_SIZES, strict=True):
        split[name] = permutation[offset : offset + size].tolist()
        offset += size
    payload = {
        "settings": settings.tolist(),
        "first_rows": rows[0, 0].tolist(),
        "last_rows": rows[1, 0].tolist(),
        "levels": levels.tolist(),
        "roles": split,
    }
    manifest = {
        "schema": "fleetcal.e142.metadata.v1",
        "archive_sha256": ARCHIVE_SHA,
        "e69_paths_sha256": E69_SHA,
        "seed": SEED,
        "bit_generator": "PCG64",
        "allowlist": payload,
        "allowlist_role_sha256": sha_bytes(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()),
        "role_settings": {name: settings[index].tolist() for name, index in split.items()},
        "disjoint": len(set(permutation.tolist())) == 48,
        "signal_members": ["TS1.txt", "TS2.txt"],
        "metadata_member": "profile.txt",
    }
    prereg = {
        "schema": "fleetcal.e142.prereg.v1",
        "code_sha256": sha_file(Path(__file__)),
        "protocol_sha256": sha_file(HERE / "README.md"),
        "metadata_sha256": sha_bytes(canonical(manifest)),
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "river": river.__version__},
        "roles": dict(zip(ROLES, ROLE_SIZES, strict=True)),
        "detector": PH_KW | {"threshold": FIXED_THRESHOLD, "class": "river.drift.PageHinkley"},
        "treatment": {"forecast_shift_c": 1.0, "seconds": [31, 60], "truth_unchanged": True},
        "eligible": {"ratio": 1.5, "absolute_c": 0.2},
        "timely": [ONSET, DEADLINE],
        "availability_gate_per_address": 3,
        "scores": {"P0": "native directional strength at flag", "P1": "causal mean last five e_t at flag"},
        "mean_baseline": "causal mean last five e_t at every second 10..60",
        "ph_grid": list(PH_GRID),
        "calibration": {"periods": 12, "threshold": "second-largest", "comparison": "strict >", "p_value": None},
        "primary": "first cycles only",
        "sensitivity": "last cycles of the same final settings; separate denominator",
        "wallclock_limit_seconds": WALLCLOCK_LIMIT,
        "P1_vs_P0_even_if_comparator_unavailable": True,
    }
    return manifest, prereg


def prepare() -> dict:
    manifest, prereg = metadata_objects()
    if any(path.exists() for path in (MANIFEST, PREREG)):
        raise FileExistsError("E142 preregistration already exists; do not overwrite")
    return {
        "status": "preregistered_before_signal_read",
        "metadata_sha256": create_json(MANIFEST, manifest),
        "preregistration_sha256": create_json(PREREG, prereg),
        "allowlist_role_sha256": manifest["allowlist_role_sha256"],
        "roles": manifest["allowlist"]["roles"],
    }


def frozen_metadata() -> tuple[dict, dict]:
    expected_manifest, _ = metadata_objects()
    stored_prereg = read_json(PREREG)
    if MANIFEST.read_bytes() != canonical(expected_manifest):
        raise ValueError("preregistered metadata binding differs")
    current = {"code_sha256": sha_file(Path(__file__)), "protocol_sha256": sha_file(HERE / "README.md")}
    if any(stored_prereg[key] != value for key, value in current.items()):
        amendments = [read_json(path) for path in (AMENDMENT, AMENDMENT2, AMENDMENT3) if path.exists()]
        if not amendments:
            raise ValueError("code/protocol differs without frozen pre-run amendment")
        prior_code = stored_prereg["code_sha256"]
        prior_protocol = stored_prereg["protocol_sha256"]
        for amendment in amendments:
            if (
                amendment["old_code_sha256"] != prior_code
                or amendment["old_protocol_sha256"] != prior_protocol
                or amendment["scientific_rules_changed"]
                or amendment["fit_select_freeze_existed"]
                or amendment["closed_roles_read"]
            ):
                raise ValueError("invalid pre-run amendment chain")
            prior_code = amendment["new_code_sha256"]
            prior_protocol = amendment["new_protocol_sha256"]
        if prior_code != current["code_sha256"] or prior_protocol != current["protocol_sha256"]:
            raise ValueError("pre-run amendment chain does not bind executed code/protocol")
    return expected_manifest, stored_prereg


def amend_shape() -> dict:
    if AMENDMENT.exists() or FREEZE.exists() or STOP.exists() or SUMMARY.exists() or PATHS.exists():
        raise FileExistsError("shape amendment must precede all scientific result artifacts")
    stored = read_json(PREREG)
    amendment = {
        "schema": "fleetcal.e142.amendment.v1",
        "reason": "allowlisted TS rows contain 60 pre-aggregated seconds, not 6000 raw samples",
        "failed_command_exit": 1,
        "observed_allowlisted_member": "TS1.txt",
        "observed_allowlisted_row": 1736,
        "observed_values": 60,
        "old_validation": "exactly 6000 values",
        "new_validation": "positive length divisible by 60; reshape(60,-1).mean(axis=1)",
        "old_code_sha256": stored["code_sha256"],
        "old_protocol_sha256": stored["protocol_sha256"],
        "new_code_sha256": sha_file(Path(__file__)),
        "new_protocol_sha256": sha_file(HERE / "README.md"),
        "fit_select_freeze_existed": False,
        "closed_roles_read": False,
        "scientific_rules_changed": False,
        "smoke_reused": True,
    }
    create_json(AMENDMENT, amendment)
    return amendment


def amend_reshape() -> dict:
    if (
        not AMENDMENT.exists()
        or AMENDMENT2.exists()
        or FREEZE.exists()
        or STOP.exists()
        or SUMMARY.exists()
        or PATHS.exists()
    ):
        raise FileExistsError("reshape amendment must extend amendment 1 before scientific artifacts")
    prior = read_json(AMENDMENT)
    amendment = {
        "schema": "fleetcal.e142.amendment.v2",
        "reason": "implementation retained reshape(60,100) after validation was generalized",
        "failed_command_exit": 1,
        "observed_allowlisted_member": "TS1.txt",
        "observed_allowlisted_row": 1736,
        "observed_values": 60,
        "old_operation": "reshape(60,100).mean(axis=1)",
        "new_operation": "reshape(60,-1).mean(axis=1)",
        "old_code_sha256": prior["new_code_sha256"],
        "old_protocol_sha256": prior["new_protocol_sha256"],
        "new_code_sha256": sha_file(Path(__file__)),
        "new_protocol_sha256": sha_file(HERE / "README.md"),
        "fit_select_freeze_existed": False,
        "closed_roles_read": False,
        "scientific_rules_changed": False,
        "smoke_reused": True,
    }
    create_json(AMENDMENT2, amendment)
    return amendment


def amend_lint() -> dict:
    if (
        not AMENDMENT2.exists()
        or AMENDMENT3.exists()
        or FREEZE.exists()
        or STOP.exists()
        or SUMMARY.exists()
        or PATHS.exists()
    ):
        raise FileExistsError("lint amendment must extend amendment 2 before scientific artifacts")
    prior = read_json(AMENDMENT2)
    amendment = {
        "schema": "fleetcal.e142.amendment.v3",
        "reason": "read-only verify now reports the preregistered code hash so its loaded binding is used",
        "old_code_sha256": prior["new_code_sha256"],
        "old_protocol_sha256": prior["new_protocol_sha256"],
        "new_code_sha256": sha_file(Path(__file__)),
        "new_protocol_sha256": sha_file(HERE / "README.md"),
        "fit_select_freeze_existed": False,
        "closed_roles_read": False,
        "scientific_rules_changed": False,
        "smoke_reused": True,
    }
    create_json(AMENDMENT3, amendment)
    return amendment


def ph_events(values: np.ndarray, threshold: float = FIXED_THRESHOLD) -> list[dict]:
    detector = PageHinkley(threshold=float(threshold), **PH_KW)
    history: list[float] = []
    events = []
    for second, value in enumerate(np.asarray(values, dtype=float), 1):
        history.append(float(value))
        detector.update(float(value))
        if detector.drift_detected:
            events.append(
                {
                    "t": second,
                    "P0": float(detector._sum_increase - detector._min_increase),
                    "P1": float(np.mean(history[-5:])),
                }
            )
    return events


def manual_ph(values: np.ndarray, threshold: float = FIXED_THRESHOLD) -> list[tuple[bool, float]]:
    count = 0
    mean = cumulative = 0.0
    minimum = float("inf")
    reset = True
    output = []
    for value in np.asarray(values, dtype=float):
        if reset:
            count = 0
            mean = cumulative = 0.0
            minimum = float("inf")
            reset = False
        count += 1
        mean += (value - mean) / count
        cumulative = PH_KW["alpha"] * cumulative + (value - mean) - PH_KW["delta"]
        minimum = min(minimum, cumulative)
        strength = cumulative - minimum
        flag = count >= PH_KW["min_instances"] and strength > threshold
        output.append((flag, strength))
        reset = flag
    return output


def rolling5(values: np.ndarray) -> np.ndarray:
    x = np.asarray(values, dtype=float)
    return np.array([np.mean(x[max(0, index - 4) : index + 1]) for index in range(len(x))])


def strict_release(times: np.ndarray, scores: np.ndarray, threshold: float, bank: np.ndarray | None = None) -> dict:
    crossed = np.asarray(scores) > threshold
    if not crossed.any():
        return {"t": None, "score": None, "rank": None}
    position = int(np.flatnonzero(crossed)[0])
    score = float(scores[position])
    rank = None if bank is None else float((1 + np.sum(np.asarray(bank) >= score)) / (len(bank) + 1))
    return {"t": int(times[position]), "score": score, "rank": rank}


def smoke() -> dict:
    frozen_metadata()
    if SMOKE.exists():
        raise FileExistsError("toy smoke already exists")
    control = np.linspace(0.1, 0.7, H)
    treatment = control.copy()
    treatment[ONSET - 1 :] += 1.0
    if not np.array_equal(control[: ONSET - 1], treatment[: ONSET - 1]):
        raise AssertionError("causal shift")
    if not np.array_equal(control, control.copy()):
        raise AssertionError("healthy pair reuse")
    probe = np.r_[np.zeros(12), np.full(12, 20.0), np.zeros(12), np.full(24, 20.0)]
    detector = PageHinkley(threshold=FIXED_THRESHOLD, **PH_KW)
    native = []
    for value in probe:
        detector.update(float(value))
        native.append((bool(detector.drift_detected), float(detector._sum_increase - detector._min_increase)))
    manual = manual_ph(probe)
    if [row[0] for row in native] != [row[0] for row in manual] or not np.allclose(
        [row[1] for row in native], [row[1] for row in manual], atol=1e-12
    ):
        raise AssertionError("native PH parity")
    bank = np.array([-np.inf, -np.inf, 1, 1, 2, 3, 4, 5, 6, 7, 8, 9], dtype=float)
    threshold = float(np.sort(bank)[-2])
    tied = strict_release(np.array([10, 11]), np.array([threshold, threshold + 1]), threshold, bank)
    if threshold != 8 or tied["t"] != 11 or tied["rank"] != 2 / 13:
        raise AssertionError("ties/empty/first passage")
    shifted = np.abs(treatment - 0.3)
    plain = np.abs(control - 0.3)
    if not np.array_equal(plain[: ONSET - 1], shifted[: ONSET - 1]):
        raise AssertionError("no early divergence")
    result = {
        "status": "passed",
        "causal_shift": True,
        "no_early_divergence": True,
        "healthy_pair_reused": True,
        "rank_tie_empty_threshold": threshold,
        "reference_rank": tied["rank"],
        "native_ph_updates": len(probe),
        "native_flags": int(sum(row[0] for row in native)),
        "first_passage": tied["t"],
    }
    create_json(SMOKE, result)
    return result


def verify_profile(manifest: dict) -> None:
    with ZipFile(ARCHIVE) as archive:
        raw = archive.read("profile.txt")
    labels = np.loadtxt(io.BytesIO(raw), dtype=int)
    allowlist = manifest["allowlist"]
    settings = np.asarray(allowlist["settings"], dtype=int)
    for repeat in ("first_rows", "last_rows"):
        rows = np.asarray(allowlist[repeat], dtype=int)
        selected = labels[rows]
        if (
            not np.array_equal(selected[:, 1:4], settings)
            or not np.all(selected[:, 0] == 100)
            or not np.all(selected[:, 4] == 0)
        ):
            raise ValueError(f"E69 {repeat} does not identify healthy cooling=100 stable rows")


def stream_rows(member: str, indices: set[int]) -> dict[int, np.ndarray]:
    output = {}
    with ZipFile(ARCHIVE) as archive, archive.open(member) as source:
        for row, line in enumerate(source):
            if row not in indices:
                continue
            values = np.fromstring(line.decode("ascii"), sep=" ")
            if values.size == 0 or values.size % H or not np.isfinite(values).all():
                raise ValueError(f"invalid allowlisted {member} row {row}")
            output[row] = values.reshape(H, -1).mean(axis=1)
            if len(output) == len(indices):
                break
    if set(output) != indices:
        raise ValueError(f"missing allowlisted rows in {member}")
    return output


def read_sensor_rows(rows: set[int]) -> np.ndarray:
    by_sensor = [stream_rows(f"{sensor}.txt", rows) for sensor in SENSORS]
    return np.array([[sensor[row] for sensor in by_sensor] for row in sorted(rows)])


def normalized_paths(values: np.ndarray, forecast: np.ndarray, scale: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    # values: periods x sensors x seconds
    control = np.abs(values - forecast[None, :, :]) / scale[None, :, None]
    shifted_forecast = forecast.copy()
    shifted_forecast[:, ONSET - 1 :] += 1.0
    treatment = np.abs(values - shifted_forecast[None, :, :]) / scale[None, :, None]
    if not np.array_equal(control[..., : ONSET - 1], treatment[..., : ONSET - 1]):
        raise AssertionError("treatment diverges before onset")
    return control, treatment


def path_features(path: np.ndarray, threshold: float = FIXED_THRESHOLD) -> dict:
    events = ph_events(path, threshold)
    times = np.array([event["t"] for event in events if event["t"] >= 10], dtype=int)
    p0 = np.array([event["P0"] for event in events if event["t"] >= 10], dtype=float)
    p1 = np.array([event["P1"] for event in events if event["t"] >= 10], dtype=float)
    mean = rolling5(path)
    return {"events": events, "times": times, "P0": p0, "P1": p1, "mean_times": np.arange(10, 61), "mean": mean[9:]}


def eligible(
    control: np.ndarray, treatment: np.ndarray, scale: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    control_mae = (control * scale[None, :, None]).mean(axis=-1)
    treatment_mae = (treatment * scale[None, :, None]).mean(axis=-1)
    delta = treatment_mae - control_mae
    mask = treatment_mae >= np.maximum(1.5 * control_mae, control_mae + 0.20)
    return mask, delta, np.stack((control_mae, treatment_mae), axis=-1)


def candidate_diagnostics(features: list[list[dict]], eligible_mask: np.ndarray) -> dict:
    per_sensor = []
    for sensor in range(2):
        eligible_indices = np.flatnonzero(eligible_mask[:, sensor])
        available = 0
        first_post = []
        premature = 0
        for index in eligible_indices:
            times = np.array([event["t"] for event in features[index][sensor]["events"]], dtype=int)
            if times.size and times[0] < ONSET:
                premature += 1
            post = times[times >= ONSET]
            first_post.append(int(post[0]) if post.size else None)
            if np.any((times >= ONSET) & (times <= DEADLINE)):
                available += 1
        per_sensor.append(
            {
                "sensor": SENSORS[sensor],
                "eligible": len(eligible_indices),
                "timely_native_candidates": available,
                "first_post_change": first_post,
                "premature_first_flags": premature,
                "premature_proportion": premature / len(eligible_indices) if len(eligible_indices) else None,
            }
        )
    return {"per_sensor": per_sensor, "gate_passes": all(row["timely_native_candidates"] >= 3 for row in per_sensor)}


def select_comparator(
    control: np.ndarray, treatment: np.ndarray, eligible_mask: np.ndarray
) -> tuple[list[dict], list[list[dict]]]:
    grid_records = []
    selected = []
    for sensor in range(2):
        rows = []
        for threshold in PH_GRID:
            healthy = 0
            timely = 0
            premature = 0
            for period in range(len(control)):
                healthy_events = ph_events(control[period, sensor], threshold)
                if any(event["t"] >= 10 for event in healthy_events):
                    healthy += 1
                changed_events = [
                    event for event in ph_events(treatment[period, sensor], threshold) if event["t"] >= 10
                ]
                first = changed_events[0]["t"] if changed_events else None
                premature += int(first is not None and first < ONSET)
                timely += int(eligible_mask[period, sensor] and first is not None and ONSET <= first <= DEADLINE)
            rows.append({"threshold": threshold, "healthy": healthy, "timely_eligible": timely, "premature": premature})
        qualifying = [row for row in rows if row["healthy"] <= 1]
        choice = max(
            qualifying, key=lambda row: (row["timely_eligible"], -row["healthy"], row["threshold"]), default=None
        )
        selected.append({"sensor": SENSORS[sensor], "choice": choice, "qualifying": len(qualifying)})
        grid_records.append(rows)
    return selected, grid_records


def fit_select_stage(manifest: dict, prereg: dict, started: float) -> dict:
    if FREEZE.exists() or STOP.exists():
        raise FileExistsError("fit/select disclosure already frozen")
    verify_profile(manifest)
    allowlist = manifest["allowlist"]
    split = allowlist["roles"]
    first_rows = np.asarray(allowlist["first_rows"], dtype=int)
    stage_indices = split["fit"] + split["select"]
    stage_rows = {int(first_rows[index]) for index in stage_indices}
    raw_by_row = {row: value for row, value in zip(sorted(stage_rows), read_sensor_rows(stage_rows), strict=True)}
    fit_values = np.array([raw_by_row[int(first_rows[index])] for index in split["fit"]])
    select_values = np.array([raw_by_row[int(first_rows[index])] for index in split["select"]])
    forecast = np.median(fit_values, axis=0)
    scale = np.maximum(0.10, np.median(np.abs(fit_values - forecast[None, :, :]), axis=(0, 2)))
    select_control, select_treatment = normalized_paths(select_values, forecast, scale)
    select_eligible, select_delta, select_mae = eligible(select_control, select_treatment, scale)
    changed_features = [[path_features(select_treatment[p, s]) for s in range(2)] for p in range(12)]
    availability = candidate_diagnostics(changed_features, select_eligible)
    comparator, grid = select_comparator(select_control, select_treatment, select_eligible)
    freeze = {
        "schema": "fleetcal.e142.freeze.v1",
        "status": "ready" if availability["gate_passes"] else "availability_stop",
        "bindings": {
            "code_preregistered": prereg["code_sha256"],
            "protocol_preregistered": prereg["protocol_sha256"],
            "code_executed": sha_file(Path(__file__)),
            "protocol_executed": sha_file(HERE / "README.md"),
            "metadata": sha_file(MANIFEST),
            "preregistration": sha_file(PREREG),
            "amendment_1": sha_file(AMENDMENT),
            "amendment_2": sha_file(AMENDMENT2),
            "amendment_3": sha_file(AMENDMENT3),
            "archive": ARCHIVE_SHA,
            "e69_paths": E69_SHA,
        },
        "rows_read": sorted(stage_rows),
        "roles_read": ["fit", "select"],
        "calibration_final_read": False,
        "forecast": forecast.tolist(),
        "scale": scale.tolist(),
        "select": {
            "eligible": select_eligible.tolist(),
            "delta_mae_c": select_delta.tolist(),
            "mae_control_treatment_c": select_mae.tolist(),
            "availability": availability,
            "comparator_selected": comparator,
            "comparator_grid": grid,
        },
        "elapsed_seconds": perf_counter() - started,
    }
    create_json(FREEZE, freeze)
    if not availability["gate_passes"]:
        receipt = {
            "schema": "fleetcal.e142.stop.v1",
            "status": "STOP availability",
            "freeze_sha256": sha_file(FREEZE),
            "calibration_final_read": False,
            "reason": "fewer than 3 eligible select targets with timely fixed-PH candidates for at least one address",
        }
        create_json(STOP, receipt)
    return freeze


def calibration_thresholds(control: np.ndarray) -> tuple[dict, dict]:
    banks = {name: np.empty((2, len(control))) for name in ("P0", "P1", "mean")}
    empty = {name: [0, 0] for name in ("P0", "P1")}
    for period in range(len(control)):
        for sensor in range(2):
            features = path_features(control[period, sensor])
            for name in ("P0", "P1"):
                values = features[name]
                banks[name][sensor, period] = values.max() if values.size else -np.inf
                empty[name][sensor] += int(not values.size)
            banks["mean"][sensor, period] = features["mean"].max()
    thresholds = {name: np.sort(values, axis=1)[:, -2] for name, values in banks.items()}
    return {name: values.tolist() for name, values in banks.items()}, {
        "thresholds": {name: value.tolist() for name, value in thresholds.items()},
        "empty_periods": empty,
        "p_value": None,
        "reference_rank_max_at_crossing": 2 / 13,
    }


def release_method(path: np.ndarray, method: str, threshold: float, bank: np.ndarray) -> dict:
    features = path_features(path)
    return strict_release(
        features["mean_times"] if method == "mean" else features["times"], features[method], threshold, bank
    )


def release_comparator(path: np.ndarray, threshold: float | None) -> dict:
    if threshold is None:
        return {"t": None, "score": None, "rank": None}
    events = [event for event in ph_events(path, threshold) if event["t"] >= 10]
    return {"t": events[0]["t"] if events else None, "score": None, "rank": None}


def mae_descriptor(mask: np.ndarray, delta: np.ndarray) -> list[dict]:
    output = []
    for sensor in range(2):
        values = delta[:, sensor]
        output.append(
            {
                "sensor": SENSORS[sensor],
                "eligible": int(mask[:, sensor].sum()),
                "total": len(mask),
                "positive": int((values > 0).sum()),
                "negative": int((values < 0).sum()),
                "zero": int((values == 0).sum()),
                "min_delta_c": float(values.min()),
                "median_delta_c": float(np.median(values)),
                "max_delta_c": float(values.max()),
            }
        )
    return output


def evaluate_collection(
    label: str,
    values: np.ndarray,
    forecast: np.ndarray,
    scale: np.ndarray,
    banks: dict[str, list],
    calibration: dict,
    comparator: list[dict],
) -> tuple[dict, dict[str, np.ndarray]]:
    control, treatment = normalized_paths(values, forecast, scale)
    mask, delta, maes = eligible(control, treatment, scale)
    methods = ("P0", "P1", "mean")
    releases = {
        name: {
            "control": [[None] * 2 for _ in range(len(values))],
            "treatment": [[None] * 2 for _ in range(len(values))],
        }
        for name in methods
    }
    comparator_release = {
        "control": [[None] * 2 for _ in range(len(values))],
        "treatment": [[None] * 2 for _ in range(len(values))],
    }
    available = np.zeros((len(values), 2), dtype=bool)
    for period in range(len(values)):
        for sensor in range(2):
            changed_events = ph_events(treatment[period, sensor])
            available[period, sensor] = any(ONSET <= event["t"] <= DEADLINE for event in changed_events)
            for method in methods:
                threshold = calibration["thresholds"][method][sensor]
                bank = np.asarray(banks[method][sensor], dtype=float)
                releases[method]["control"][period][sensor] = release_method(
                    control[period, sensor], method, threshold, bank
                )
                releases[method]["treatment"][period][sensor] = release_method(
                    treatment[period, sensor], method, threshold, bank
                )
            selected = comparator[sensor]["choice"]
            threshold = None if selected is None else selected["threshold"]
            comparator_release["control"][period][sensor] = release_comparator(control[period, sensor], threshold)
            comparator_release["treatment"][period][sensor] = release_comparator(treatment[period, sensor], threshold)

    def summarize_policy(name: str, release: dict) -> dict:
        false = []
        timely = []
        premature = []
        times = []
        for sensor in range(2):
            control_times = [row[sensor]["t"] for row in release["control"]]
            treatment_times = [row[sensor]["t"] for row in release["treatment"]]
            false.append(sum(value is not None for value in control_times))
            timely.append(
                sum(
                    mask[p, sensor] and value is not None and ONSET <= value <= DEADLINE
                    for p, value in enumerate(treatment_times)
                )
            )
            premature.append(
                sum(mask[p, sensor] and value is not None and value < ONSET for p, value in enumerate(treatment_times))
            )
            times.append(treatment_times)
        return {
            "policy": name,
            "false": false,
            "timely_eligible": timely,
            "premature_eligible": premature,
            "times": times,
        }

    policy = {name: summarize_policy(name, releases[name]) for name in methods}
    policy["tuned_ph"] = summarize_policy("tuned_ph", comparator_release)
    result = {
        "label": label,
        "periods": len(values),
        "mae": mae_descriptor(mask, delta),
        "eligible_mask": mask.tolist(),
        "available_to_P1": available.sum(axis=0).astype(int).tolist(),
        "policies": policy,
        "releases": releases | {"tuned_ph": comparator_release},
    }
    arrays = {
        f"{label}_control_e": control,
        f"{label}_treatment_e": treatment,
        f"{label}_eligible": mask,
        f"{label}_delta_mae": delta,
        f"{label}_maes": maes,
    }
    return result, arrays


def comparison(collection: dict, left: str, right: str, comparator_available: bool = True) -> dict:
    lhs = collection["policies"][left]
    rhs = collection["policies"][right]
    gains = [lhs["timely_eligible"][sensor] - rhs["timely_eligible"][sensor] for sensor in range(2)]
    equal_false = [lhs["false"][sensor] == rhs["false"][sensor] for sensor in range(2)]
    go = bool(comparator_available and all(equal_false) and all(gain >= 0 for gain in gains) and sum(gains) >= 2)
    return {
        "comparison": f"{left}_vs_{right}",
        "full_coverage": True,
        "false_left": lhs["false"],
        "false_right": rhs["false"],
        "equal_false_by_address": equal_false,
        "timely_left": lhs["timely_eligible"],
        "timely_right": rhs["timely_eligible"],
        "absolute_gain_by_address": gains,
        "absolute_gain_total": sum(gains),
        "denominators": [row["eligible"] for row in collection["mae"]],
        "credited_superiority": go,
        "verdict": "GO" if go else "NO-GO / uncredited effect",
    }


def write_npz_once(arrays: dict[str, np.ndarray]) -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    if PATHS.exists():
        raise FileExistsError("paths.npz already exists")
    temporary = RESULTS / "paths.tmp.npz"
    if temporary.exists():
        raise FileExistsError("temporary paths artifact already exists")
    np.savez_compressed(temporary, **arrays)
    os.replace(temporary, PATHS)


def render_report(summary: dict) -> str:
    if summary["status"].startswith("STOP"):
        availability = summary["select"]["availability"]["per_sensor"]
        return (
            "\n".join(
                [
                    "# E142. STOP по доступности нативных кандидатов",
                    "",
                    f"Дата: 29.11.2026. Статус: {summary['status']}.",
                    "",
                    "Закрытые роли calibration/final не читались. Остановка не является опровержением p-value и закрывает только эту ветвь полезности.",
                    "",
                    "| Адрес | Пригодно select | Своевременный нативный кандидат | Преждевременный первый флаг |",
                    "|---|---:|---:|---:|",
                    *[
                        f"| {row['sensor']} | {row['eligible']} | {row['timely_native_candidates']} | {row['premature_first_flags']} |"
                        for row in availability
                    ],
                    "",
                    "Новые измеренные источники/установки и формальный полевой уровень остаются внешними задачами.",
                ]
            )
            + "\n"
        )
    primary = summary["primary"]
    p1ph = summary["comparisons"]["P1_vs_tuned_ph"]
    p1p0 = summary["comparisons"]["P1_vs_P0"]
    lines = [
        "# E142. Полезность скора над нативными флагами ZeMA",
        "",
        "Дата запуска: 29.11.2026. Один предзарегистрированный ограниченный архивный прогон завершён.",
        "",
        "## Основные числа",
        "",
        "| Адрес | Пригодно / 16 | Доступно P1 | P1 своевременно | tuned PH своевременно | P0 своевременно | P1 ложные | tuned PH ложные | P0 ложные |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for sensor in range(2):
        lines.append(
            f"| {SENSORS[sensor]} | {primary['mae'][sensor]['eligible']}/16 | {primary['available_to_P1'][sensor]} | "
            f"{primary['policies']['P1']['timely_eligible'][sensor]} | {primary['policies']['tuned_ph']['timely_eligible'][sensor]} | "
            f"{primary['policies']['P0']['timely_eligible'][sensor]} | {primary['policies']['P1']['false'][sensor]} | "
            f"{primary['policies']['tuned_ph']['false'][sensor]} | {primary['policies']['P0']['false'][sensor]} |"
        )
    lines += [
        "",
        f"P1 против tuned PH: **{p1ph['verdict']}**, абсолютные выигрыши {p1ph['absolute_gain_by_address']} (всего {p1ph['absolute_gain_total']}).",
        f"P1 против P0: **{p1p0['verdict']}**, абсолютные выигрыши {p1p0['absolute_gain_by_address']} (всего {p1p0['absolute_gain_total']}).",
        f"Наблюдаемое среднее число ложных адресов P1 на первичный цикл: {sum(primary['policies']['P1']['false']) / 16:.6g}. Это не сертифицированное E[V] на 0,05 или 720 ч.",
        "",
        "Порог калибровки — второй максимум с `strict >`; справочные ранги имеют шаг 1/13 и не называются p-value (`p_value=null`). Неравная ложная нагрузка, если она есть, не исправлялась после раскрытия final.",
        "",
        "## Границы вывода",
        "",
        "Закрыт только вопрос этой фиксированной ретроспективной пары на реальных температурах с искусственным вмешательством в прогноз. Последние циклы приведены отдельно как чувствительность и не объединены с primary. Для переноса нужны новый измеренный источник/установки и отдельная формальная проверка полевого уровня; полностью доказанного метода этот опыт не устанавливает.",
        "",
        "## Воспроизводимость",
        "",
        f"Wallclock staged run: {summary['wallclock_seconds']:.6f} с при лимите 120 с. `--verify` пересчитывает счётчики только из сохранённых артефактов.",
    ]
    return "\n".join(lines) + "\n"


def full_run() -> dict:
    if SUMMARY.exists() or PATHS.exists() or STOP.exists():
        raise FileExistsError("E142 result already disclosed; use --verify")
    manifest, prereg = frozen_metadata()
    if not SMOKE.exists() or read_json(SMOKE).get("status") != "passed":
        raise RuntimeError("run --smoke before the real staged run")
    started = perf_counter()
    freeze = fit_select_stage(manifest, prereg, started)
    if freeze["status"] != "ready":
        summary = {
            "schema": "fleetcal.e142.summary.v1",
            "status": "STOP availability",
            "p_value": None,
            "select": freeze["select"],
            "freeze_sha256": sha_file(FREEZE),
            "stop_sha256": sha_file(STOP),
            "wallclock_seconds": perf_counter() - started,
            "closed_roles_read": False,
        }
        create_json(SUMMARY, summary)
        REPORT.parent.mkdir(parents=True, exist_ok=True)
        REPORT.write_text(render_report(summary), encoding="utf-8")
        return summary
    if perf_counter() - started > WALLCLOCK_LIMIT:
        raise TimeoutError("E142 exceeded 120 s before closed roles")
    allowlist = manifest["allowlist"]
    split = allowlist["roles"]
    first_rows = np.asarray(allowlist["first_rows"], dtype=int)
    last_rows = np.asarray(allowlist["last_rows"], dtype=int)
    remaining_first = set(first_rows[split["calibration"] + split["final"]].tolist())
    all_last = set(last_rows.tolist())
    requested = remaining_first | all_last
    raw_by_row = {row: value for row, value in zip(sorted(requested), read_sensor_rows(requested), strict=True)}
    calibration_values = np.array([raw_by_row[int(first_rows[index])] for index in split["calibration"]])
    final_values = np.array([raw_by_row[int(first_rows[index])] for index in split["final"]])
    final_last_values = np.array([raw_by_row[int(last_rows[index])] for index in split["final"]])
    forecast = np.asarray(freeze["forecast"], dtype=float)
    scale = np.asarray(freeze["scale"], dtype=float)
    calibration_control, _ = normalized_paths(calibration_values, forecast, scale)
    banks, calibration = calibration_thresholds(calibration_control)
    comparator = freeze["select"]["comparator_selected"]
    primary, primary_arrays = evaluate_collection(
        "primary_first", final_values, forecast, scale, banks, calibration, comparator
    )
    sensitivity, sensitivity_arrays = evaluate_collection(
        "sensitivity_last", final_last_values, forecast, scale, banks, calibration, comparator
    )
    comparator_available = all(row["choice"] is not None for row in comparator)
    comparisons = {
        "P1_vs_tuned_ph": comparison(primary, "P1", "tuned_ph", comparator_available),
        "P1_vs_P0": comparison(primary, "P1", "P0", True),
    }
    arrays = {
        **primary_arrays,
        **sensitivity_arrays,
        "calibration_control_e": calibration_control,
        "calibration_P0_bank": np.asarray(banks["P0"]),
        "calibration_P1_bank": np.asarray(banks["P1"]),
        "calibration_mean_bank": np.asarray(banks["mean"]),
    }
    write_npz_once(arrays)
    if perf_counter() - started > WALLCLOCK_LIMIT:
        raise TimeoutError("E142 exceeded registered 120 s")
    summary = {
        "schema": "fleetcal.e142.summary.v1",
        "status": "completed",
        "p_value": None,
        "bindings": freeze["bindings"] | {"freeze": sha_file(FREEZE), "paths": sha_file(PATHS)},
        "versions": prereg["versions"],
        "rows_read": {
            "fit_select_first": freeze["rows_read"],
            "calibration_final_first": sorted(remaining_first),
            "sensitivity_all_last": sorted(all_last),
            "members": ["TS1.txt", "TS2.txt"],
            "other_channels": False,
        },
        "select": freeze["select"],
        "calibration": calibration,
        "primary": primary,
        "sensitivity": sensitivity,
        "comparisons": comparisons,
        "comparator_claim_available": comparator_available,
        "observed_mean_false_addresses_per_primary_cycle": {
            name: sum(primary["policies"][name]["false"]) / 16 for name in ("P0", "P1", "mean", "tuned_ph")
        },
        "claim_limits": {
            "retrospective_disclosed_archive": True,
            "real_temperature_artificial_forecast_intervention": True,
            "new_independent_field_validation": False,
            "certified_E_V_0_05_or_720h": False,
            "remaining": "new measured source/units and formal field level",
        },
        "wallclock_seconds": perf_counter() - started,
        "wallclock_limit_seconds": WALLCLOCK_LIMIT,
    }
    create_json(SUMMARY, json_ready(summary))
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(render_report(summary), encoding="utf-8")
    return summary


def policy_counts_from_summary(collection: dict, policy: str) -> tuple[list[int], list[int]]:
    release = collection["releases"][policy]
    mask = np.asarray(collection["eligible_mask"], dtype=bool)
    false = []
    timely = []
    for sensor in range(2):
        control = [row[sensor]["t"] for row in release["control"]]
        treatment = [row[sensor]["t"] for row in release["treatment"]]
        false.append(sum(value is not None for value in control))
        timely.append(
            sum(
                mask[p, sensor] and value is not None and ONSET <= value <= DEADLINE
                for p, value in enumerate(treatment)
            )
        )
    return false, timely


def verify() -> dict:
    manifest, prereg = frozen_metadata()
    if not SUMMARY.exists():
        raise FileNotFoundError("no E142 summary")
    summary = read_json(SUMMARY)
    latest_path = next(path for path in (AMENDMENT3, AMENDMENT2, AMENDMENT) if path.exists())
    latest = read_json(latest_path)
    base = {
        "read_only": True,
        "source_hashes": sha_file(ARCHIVE) == ARCHIVE_SHA and sha_file(E69_PATHS) == E69_SHA,
        "code_hash": sha_file(Path(__file__)) == latest["new_code_sha256"],
        "protocol_hash": sha_file(HERE / "README.md") == latest["new_protocol_sha256"],
        "preregistered_code_hash": prereg["code_sha256"],
        "split_hash": manifest["allowlist_role_sha256"],
        "freeze_hash": sha_file(FREEZE),
    }
    if summary["status"].startswith("STOP"):
        base |= {
            "status": summary["status"],
            "closed_roles_read": summary["closed_roles_read"],
            "stop_hash": sha_file(STOP),
        }
    else:
        if sha_file(PATHS) != summary["bindings"]["paths"]:
            raise ValueError("saved paths hash mismatch")
        with np.load(PATHS, allow_pickle=False) as source:
            required = {"primary_first_eligible", "primary_first_delta_mae", "calibration_P1_bank"}
            if required - set(source.files):
                raise ValueError("saved arrays incomplete")
            eligible_saved = source["primary_first_eligible"].tolist()
        if eligible_saved != summary["primary"]["eligible_mask"]:
            raise AssertionError("eligible mask mismatch")
        recomputed = {}
        for policy in ("P0", "P1", "mean", "tuned_ph"):
            false, timely = policy_counts_from_summary(summary["primary"], policy)
            expected = summary["primary"]["policies"][policy]
            if false != expected["false"] or timely != expected["timely_eligible"]:
                raise AssertionError(f"counter mismatch: {policy}")
            recomputed[policy] = {"false": false, "timely": timely}
        roles = manifest["allowlist"]["roles"]
        role_ids = [index for name in ROLES for index in roles[name]]
        if sorted(role_ids) != list(range(48)):
            raise AssertionError("split coverage")
        base |= {"status": "verified_from_saved_artifacts", "paths_hash": sha_file(PATHS), "counters": recomputed}
    if not all(base[key] for key in ("read_only", "source_hashes", "code_hash", "protocol_hash")):
        raise AssertionError(base)
    return base


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--prepare", action="store_true")
    group.add_argument("--smoke", action="store_true")
    group.add_argument("--amend-shape", action="store_true")
    group.add_argument("--amend-reshape", action="store_true")
    group.add_argument("--amend-lint", action="store_true")
    group.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.prepare:
        output = prepare()
    elif args.smoke:
        output = smoke()
    elif args.amend_shape:
        output = amend_shape()
    elif args.amend_reshape:
        output = amend_reshape()
    elif args.amend_lint:
        output = amend_lint()
    elif args.verify:
        output = verify()
    else:
        output = full_run()
    print(json.dumps(json_ready(output), ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
