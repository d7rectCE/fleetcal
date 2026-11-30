"""Run the staged, finite-pool E136 PS1 random-role experiment."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import platform
import secrets
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import river
from river.drift import KSWIN, PageHinkley

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
ARCHIVE = HERE.parent / "E05J-real-score-transfer" / "input" / "hydraulics.zip"
ARCHIVE_SHA = "24128aad2ee45eea7e6b63ebbd9992cdf25d0483a2cebefbfc13bc69079af1f2"
PROFILE_SHA = "867987ca884b2f0fd607ad3918329eba887d095af2befa21122cea518eaa584a"
EXPECTED_FIT = [
    (100, 80, 90),
    (100, 73, 115),
    (100, 73, 100),
    (100, 100, 130),
    (20, 90, 90),
    (20, 90, 100),
    (100, 90, 115),
    (3, 80, 130),
]
PH_GRID = (50.0, 100.0, 200.0, 400.0, 800.0)
KS_GRID = (0.0005, 0.001, 0.005, 0.01, 0.05)
PH_ARGS = {"min_instances": 30, "delta": 0.005, "alpha": 0.9999, "mode": "up"}
WARM = 100
FIRST_SECOND = 10
HORIZON = 60
LEVEL = 0.05

METADATA = RESULTS / "metadata-manifest.json"
SPLIT = RESULTS / "split-manifest.json"
PREREG = RESULTS / "preregistration.json"
SMOKE = RESULTS / "toy-smoke.json"
FIT = RESULTS / "fit-freeze.json"
RECEIPT = RESULTS / "randomization-receipt.json"
RANDOMIZED = RESULTS / "randomized-result.json"
ENUMERATION = RESULTS / "role-enumeration.json"
ENUMERATION_CSV = RESULTS / "role-enumeration.csv"
SUMMARY = RESULTS / "summary.json"


def canonical_bytes(value: object) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
    ).encode()


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def load_json(path: Path) -> dict:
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
    RECEIPT.parent.mkdir(parents=True, exist_ok=True)
    data = canonical_bytes(value)
    descriptor = os.open(RECEIPT, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)
    try:
        view = memoryview(data)
        while view:
            view = view[os.write(descriptor, view) :]
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return sha_bytes(data)


def versions() -> dict:
    return {"python": platform.python_version(), "numpy": np.__version__, "river": river.__version__}


def metadata_objects() -> tuple[dict, dict, dict]:
    if sha_file(ARCHIVE) != ARCHIVE_SHA:
        raise ValueError("unexpected archive SHA-256")
    with ZipFile(ARCHIVE) as archive:
        raw = archive.read("profile.txt")
    if sha_bytes(raw) != PROFILE_SHA:
        raise ValueError("unexpected profile.txt SHA-256")
    labels = np.loadtxt(io.BytesIO(raw), dtype=np.int64)
    if labels.shape != (2205, 5):
        raise ValueError(f"unexpected profile shape {labels.shape}")
    groups: dict[tuple[int, int, int, int], list[int]] = {}
    for row_index, row in enumerate(labels):
        cooler, valve, pump, accumulator, stable = map(int, row)
        if stable == 0 and pump in (0, 1, 2):
            groups.setdefault((cooler, valve, accumulator, pump), []).append(row_index)
    contexts = sorted({key[:3] for key in groups})
    if len(contexts) != 48:
        raise ValueError(f"expected 48 complete contexts, got {len(contexts)}")
    selected = []
    for context in contexts:
        for pump in (0, 1, 2):
            rows = groups.get((*context, pump), [])
            if len(rows) < 5:
                raise ValueError(f"no fifth stable row for {context}, pump={pump}")
            selected.append({"context": list(context), "pump": pump, "row": rows[4], "stable_count": len(rows)})
    domain = b"fleetcal:E136:fit:v1\x00"
    ordered = sorted(
        contexts,
        key=lambda c: (hashlib.sha256(domain + f"{c[0]}|{c[1]}|{c[2]}".encode("ascii")).digest(), c),
    )
    fit, confirmation = ordered[:8], sorted(ordered[8:])
    if fit != EXPECTED_FIT:
        raise ValueError(f"fit split mismatch: {fit}")
    metadata = {
        "schema": "fleetcal.e136.metadata.v1",
        "archive_sha256": ARCHIVE_SHA,
        "profile_sha256": PROFILE_SHA,
        "profile_shape": list(labels.shape),
        "contexts": len(contexts),
        "paths": len(selected),
        "selection": selected,
    }
    split = {
        "schema": "fleetcal.e136.split.v1",
        "rule": "sha256(fleetcal:E136:fit:v1\\0 + ascii(cooler|valve|accumulator)); first 8 fit; remaining 40 lexicographic",
        "fit": [list(c) for c in fit],
        "confirmation": [list(c) for c in confirmation],
    }
    prereg = {
        "schema": "fleetcal.e136.preregistration.v1",
        "experiment": "E136-ps1-random-role",
        "code_sha256": sha_file(Path(__file__)),
        "metadata_sha256": sha_bytes(canonical_bytes(metadata)),
        "split_sha256": sha_bytes(canonical_bytes(split)),
        "source": {"archive_sha256": ARCHIVE_SHA, "profile_sha256": PROFILE_SHA, "member": "PS1.txt"},
        "versions": versions(),
        "profile": {
            "seconds": 60,
            "samples_per_second": 100,
            "design": ["intercept", "cooler/100", "valve/100", "accumulator/100"],
            "ols": "numpy.linalg.lstsq(rcond=None), separately per second",
            "scale": "max(1e-6, q75-q25), numpy.quantile(method=linear), global fit residuals",
            "input": "max(0,(mu_t-PS1_t)/scale)",
        },
        "observation": {"warm_zeros": WARM, "eligible_seconds": [FIRST_SECOND, HORIZON]},
        "candidate": {"class": "river.drift.PageHinkley", **PH_ARGS, "threshold": 50.0, "score": "z_t at native flag"},
        "baselines": {
            "ph_thresholds": list(PH_GRID),
            "kswin": {
                "window_size": 100,
                "stat_size": 30,
                "alphas": list(KS_GRID),
                "seed_rule": "sha256(fleetcal:E136:kswin:v1\\0||split_sha256)[:8] mod 2^32",
            },
            "eligibility": "coverage 8/8 and healthy releases 0/8",
            "selection": "max weak@30, max weak@60, then larger PH threshold or smaller KSWIN alpha",
        },
        "randomization": "secrets.randbelow(40), no external seed/J, durable O_EXCL receipt",
        "confirmatory": {"level": LEVEL, "ties": ">=", "single_output": "randomized pump=1 p_J"},
        "utility": {"coverage": 40, "false_max": 2, "weak30_gain": 8, "weak60": "not below best baseline"},
    }
    return metadata, split, prereg


def ensure_frozen() -> tuple[dict, dict, dict]:
    metadata, split, prereg = metadata_objects()
    for path, expected in ((METADATA, metadata), (SPLIT, split), (PREREG, prereg)):
        if not path.exists() or path.read_bytes() != canonical_bytes(expected):
            raise ValueError(f"frozen artifact mismatch: {path.name}")
    return metadata, split, prereg


def stage_metadata() -> dict:
    metadata, split, prereg = metadata_objects()
    hashes = {
        "metadata_sha256": write_new(METADATA, metadata),
        "split_sha256": write_new(SPLIT, split),
        "preregistration_sha256": write_new(PREREG, prereg),
    }
    return {"status": "frozen", **hashes, "fit": split["fit"], "confirmation": len(split["confirmation"])}


def ks_seed(split_hash: str) -> int:
    digest = hashlib.sha256(b"fleetcal:E136:kswin:v1\x00" + split_hash.encode("ascii")).digest()
    return int.from_bytes(digest[:8], "big") % (2**32)


def period_statistic(z: np.ndarray, method: str, parameter: float, seed: int) -> dict:
    values = np.asarray(z, dtype=float)
    if values.shape != (HORIZON,) or not np.isfinite(values).all() or (values < 0).any():
        raise ValueError("period input must be 60 finite nonnegative values")
    if method == "ph":
        detector = PageHinkley(threshold=float(parameter), **PH_ARGS)
    elif method == "kswin":
        detector = KSWIN(alpha=float(parameter), window_size=100, stat_size=30, seed=int(seed))
    else:
        raise ValueError("unknown detector")
    flags = []
    for value in np.zeros(WARM):
        detector.update(float(value))
    for second, value in enumerate(values, 1):
        detector.update(float(value))
        if detector.drift_detected and second >= FIRST_SECOND:
            strength = None
            if method == "ph":
                strength = float(detector._sum_increase - detector._min_increase)
            flags.append({"second": second, "score": float(value), "native_strength": strength})
    return {"coverage": True, "flags": flags, "maximum": max((f["score"] for f in flags), default=None)}


def stage_smoke() -> dict:
    ensure_frozen()
    seed = ks_seed(sha_file(SPLIT))
    quiet = np.zeros(60)
    step = np.r_[np.zeros(19), np.full(41, 200.0)]
    quiet_ph = period_statistic(quiet, "ph", 50.0, seed)
    step_ph = period_statistic(step, "ph", 50.0, seed)
    quiet_ks = period_statistic(quiet, "kswin", 0.005, seed)
    step_ks = period_statistic(step, "kswin", 0.005, seed)
    bank = np.arange(39, dtype=float)
    tied = (1 + int(np.count_nonzero(bank >= 38.0))) / 40
    two_of_forty = (1 + int(np.count_nonzero(bank >= 37.0))) / 40
    fixed_a = (1 + sum(x >= 100 for x in [0] * 39)) / 40
    fixed_b = (1 + sum(x >= 0 for x in [100] + [0] * 38)) / 40
    if quiet_ph["flags"] or quiet_ks["flags"] or tied != 2 / 40 or two_of_forty != 3 / 40:
        raise AssertionError("toy rank or quiet-path smoke failed")
    if fixed_a != 1 / 40 or fixed_b != 1.0:
        raise AssertionError("fixed-index counterexample failed")
    if not step_ph["flags"] or not step_ks["flags"]:
        raise AssertionError("toy step must produce native flags")
    result = {
        "status": "passed",
        "no_ps1_read": True,
        "split_sha256": sha_file(SPLIT),
        "kswin_seed": seed,
        "quiet_ph_flags": 0,
        "quiet_kswin_flags": 0,
        "step_ph_first": step_ph["flags"][0]["second"],
        "step_kswin_first": step_ks["flags"][0]["second"],
        "inclusive_tie_p": tied,
        "third_rank_p": two_of_forty,
        "fixed_index_pair": [fixed_a, fixed_b],
        "confirmation_guard": not RECEIPT.exists(),
    }
    write_new(SMOKE, result)
    return result


def selected_rows(metadata: dict) -> dict[tuple[tuple[int, int, int], int], int]:
    return {(tuple(item["context"]), int(item["pump"])): int(item["row"]) for item in metadata["selection"]}


def read_ps1_rows(row_indices: set[int]) -> dict[int, np.ndarray]:
    if not row_indices:
        return {}
    found = {}
    with ZipFile(ARCHIVE) as archive, archive.open("PS1.txt") as stream:
        for index, raw in enumerate(stream):
            if index in row_indices:
                values = np.fromstring(raw.decode("ascii"), sep=" ", dtype=float)
                if values.size != 6000 or not np.isfinite(values).all():
                    raise ValueError(f"PS1 row {index}: expected 6000 finite values, got {values.size}")
                found[index] = values.reshape(60, 100).mean(axis=1)
                if len(found) == len(row_indices):
                    break
    missing = row_indices - found.keys()
    if missing:
        raise ValueError(f"missing PS1 rows: {sorted(missing)}")
    return found


def design(contexts: list[tuple[int, int, int]]) -> np.ndarray:
    return np.array([[1.0, c / 100, v / 100, a / 100] for c, v, a in contexts])


def fit_profile(contexts: list[tuple[int, int, int]], healthy: np.ndarray) -> tuple[np.ndarray, float]:
    x = design(contexts)
    if np.linalg.matrix_rank(x) != 4:
        raise ValueError("profile design is rank deficient")
    beta = np.linalg.lstsq(x, healthy, rcond=None)[0]
    residuals = healthy - x @ beta
    q25, q75 = np.quantile(residuals, [0.25, 0.75], method="linear")
    return beta, max(1e-6, float(q75 - q25))


def z_path(context: tuple[int, int, int], values: np.ndarray, beta: np.ndarray, scale: float) -> np.ndarray:
    prediction = design([context]) @ beta
    return np.maximum(0.0, (prediction[0] - values) / scale)


def stage_fit() -> dict:
    metadata, split, prereg = ensure_frozen()
    if not SMOKE.exists() or load_json(SMOKE).get("status") != "passed":
        raise RuntimeError("toy smoke must pass before fit")
    rows = selected_rows(metadata)
    fit_contexts = [tuple(c) for c in split["fit"]]
    needed = {rows[(c, pump)] for c in fit_contexts for pump in (0, 1, 2)}
    raw = read_ps1_rows(needed)
    paths = np.array([[raw[rows[(c, pump)]] for pump in (0, 1, 2)] for c in fit_contexts])
    seed = ks_seed(sha_file(SPLIT))
    loo_z = np.empty((8, 3, 60))
    loo_scales = []
    ranks = []
    for held in range(8):
        train = [c for index, c in enumerate(fit_contexts) if index != held]
        healthy = np.array([paths[index, 0] for index in range(8) if index != held])
        beta, scale = fit_profile(train, healthy)
        ranks.append(int(np.linalg.matrix_rank(design(train))))
        loo_scales.append(scale)
        for pump in (0, 1, 2):
            loo_z[held, pump] = z_path(fit_contexts[held], paths[held, pump], beta, scale)

    def counters(method: str, parameter: float) -> dict:
        stats = [[period_statistic(loo_z[i, pump], method, parameter, seed) for pump in (0, 1, 2)] for i in range(8)]
        return {
            "parameter": parameter,
            "coverage": sum(all(item["coverage"] for item in row) for row in stats),
            "healthy": sum(bool(row[0]["flags"]) for row in stats),
            "weak30": sum(any(flag["second"] <= 30 for flag in row[1]["flags"]) for row in stats),
            "weak60": sum(bool(row[1]["flags"]) for row in stats),
            "strong30": sum(any(flag["second"] <= 30 for flag in row[2]["flags"]) for row in stats),
            "strong60": sum(bool(row[2]["flags"]) for row in stats),
        }

    ph = [counters("ph", value) for value in PH_GRID]
    ks = [counters("kswin", value) for value in KS_GRID]
    eligible_ph = [row for row in ph if row["coverage"] == 8 and row["healthy"] == 0]
    eligible_ks = [row for row in ks if row["coverage"] == 8 and row["healthy"] == 0]
    chosen_ph = max(eligible_ph, key=lambda row: (row["weak30"], row["weak60"], row["parameter"]), default=None)
    chosen_ks = max(eligible_ks, key=lambda row: (row["weak30"], row["weak60"], -row["parameter"]), default=None)
    beta, scale = fit_profile(fit_contexts, paths[:, 0])
    source = [counters("ph", 50.0)][0]
    status = "ready" if chosen_ph is not None and chosen_ks is not None else "stop_no_eligible_baseline"
    result = {
        "schema": "fleetcal.e136.fit-freeze.v1",
        "status": status,
        "preregistration_sha256": sha_file(PREREG),
        "code_sha256": prereg["code_sha256"],
        "split_sha256": sha_file(SPLIT),
        "source_archive_sha256": ARCHIVE_SHA,
        "versions": versions(),
        "fit_contexts": [list(c) for c in fit_contexts],
        "rows_read": sorted(needed),
        "rows_read_count": len(needed),
        "loo_design_ranks": ranks,
        "loo_scales": loo_scales,
        "candidate_source": source,
        "ph_candidates": ph,
        "kswin_candidates": ks,
        "selected_ph": chosen_ph,
        "selected_kswin": chosen_ks,
        "profile_beta": beta.tolist(),
        "profile_scale": scale,
        "kswin_seed": seed,
        "confirmation_read": False,
    }
    write_new(FIT, result)
    return result


def validate_pre_draw() -> tuple[dict, dict, dict, dict]:
    metadata, split, prereg = ensure_frozen()
    fit = load_json(FIT)
    checks = {
        "preregistration_sha256": sha_file(PREREG),
        "code_sha256": sha_file(Path(__file__)),
        "fit_sha256": sha_file(FIT),
        "source_archive_sha256": sha_file(ARCHIVE),
        "split_sha256": sha_file(SPLIT),
        "ordered_confirmation_sha256": sha_bytes(canonical_bytes(split["confirmation"])),
        "versions": versions(),
    }
    if (
        fit["status"] != "ready"
        or checks["code_sha256"] != prereg["code_sha256"]
        or checks["source_archive_sha256"] != ARCHIVE_SHA
    ):
        raise RuntimeError("pre-draw freeze check failed")
    if (
        fit["preregistration_sha256"] != checks["preregistration_sha256"]
        or fit["split_sha256"] != checks["split_sha256"]
        or fit["versions"] != checks["versions"]
    ):
        raise RuntimeError("fit freeze bindings do not match")
    return metadata, split, fit, checks


def stage_draw() -> dict:
    _, _, _, checks = validate_pre_draw()
    if RECEIPT.exists():
        existing = load_json(RECEIPT)
        if existing.get("bindings") != checks or not 0 <= existing.get("J", -1) < 40:
            raise RuntimeError("existing receipt is damaged or does not match; refusing overwrite")
        return {"status": "existing_valid_receipt", "J": existing["J"], "receipt_sha256": sha_file(RECEIPT)}
    role = secrets.randbelow(40)
    receipt = {
        "schema": "fleetcal.e136.randomization-receipt.v1",
        "J": role,
        "population": 40,
        "api": "python.secrets.randbelow",
        "entropy_backend": "secrets.SystemRandom using the highest-quality OS source exposed by Python",
        "python_implementation": sys.implementation.name,
        "python_version": platform.python_version(),
        "os": os.name,
        "external_seed_or_J_accepted": False,
        "bindings": checks,
        "durability": {"creation": "os.open O_CREAT|O_EXCL", "file_fsync": True},
    }
    digest = write_exclusive_receipt(receipt)
    return {"status": "drawn_once", "J": role, "receipt_sha256": digest}


def state_result(stat: dict, bank: list[float | None]) -> dict:
    maximum = None
    trace = []
    release = None
    p_release = None
    for flag in stat["flags"]:
        maximum = flag["score"] if maximum is None else max(maximum, flag["score"])
        exceed = sum(value is not None and value >= maximum for value in bank)
        p_value = (1 + exceed) / 40
        trace.append({**flag, "running_maximum": maximum, "p": p_value})
        if release is None and p_value <= LEVEL:
            release, p_release = flag["second"], p_value
    p_full = min((row["p"] for row in trace), default=1.0)
    return {
        "release_second": release,
        "p_at_release": p_release,
        "p_full_period": p_full,
        "flags": trace,
        "period_maximum": maximum,
    }


def frozen_profile(fit: dict) -> tuple[np.ndarray, float]:
    return np.asarray(fit["profile_beta"], dtype=float), float(fit["profile_scale"])


def stage_confirm() -> dict:
    metadata, split, fit, checks = validate_pre_draw()
    if not RECEIPT.exists():
        raise RuntimeError("draw receipt required")
    if RANDOMIZED.exists():
        raise FileExistsError("randomized result already exists; refusing overwrite")
    receipt = load_json(RECEIPT)
    if receipt["bindings"] != checks:
        raise RuntimeError("receipt bindings mismatch")
    role = int(receipt["J"])
    contexts = [tuple(c) for c in split["confirmation"]]
    rows = selected_rows(metadata)
    requested = {rows[(context, 0)] for index, context in enumerate(contexts) if index != role}
    requested.add(rows[(contexts[role], 1)])
    raw = read_ps1_rows(requested)
    beta, scale = frozen_profile(fit)
    bank_stats = []
    for index, context in enumerate(contexts):
        if index == role:
            bank_stats.append(None)
        else:
            z = z_path(context, raw[rows[(context, 0)]], beta, scale)
            bank_stats.append(period_statistic(z, "ph", 50.0, fit["kswin_seed"]))
    weak_z = z_path(contexts[role], raw[rows[(contexts[role], 1)]], beta, scale)
    weak_stat = period_statistic(weak_z, "ph", 50.0, fit["kswin_seed"])
    bank = [stat["maximum"] for stat in bank_stats if stat is not None]
    confirm = state_result(weak_stat, bank)
    result = {
        "schema": "fleetcal.e136.randomized-result.v1",
        "bindings": {**checks, "receipt_sha256": sha_file(RECEIPT)},
        "J": role,
        "context": list(contexts[role]),
        "rows_read": sorted(requested),
        "rows_read_count": len(requested),
        "healthy_J_read": False,
        "other_weak_read": False,
        "strong_read": False,
        "bank_maxima": bank,
        "weak_z": weak_z.tolist(),
        "result": confirm,
        "formal_verdict": "GO" if confirm["p_full_period"] <= LEVEL else "NO-GO",
    }
    write_new(RANDOMIZED, result)
    return result


def outcome_from_stats(stat: dict, bank: list[float | None]) -> dict:
    result = state_result(stat, bank)
    release = result["release_second"]
    return {
        "release": release,
        "by30": release is not None and release <= 30,
        "by60": release is not None,
        "p_full": result["p_full_period"],
        "maximum": result["period_maximum"],
    }


def stage_enumerate() -> dict:
    metadata, split, fit, checks = validate_pre_draw()
    if not RANDOMIZED.exists():
        raise RuntimeError("sealed randomized result required")
    if ENUMERATION.exists() or ENUMERATION_CSV.exists() or SUMMARY.exists():
        raise FileExistsError("enumeration artifacts already exist; refusing overwrite")
    randomized = load_json(RANDOMIZED)
    contexts = [tuple(c) for c in split["confirmation"]]
    rows = selected_rows(metadata)
    requested = {rows[(context, pump)] for context in contexts for pump in (0, 1, 2)}
    raw = read_ps1_rows(requested)
    beta, scale = frozen_profile(fit)
    ph_parameter = float(fit["selected_ph"]["parameter"])
    ks_parameter = float(fit["selected_kswin"]["parameter"])
    candidate = []
    baseline_ph = []
    baseline_ks = []
    z_saved = []
    for context in contexts:
        context_z = []
        c_stats = []
        p_stats = []
        k_stats = []
        for pump in (0, 1, 2):
            z = z_path(context, raw[rows[(context, pump)]], beta, scale)
            context_z.append(z.tolist())
            c_stats.append(period_statistic(z, "ph", 50.0, fit["kswin_seed"]))
            p_stats.append(period_statistic(z, "ph", ph_parameter, fit["kswin_seed"]))
            k_stats.append(period_statistic(z, "kswin", ks_parameter, fit["kswin_seed"]))
        z_saved.append(context_z)
        candidate.append(c_stats)
        baseline_ph.append(p_stats)
        baseline_ks.append(k_stats)
    healthy_maxima = [row[0]["maximum"] for row in candidate]
    records = []
    for role, context in enumerate(contexts):
        bank = [value for index, value in enumerate(healthy_maxima) if index != role]
        row = {"role": role, "context": list(context)}
        for pump, name in enumerate(("healthy", "weak", "strong")):
            wrapper = outcome_from_stats(candidate[role][pump], bank)
            ph_flags = baseline_ph[role][pump]["flags"]
            ks_flags = baseline_ks[role][pump]["flags"]
            row[name] = {
                "wrapper": wrapper,
                "ph_release": ph_flags[0]["second"] if ph_flags else None,
                "kswin_release": ks_flags[0]["second"] if ks_flags else None,
                "candidate_native_flags": len(candidate[role][pump]["flags"]),
            }
        records.append(row)
    role = int(randomized["J"])
    recheck = records[role]["weak"]["wrapper"]
    sealed = randomized["result"]
    if recheck["release"] != sealed["release_second"] or recheck["p_full"] != sealed["p_full_period"]:
        raise AssertionError("enumeration does not reproduce sealed J result")

    def counts(method: str) -> dict:
        result = {}
        for state in ("healthy", "weak", "strong"):
            if method == "wrapper":
                releases = [row[state]["wrapper"]["release"] for row in records]
            else:
                releases = [row[state][f"{method}_release"] for row in records]
            result[state] = {
                "by30": sum(value is not None and value <= 30 for value in releases),
                "by60": sum(value is not None for value in releases),
            }
        return result

    totals = {"wrapper": counts("wrapper"), "ph": counts("ph"), "kswin": counts("kswin")}
    best30 = max(totals["ph"]["weak"]["by30"], totals["kswin"]["weak"]["by30"])
    best60 = max(totals["ph"]["weak"]["by60"], totals["kswin"]["weak"]["by60"])
    utility_go = (
        totals["wrapper"]["healthy"]["by60"] <= 2
        and totals["wrapper"]["healthy"]["by60"] <= totals["ph"]["healthy"]["by60"]
        and totals["wrapper"]["healthy"]["by60"] <= totals["kswin"]["healthy"]["by60"]
        and totals["wrapper"]["weak"]["by60"] >= best60
        and totals["wrapper"]["weak"]["by30"] >= best30 + 8
    )
    formal_go = sealed["p_full_period"] <= LEVEL
    result = {
        "schema": "fleetcal.e136.role-enumeration.v1",
        "bindings": {**checks, "randomized_result_sha256": sha_file(RANDOMIZED)},
        "coverage": {"wrapper": 40, "ph": 40, "kswin": 40},
        "selected": {"ph_threshold": ph_parameter, "kswin_alpha": ks_parameter},
        "totals": totals,
        "J_reproduced": True,
        "utility_go": utility_go,
        "formal_go": formal_go,
        "overall_verdict": "GO" if utility_go and formal_go else "NO-GO",
        "records": records,
        "z_paths": z_saved,
    }
    write_new(ENUMERATION, result)
    with ENUMERATION_CSV.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(
            [
                "role",
                "cooler",
                "valve",
                "accumulator",
                "state",
                "wrapper_release",
                "wrapper_p_full",
                "ph_release",
                "kswin_release",
                "candidate_native_flags",
            ]
        )
        for row in records:
            for state in ("healthy", "weak", "strong"):
                item = row[state]
                writer.writerow(
                    [
                        row["role"],
                        *row["context"],
                        state,
                        item["wrapper"]["release"],
                        item["wrapper"]["p_full"],
                        item["ph_release"],
                        item["kswin_release"],
                        item["candidate_native_flags"],
                    ]
                )
        stream.flush()
        os.fsync(stream.fileno())
    summary = {
        "experiment": "E136-ps1-random-role",
        "randomized": {
            "J": role,
            "context": randomized["context"],
            **sealed,
            "formal_verdict": randomized["formal_verdict"],
        },
        "finite_pool": {"coverage": result["coverage"], "totals": totals, "utility_go": utility_go},
        "verdict": result["overall_verdict"],
        "scope": {
            "p_value": "one uniformly randomized role under the finite-pool sharp null",
            "utility": "descriptive exact enumeration of this fixed pool",
            "operation": "not established for future cycles",
        },
    }
    write_new(SUMMARY, summary)
    return summary


def stage_verify() -> dict:
    metadata, split, prereg = ensure_frozen()
    checks = {
        "metadata_paths": metadata["paths"],
        "fit": len(split["fit"]),
        "confirmation": len(split["confirmation"]),
        "code_matches_prereg": sha_file(Path(__file__)) == prereg["code_sha256"],
    }
    if FIT.exists():
        fit = load_json(FIT)
        checks["fit_status"] = fit["status"]
        checks["fit_confirmation_read"] = fit["confirmation_read"]
    if RECEIPT.exists():
        _, _, _, bindings = validate_pre_draw()
        receipt = load_json(RECEIPT)
        checks["receipt_valid"] = receipt["bindings"] == bindings and 0 <= receipt["J"] < 40
    if RANDOMIZED.exists():
        randomized = load_json(RANDOMIZED)
        bank = randomized["bank_maxima"]
        rebuilt = state_result(
            {
                "flags": [
                    {"second": row["second"], "score": row["score"], "native_strength": row["native_strength"]}
                    for row in randomized["result"]["flags"]
                ]
            },
            bank,
        )
        checks["randomized_equal"] = rebuilt == randomized["result"]
    if ENUMERATION.exists():
        enumeration = load_json(ENUMERATION)
        records = enumeration["records"]

        def recount(method: str, state: str, deadline: int) -> int:
            key = "release" if method == "wrapper" else f"{method}_release"
            values = [row[state]["wrapper"][key] if method == "wrapper" else row[state][key] for row in records]
            return sum(value is not None and value <= deadline for value in values)

        checks["enumeration_counts_equal"] = all(
            enumeration["totals"][method][state][f"by{deadline}"] == recount(method, state, deadline)
            for method in ("wrapper", "ph", "kswin")
            for state in ("healthy", "weak", "strong")
            for deadline in (30, 60)
        )
    checks["read_only"] = True
    if not all(value for key, value in checks.items() if key.endswith(("matches_prereg", "valid", "equal"))):
        raise AssertionError(checks)
    return checks


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_mutually_exclusive_group(required=True)
    for name in ("metadata", "smoke", "fit", "draw", "confirm", "enumerate", "verify"):
        stages.add_argument(f"--{name}", action="store_true")
    args = parser.parse_args()
    function = next(
        name for name in ("metadata", "smoke", "fit", "draw", "confirm", "enumerate", "verify") if getattr(args, name)
    )
    result = globals()[f"stage_{function}"]()
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
