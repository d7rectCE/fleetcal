"""Fresh-panel calibration of the unchanged ARM rank-path statistic."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import time
from pathlib import Path

import numpy as np
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
RAW_PATH = RESULTS / "raw.npz"
SUMMARY_PATH = RESULTS / "summary.json"
FAILURE_PATH = RESULTS / "failure.json"

ROOT_SEED = 81400
N = 120
D = 20
K_CHANGED = 3
SPLIT = 60
GRID = np.arange(10, 111, dtype=np.int64)
PHI = 0.8
RHO = 0.4
SHIFT = 1.8
BANK_SIZE = 3999
AUDIT_SIZE = 3000
PERMUTATIONS = 199
WORKING_ALPHA = 0.04
NOMINAL_ALPHA = 0.05
DEADLINE_SECONDS = 180.0
AUDIT_CHUNK = 24
PERMUTATION_CHUNK = 4


def _array_sha256(values: np.ndarray) -> str:
    contiguous = np.ascontiguousarray(values)
    return hashlib.sha256(contiguous.view(np.uint8)).hexdigest()


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _generate_panels(count: int, rng: np.random.Generator) -> np.ndarray:
    """Stationary Gaussian AR(1) panels with equicorrelated innovations."""
    panels = np.empty((count, N, D), dtype=np.float64)
    common = rng.standard_normal((count, 1))
    idiosyncratic = rng.standard_normal((count, D))
    panels[:, 0, :] = np.sqrt(RHO) * common + np.sqrt(1.0 - RHO) * idiosyncratic
    innovation_scale = np.sqrt(1.0 - PHI**2)
    for index in range(1, N):
        common = rng.standard_normal((count, 1))
        idiosyncratic = rng.standard_normal((count, D))
        innovation = np.sqrt(RHO) * common + np.sqrt(1.0 - RHO) * idiosyncratic
        panels[:, index, :] = PHI * panels[:, index - 1, :] + innovation_scale * innovation
    return panels


def _rank_columns(values: np.ndarray) -> np.ndarray:
    """Column ranks for arrays shaped (..., time, coordinate)."""
    order = np.argsort(values, axis=-2)
    ranks = np.empty_like(order, dtype=np.float64)
    sequence_shape = (1,) * (values.ndim - 2) + (N, 1)
    sequence = np.arange(1, N + 1, dtype=np.float64).reshape(sequence_shape)
    np.put_along_axis(ranks, order, np.broadcast_to(sequence, values.shape), axis=-2)
    return ranks


def _m_from_ranks(ranks: np.ndarray) -> np.ndarray:
    """Unchanged ARM max-over-splits location/scale score."""
    centered = ranks - (N + 1) / 2.0
    split_shape = (1,) * (ranks.ndim - 2) + (len(GRID), 1)
    split = GRID.astype(np.float64).reshape(split_shape)

    location_cumulative = np.cumsum(centered, axis=-2)
    location_sum = np.take(location_cumulative, GRID - 1, axis=-2)
    location_variance = split * (N - split) * (N + 1) / 12.0
    maximum_location = np.max(np.abs(location_sum) / np.sqrt(location_variance), axis=-2)
    del location_cumulative, location_sum

    squared = centered**2
    squared_variance = np.var(squared, axis=-2)
    scale_centered = squared - np.mean(squared, axis=-2, keepdims=True)
    scale_cumulative = np.cumsum(scale_centered, axis=-2)
    scale_sum = np.take(scale_cumulative, GRID - 1, axis=-2)
    scale_variance = split * (N - split) / float(N) * np.expand_dims(squared_variance, axis=-2)
    maximum_scale = np.max(np.abs(scale_sum) / np.sqrt(np.maximum(scale_variance, 1e-12)), axis=-2)
    return np.maximum(maximum_location, maximum_scale)


def _rank_and_m(values: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    ranks = _rank_columns(values)
    return ranks, _m_from_ranks(ranks)


def _fresh_panel_pvalues(bank_m: np.ndarray, observed_m: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    sorted_coordinates = np.sort(bank_m, axis=0)
    raw = np.empty_like(observed_m)
    for coordinate in range(D):
        positions = np.searchsorted(sorted_coordinates[:, coordinate], observed_m[:, coordinate], side="left")
        raw[:, coordinate] = (1.0 + BANK_SIZE - positions) / (BANK_SIZE + 1.0)
    sorted_maximum = np.sort(np.max(bank_m, axis=1))
    adjusted_positions = np.searchsorted(sorted_maximum, observed_m.reshape(-1), side="left").reshape(observed_m.shape)
    adjusted = (1.0 + BANK_SIZE - adjusted_positions) / (BANK_SIZE + 1.0)
    fleet_positions = np.searchsorted(sorted_maximum, np.max(observed_m, axis=1), side="left")
    fleet = (1.0 + BANK_SIZE - fleet_positions) / (BANK_SIZE + 1.0)
    return raw, adjusted, fleet


def _permutation_indices(method: str, panel_index: int, scenario: int, count: int) -> np.ndarray:
    branch = 3 if method == "row" else 4
    rng = np.random.default_rng(np.random.SeedSequence([ROOT_SEED, branch, panel_index, scenario]))
    indices = np.empty((count, N), dtype=np.int64)
    if method == "row":
        for draw in range(count):
            indices[draw] = rng.permutation(N)
    elif method == "block10":
        within = np.arange(10, dtype=np.int64)
        for draw in range(count):
            order = rng.permutation(12)
            indices[draw] = (order[:, None] * 10 + within[None, :]).reshape(-1)
    else:
        raise ValueError(f"unknown permutation method: {method}")
    return indices


def _permutation_pvalues(
    ranks: np.ndarray,
    observed_m: np.ndarray,
    method: str,
    scenario: int,
    first_panel_index: int,
    permutations: int,
) -> tuple[np.ndarray, np.ndarray]:
    adjusted = np.empty_like(observed_m)
    fleet = np.empty(len(observed_m), dtype=np.float64)
    for chunk_start in range(0, len(ranks), PERMUTATION_CHUNK):
        chunk_end = min(chunk_start + PERMUTATION_CHUNK, len(ranks))
        chunk_count = chunk_end - chunk_start
        indices = np.empty((chunk_count, permutations, N), dtype=np.int64)
        for local_index in range(chunk_count):
            indices[local_index] = _permutation_indices(
                method,
                first_panel_index + chunk_start + local_index,
                scenario,
                permutations,
            )
        permuted = np.take_along_axis(
            ranks[chunk_start:chunk_end, None, :, :],
            indices[:, :, :, None],
            axis=-2,
        )
        permuted_m = _m_from_ranks(permuted)
        maximum_distribution = np.max(permuted_m, axis=2)
        observed = observed_m[chunk_start:chunk_end]
        adjusted[chunk_start:chunk_end] = (
            1.0 + np.sum(maximum_distribution[:, :, None] >= observed[:, None, :], axis=1)
        ) / (permutations + 1.0)
        fleet[chunk_start:chunk_end] = (
            1.0 + np.sum(maximum_distribution >= np.max(observed, axis=1)[:, None], axis=1)
        ) / (permutations + 1.0)
    return adjusted, fleet


def _upper_cp(count: int, total: int, confidence: float) -> float:
    if count == total:
        return 1.0
    return float(beta.ppf(confidence, count + 1, total - count))


def _method_metrics(
    adjusted_full: np.ndarray,
    fleet_full: np.ndarray,
    adjusted_mixed: np.ndarray,
    fleet_mixed: np.ndarray,
    alpha: float,
) -> dict[str, object]:
    full_false = np.any(adjusted_full <= alpha, axis=1)
    mixed_false = np.any(adjusted_mixed[:, K_CHANGED:] <= alpha, axis=1)
    altered = adjusted_mixed[:, :K_CHANGED] <= alpha
    return {
        "alpha": alpha,
        "full_fwer_count": int(np.sum(full_false)),
        "full_fwer": float(np.mean(full_false)),
        "full_fwer_upper_95": _upper_cp(int(np.sum(full_false)), AUDIT_SIZE, 0.95),
        "mixed_fwer_count": int(np.sum(mixed_false)),
        "mixed_fwer": float(np.mean(mixed_false)),
        "mixed_fwer_upper_95": _upper_cp(int(np.sum(mixed_false)), AUDIT_SIZE, 0.95),
        "altered_any_count": int(np.sum(np.any(altered, axis=1))),
        "altered_any_power": float(np.mean(np.any(altered, axis=1))),
        "altered_coordinate_power": float(np.mean(altered)),
        "full_fleet_count": int(np.sum(fleet_full <= alpha)),
        "mixed_fleet_count": int(np.sum(fleet_mixed <= alpha)),
        "mixed_fleet_power": float(np.mean(fleet_mixed <= alpha)),
    }


def _build_results(raw: dict[str, np.ndarray]) -> dict[str, object]:
    methods: dict[str, object] = {}
    for name in ("bank", "row", "block10"):
        methods[name] = {
            "working": _method_metrics(
                raw[f"{name}_adjusted_full"],
                raw[f"{name}_fleet_full"],
                raw[f"{name}_adjusted_mixed"],
                raw[f"{name}_fleet_mixed"],
                WORKING_ALPHA,
            ),
            "nominal": _method_metrics(
                raw[f"{name}_adjusted_full"],
                raw[f"{name}_fleet_full"],
                raw[f"{name}_adjusted_mixed"],
                raw[f"{name}_fleet_mixed"],
                NOMINAL_ALPHA,
            ),
        }

    bonferroni: dict[str, object] = {}
    for label, alpha in (("working", WORKING_ALPHA), ("nominal", NOMINAL_ALPHA)):
        threshold = alpha / D
        full_v = np.sum(raw["bank_raw_full"] <= threshold, axis=1)
        mixed_v = np.sum(raw["bank_raw_mixed"][:, K_CHANGED:] <= threshold, axis=1)
        altered = raw["bank_raw_mixed"][:, :K_CHANGED] <= threshold
        bonferroni[label] = {
            "alpha": alpha,
            "local_threshold": threshold,
            "full_total_false": int(np.sum(full_v)),
            "full_e_v": float(np.mean(full_v)),
            "full_any_count": int(np.sum(full_v > 0)),
            "mixed_total_false": int(np.sum(mixed_v)),
            "mixed_e_v": float(np.mean(mixed_v)),
            "mixed_any_count": int(np.sum(mixed_v > 0)),
            "altered_coordinate_power": float(np.mean(altered)),
        }

    bank_working = methods["bank"]["working"]
    full_joint_upper = _upper_cp(int(bank_working["full_fwer_count"]), AUDIT_SIZE, 0.975)
    mixed_joint_upper = _upper_cp(int(bank_working["mixed_fwer_count"]), AUDIT_SIZE, 0.975)
    invariants = {
        "healthy_m_pair_equal": bool(
            np.array_equal(
                raw["audit_m_full"][:, K_CHANGED:],
                raw["audit_m_mixed"][:, K_CHANGED:],
            )
        ),
        "healthy_raw_pair_equal": bool(
            np.array_equal(
                raw["bank_raw_full"][:, K_CHANGED:],
                raw["bank_raw_mixed"][:, K_CHANGED:],
            )
        ),
        "healthy_adjusted_pair_equal": bool(
            np.array_equal(
                raw["bank_adjusted_full"][:, K_CHANGED:],
                raw["bank_adjusted_mixed"][:, K_CHANGED:],
            )
        ),
        "adjusted_dominates_raw": bool(
            np.all(raw["bank_adjusted_full"] >= raw["bank_raw_full"])
            and np.all(raw["bank_adjusted_mixed"] >= raw["bank_raw_mixed"])
        ),
    }
    gate = bool(
        all(invariants.values())
        and full_joint_upper <= NOMINAL_ALPHA
        and mixed_joint_upper <= NOMINAL_ALPHA
        and int(bank_working["full_fwer_count"]) > 0
        and int(bank_working["altered_any_count"]) > 0
    )
    return {
        "methods": methods,
        "bonferroni_e_v": bonferroni,
        "invariants": invariants,
        "gate": {
            "joint_confidence": 0.95,
            "cell_one_sided_confidence": 0.975,
            "full_fwer_upper": full_joint_upper,
            "mixed_fwer_upper": mixed_joint_upper,
            "limit": NOMINAL_ALPHA,
            "go": gate,
        },
    }


def _registered_parameters() -> dict[str, object]:
    return {
        "root_seed": ROOT_SEED,
        "n": N,
        "d": D,
        "k_changed": K_CHANGED,
        "split": SPLIT,
        "grid_start": int(GRID[0]),
        "grid_stop": int(GRID[-1]),
        "phi": PHI,
        "rho": RHO,
        "shift": SHIFT,
        "bank_size": BANK_SIZE,
        "audit_size": AUDIT_SIZE,
        "permutations": PERMUTATIONS,
        "working_alpha": WORKING_ALPHA,
        "nominal_alpha": NOMINAL_ALPHA,
        "deadline_seconds": DEADLINE_SECONDS,
    }


def run_full() -> None:
    if RAW_PATH.exists() or SUMMARY_PATH.exists() or FAILURE_PATH.exists():
        raise FileExistsError("full-run artifacts already exist; refusing to overwrite")
    started = time.perf_counter()

    bank_rng = np.random.default_rng(np.random.SeedSequence([ROOT_SEED, 1]))
    bank_m = np.empty((BANK_SIZE, D), dtype=np.float64)
    for start in range(0, BANK_SIZE, 256):
        end = min(start + 256, BANK_SIZE)
        bank_m[start:end] = _m_from_ranks(_rank_columns(_generate_panels(end - start, bank_rng)))

    raw: dict[str, np.ndarray] = {
        "bank_m": bank_m,
        "audit_m_full": np.empty((AUDIT_SIZE, D), dtype=np.float64),
        "audit_m_mixed": np.empty((AUDIT_SIZE, D), dtype=np.float64),
    }
    for method in ("row", "block10"):
        raw[f"{method}_adjusted_full"] = np.empty((AUDIT_SIZE, D), dtype=np.float64)
        raw[f"{method}_adjusted_mixed"] = np.empty((AUDIT_SIZE, D), dtype=np.float64)
        raw[f"{method}_fleet_full"] = np.empty(AUDIT_SIZE, dtype=np.float64)
        raw[f"{method}_fleet_mixed"] = np.empty(AUDIT_SIZE, dtype=np.float64)

    audit_rng = np.random.default_rng(np.random.SeedSequence([ROOT_SEED, 2]))
    for start in range(0, AUDIT_SIZE, AUDIT_CHUNK):
        if time.perf_counter() - started > DEADLINE_SECONDS:
            raise TimeoutError("E140 exceeded the registered 180 second deadline")
        end = min(start + AUDIT_CHUNK, AUDIT_SIZE)
        full = _generate_panels(end - start, audit_rng)
        mixed = full.copy()
        mixed[:, SPLIT:, :K_CHANGED] += SHIFT
        ranks_full, m_full = _rank_and_m(full)
        ranks_mixed, m_mixed = _rank_and_m(mixed)
        raw["audit_m_full"][start:end] = m_full
        raw["audit_m_mixed"][start:end] = m_mixed
        for method in ("row", "block10"):
            adjusted, fleet = _permutation_pvalues(ranks_full, m_full, method, 0, start, PERMUTATIONS)
            raw[f"{method}_adjusted_full"][start:end] = adjusted
            raw[f"{method}_fleet_full"][start:end] = fleet
            adjusted, fleet = _permutation_pvalues(ranks_mixed, m_mixed, method, 1, start, PERMUTATIONS)
            raw[f"{method}_adjusted_mixed"][start:end] = adjusted
            raw[f"{method}_fleet_mixed"][start:end] = fleet

    for scenario in ("full", "mixed"):
        raw_values, adjusted, fleet = _fresh_panel_pvalues(bank_m, raw[f"audit_m_{scenario}"])
        raw[f"bank_raw_{scenario}"] = raw_values
        raw[f"bank_adjusted_{scenario}"] = adjusted
        raw[f"bank_fleet_{scenario}"] = fleet

    elapsed = time.perf_counter() - started
    if elapsed > DEADLINE_SECONDS:
        raise TimeoutError("E140 exceeded the registered 180 second deadline")

    RESULTS.mkdir(parents=True, exist_ok=True)
    with RAW_PATH.open("xb") as stream:
        np.savez_compressed(stream, **raw)
    results = _build_results(raw)
    summary = {
        "schema_version": 1,
        "elapsed_seconds": elapsed,
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scipy": __import__("scipy").__version__,
        "platform": platform.platform(),
        "parameters": _registered_parameters(),
        "hashes": {
            "raw_sha256": _file_sha256(RAW_PATH),
            "bank_m_sha256": _array_sha256(bank_m),
            "audit_m_full_sha256": _array_sha256(raw["audit_m_full"]),
            "audit_m_mixed_sha256": _array_sha256(raw["audit_m_mixed"]),
        },
        "results": results,
    }
    with SUMMARY_PATH.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(summary, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True))


def verify() -> None:
    if FAILURE_PATH.exists():
        failure = json.loads(FAILURE_PATH.read_text(encoding="utf-8"))
        if RAW_PATH.exists() or SUMMARY_PATH.exists():
            raise AssertionError("timeout receipt must not coexist with result artifacts")
        if failure["parameters"] != _registered_parameters():
            raise AssertionError("failure parameters do not match preregistration")
        expected = {
            "schema_version": 1,
            "status": "timeout",
            "full_run_attempts": 1,
            "exception": "TimeoutError: E140 exceeded the registered 180 second deadline",
            "elapsed_relation": ">180 seconds at registered checkpoint",
            "raw_written": False,
            "scientific_gate": "not_evaluated",
            "parameters": _registered_parameters(),
        }
        if failure != expected:
            raise AssertionError("failure receipt content mismatch")
        print("VERIFY OK: registered timeout receipt matches; no result artifacts exist")
        return
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    if summary["parameters"] != _registered_parameters():
        raise AssertionError("summary parameters do not match preregistration")
    if summary["hashes"]["raw_sha256"] != _file_sha256(RAW_PATH):
        raise AssertionError("raw.npz SHA-256 mismatch")
    with np.load(RAW_PATH, allow_pickle=False) as archive:
        raw = {name: archive[name] for name in archive.files}
    if raw["bank_m"].shape != (BANK_SIZE, D):
        raise AssertionError("unexpected bank shape")
    if raw["audit_m_full"].shape != (AUDIT_SIZE, D):
        raise AssertionError("unexpected audit shape")
    for name, values in raw.items():
        if not np.isfinite(values).all():
            raise AssertionError(f"non-finite values in {name}")
    for name in (
        "row_adjusted_full",
        "row_adjusted_mixed",
        "block10_adjusted_full",
        "block10_adjusted_mixed",
    ):
        scaled = raw[name] * (PERMUTATIONS + 1)
        if not np.allclose(scaled, np.rint(scaled), rtol=0.0, atol=1e-12):
            raise AssertionError(f"non-grid permutation p-values in {name}")
    for scenario in ("full", "mixed"):
        recalculated = _fresh_panel_pvalues(raw["bank_m"], raw[f"audit_m_{scenario}"])
        for kind, expected in zip(("raw", "adjusted", "fleet"), recalculated):
            if not np.array_equal(raw[f"bank_{kind}_{scenario}"], expected):
                raise AssertionError(f"bank {kind} p-values mismatch for {scenario}")
        for method in ("bank", "row", "block10"):
            adjusted = raw[f"{method}_adjusted_{scenario}"]
            fleet = raw[f"{method}_fleet_{scenario}"]
            if not np.array_equal(np.min(adjusted, axis=1), fleet):
                raise AssertionError(f"fleet/maxT identity failed for {method}/{scenario}")
    hashes = summary["hashes"]
    if hashes["bank_m_sha256"] != _array_sha256(raw["bank_m"]):
        raise AssertionError("bank array hash mismatch")
    if hashes["audit_m_full_sha256"] != _array_sha256(raw["audit_m_full"]):
        raise AssertionError("full audit array hash mismatch")
    if hashes["audit_m_mixed_sha256"] != _array_sha256(raw["audit_m_mixed"]):
        raise AssertionError("mixed audit array hash mismatch")
    if _build_results(raw) != summary["results"]:
        raise AssertionError("summary does not match raw arrays")
    print("VERIFY OK: hashes, ranks, p-value grids, invariants, metrics and gates match")


def record_timeout() -> None:
    """Record the already observed first full-run timeout without rerunning it."""
    if RAW_PATH.exists() or SUMMARY_PATH.exists() or FAILURE_PATH.exists():
        raise FileExistsError("an E140 result or failure artifact already exists")
    RESULTS.mkdir(parents=True, exist_ok=True)
    failure = {
        "schema_version": 1,
        "status": "timeout",
        "full_run_attempts": 1,
        "exception": "TimeoutError: E140 exceeded the registered 180 second deadline",
        "elapsed_relation": ">180 seconds at registered checkpoint",
        "raw_written": False,
        "scientific_gate": "not_evaluated",
        "parameters": _registered_parameters(),
    }
    with FAILURE_PATH.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(failure, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps(failure, ensure_ascii=False, indent=2, sort_keys=True))


def smoke() -> None:
    rng = np.random.default_rng(np.random.SeedSequence([ROOT_SEED, 0]))
    panels = _generate_panels(512, rng)
    variance = float(np.var(panels))
    lag = float(np.corrcoef(panels[:, :-1, :].reshape(-1), panels[:, 1:, :].reshape(-1))[0, 1])
    cross = float(np.corrcoef(panels[:, :, 0].reshape(-1), panels[:, :, 1].reshape(-1))[0, 1])
    if not (0.95 <= variance <= 1.05 and 0.77 <= lag <= 0.83 and 0.35 <= cross <= 0.45):
        raise AssertionError(f"generator smoke failed: variance={variance}, lag={lag}, cross={cross}")
    full = panels[:3].copy()
    mixed = full.copy()
    mixed[:, SPLIT:, :K_CHANGED] += SHIFT
    ranks_full, m_full = _rank_and_m(full)
    _, m_mixed = _rank_and_m(mixed)
    if not np.array_equal(full[:, :, K_CHANGED:], mixed[:, :, K_CHANGED:]):
        raise AssertionError("healthy paths are not bitwise paired")
    if not np.array_equal(m_full[:, K_CHANGED:], m_mixed[:, K_CHANGED:]):
        raise AssertionError("healthy ARM scores are not bitwise paired")
    tiny_bank = _m_from_ranks(_rank_columns(panels[3:12]))
    raw_p, adjusted, fleet = _fresh_panel_pvalues_general(tiny_bank, m_full)
    if not np.all(adjusted >= raw_p) or not np.array_equal(np.min(adjusted, axis=1), fleet):
        raise AssertionError("fresh-panel rank invariants failed")
    for method in ("row", "block10"):
        adjusted, fleet = _permutation_pvalues(ranks_full, m_full, method, 0, 0, 9)
        if adjusted.shape != (3, D) or fleet.shape != (3,):
            raise AssertionError(f"{method} smoke shapes failed")
    print(
        f"SMOKE OK: variance={variance:.4f}, lag1={lag:.4f}, cross={cross:.4f}; "
        "paired paths and three calibration branches verified"
    )


def _fresh_panel_pvalues_general(
    bank_m: np.ndarray, observed_m: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Small-bank version used only by smoke without changing registered constants."""
    bank_size = len(bank_m)
    sorted_coordinates = np.sort(bank_m, axis=0)
    raw = np.empty_like(observed_m)
    for coordinate in range(D):
        positions = np.searchsorted(sorted_coordinates[:, coordinate], observed_m[:, coordinate], side="left")
        raw[:, coordinate] = (1.0 + bank_size - positions) / (bank_size + 1.0)
    sorted_maximum = np.sort(np.max(bank_m, axis=1))
    positions = np.searchsorted(sorted_maximum, observed_m.reshape(-1), side="left")
    adjusted = (1.0 + bank_size - positions.reshape(observed_m.shape)) / (bank_size + 1.0)
    fleet_positions = np.searchsorted(sorted_maximum, np.max(observed_m, axis=1), side="left")
    fleet = (1.0 + bank_size - fleet_positions) / (bank_size + 1.0)
    return raw, adjusted, fleet


def main() -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--verify", action="store_true")
    mode.add_argument("--record-timeout", action="store_true")
    args = parser.parse_args()
    if args.smoke:
        smoke()
    elif args.verify:
        verify()
    elif args.record_timeout:
        record_timeout()
    else:
        run_full()


if __name__ == "__main__":
    main()
