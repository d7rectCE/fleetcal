"""Bounded ARM whole-panel maxT audit with canonical integer rank scores."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import time
from pathlib import Path

import numba
import numpy as np
from numba import njit, prange
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
RAW_PATH = RESULTS / "raw.npz"
SUMMARY_PATH = RESULTS / "summary.json"
FAILURE_PATH = RESULTS / "failure.json"
DEVELOPMENT_PATH = RESULTS / "development.json"
PREREG_PATH = RESULTS / "preregistration.json"

ROOT_SEED = 141_291_106
N = 120
D = 20
K_CHANGED = 3
SPLIT = 60
GRID_START = 10
GRID_STOP = 110
PHI = 0.8
RHO = 0.4
SHIFT = 1.8
BANK_SIZE = 3999
AUDIT_SIZE = 3000
PERMUTATIONS = 199
WORKING_ALPHA = 0.04
NOMINAL_ALPHA = 0.05
DEADLINE_SECONDS = 180.0
FORECAST_LIMIT_SECONDS = 120.0
PERMUTATION_PANEL_CHUNK = 128
DEV_BANK_PANELS = 256
DEV_AUDIT_PANELS = 192


def _array_sha256(values: np.ndarray) -> str:
    contiguous = np.ascontiguousarray(values)
    return hashlib.sha256(contiguous.view(np.uint8)).hexdigest()


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _canonical_json_sha256(value: object) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _write_json_exclusive(path: Path, value: object) -> None:
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.write("\n")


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
    """Integer ranks for arrays shaped (panel, time, coordinate)."""
    order = np.argsort(values, axis=1)
    ranks = np.empty(order.shape, dtype=np.int16)
    sequence = np.arange(1, N + 1, dtype=np.int16).reshape(1, N, 1)
    np.put_along_axis(ranks, order, np.broadcast_to(sequence, values.shape), axis=1)
    return ranks


def _contributions(ranks: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Contiguous integer Wilcoxon and Mood contributions, panel/coordinate/time."""
    rank_pct = np.ascontiguousarray(np.transpose(ranks, (0, 2, 1)))
    location = (2 * rank_pct.astype(np.int32) - N - 1).astype(np.int16)
    scale = (3 * location.astype(np.int32) ** 2 - (N**2 - 1)).astype(np.int16)
    return np.ascontiguousarray(location), np.ascontiguousarray(scale)


def _inverse_denominators() -> tuple[np.ndarray, np.ndarray]:
    location = np.zeros(N, dtype=np.float64)
    scale = np.zeros(N, dtype=np.float64)
    centered = 2 * np.arange(1, N + 1, dtype=np.int64) - N - 1
    mood = 3 * centered**2 - (N**2 - 1)
    mood_variance = float(np.mean(mood.astype(np.float64) ** 2))
    for split in range(GRID_START, GRID_STOP + 1):
        location[split - 1] = 1.0 / np.sqrt(split * (N - split) * (N + 1) / 3.0)
        scale[split - 1] = 1.0 / np.sqrt(split * (N - split) / float(N) * mood_variance)
    return location, scale


LOCATION_INVERSE, SCALE_INVERSE = _inverse_denominators()


@njit(cache=False, fastmath=False, parallel=True)
def _score_indices(
    location: np.ndarray,
    scale: np.ndarray,
    indices: np.ndarray,
    location_inverse: np.ndarray,
    scale_inverse: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """One canonical streaming scorer for observed, bank and permuted rank paths."""
    panels = location.shape[0]
    draws = indices.shape[1]
    coordinates = location.shape[1]
    location_maximum = np.empty((panels, draws, coordinates), dtype=np.float64)
    scale_maximum = np.empty((panels, draws, coordinates), dtype=np.float64)
    for task in prange(panels * draws):
        panel = task // draws
        draw = task - panel * draws
        for coordinate in range(coordinates):
            location_sum = np.int64(0)
            scale_sum = np.int64(0)
            best_location = 0.0
            best_scale = 0.0
            for time_index in range(N):
                source = indices[panel, draw, time_index]
                location_sum += location[panel, coordinate, source]
                scale_sum += scale[panel, coordinate, source]
                if GRID_START - 1 <= time_index <= GRID_STOP - 1:
                    location_value = abs(location_sum) * location_inverse[time_index]
                    scale_value = abs(scale_sum) * scale_inverse[time_index]
                    best_location = max(best_location, location_value)
                    best_scale = max(best_scale, scale_value)
            location_maximum[panel, draw, coordinate] = best_location
            scale_maximum[panel, draw, coordinate] = best_scale
    return location_maximum, scale_maximum


def _identity_indices(count: int) -> np.ndarray:
    return np.broadcast_to(np.arange(N, dtype=np.int16), (count, 1, N)).copy()


def _permutation_indices(rng: np.random.Generator, method: str, panels: int, draws: int) -> np.ndarray:
    if method == "row":
        base = np.broadcast_to(np.arange(N, dtype=np.int16), (panels, draws, N))
        return np.ascontiguousarray(rng.permuted(base, axis=2))
    if method == "block10":
        base = np.broadcast_to(np.arange(12, dtype=np.int16), (panels, draws, 12))
        block_order = rng.permuted(base, axis=2)
        within = np.arange(10, dtype=np.int16)
        return np.ascontiguousarray(
            (block_order[:, :, :, None] * 10 + within[None, None, None, :]).reshape(panels, draws, N)
        )
    raise ValueError(f"unknown permutation method: {method}")


def _observed_channels(ranks: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    location, scale = _contributions(ranks)
    location_score, scale_score = _score_indices(
        location,
        scale,
        _identity_indices(len(ranks)),
        LOCATION_INVERSE,
        SCALE_INVERSE,
    )
    location_score = location_score[:, 0, :]
    scale_score = scale_score[:, 0, :]
    return location_score, scale_score, np.maximum(location_score, scale_score)


def _permutation_maxima(
    ranks: np.ndarray,
    method: str,
    rng: np.random.Generator,
    deadline_started: float | None = None,
) -> np.ndarray:
    location, scale = _contributions(ranks)
    maxima = np.empty((len(ranks), PERMUTATIONS), dtype=np.float64)
    for start in range(0, len(ranks), PERMUTATION_PANEL_CHUNK):
        end = min(start + PERMUTATION_PANEL_CHUNK, len(ranks))
        indices = _permutation_indices(rng, method, end - start, PERMUTATIONS)
        location_score, scale_score = _score_indices(
            location[start:end],
            scale[start:end],
            indices,
            LOCATION_INVERSE,
            SCALE_INVERSE,
        )
        maxima[start:end] = np.max(np.maximum(location_score, scale_score), axis=2)
        if deadline_started is not None and time.perf_counter() - deadline_started > DEADLINE_SECONDS:
            raise TimeoutError("E141 exceeded the registered 180 second deadline")
    return maxima


def _reference_channels(ranks: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Independent E140 floating implementation, development checks only."""
    ranks_float = ranks.astype(np.float64)
    centered = ranks_float - (N + 1) / 2.0
    split = np.arange(GRID_START, GRID_STOP + 1, dtype=np.float64).reshape(1, -1, 1)
    location_sum = np.cumsum(centered, axis=1)[:, GRID_START - 1 : GRID_STOP, :]
    location_variance = split * (N - split) * (N + 1) / 12.0
    location_maximum = np.max(np.abs(location_sum) / np.sqrt(location_variance), axis=1)
    squared = centered**2
    squared_variance = np.var(squared, axis=1)
    scale_centered = squared - np.mean(squared, axis=1, keepdims=True)
    scale_sum = np.cumsum(scale_centered, axis=1)[:, GRID_START - 1 : GRID_STOP, :]
    scale_variance = split * (N - split) / float(N) * np.expand_dims(squared_variance, axis=1)
    scale_maximum = np.max(np.abs(scale_sum) / np.sqrt(scale_variance), axis=1)
    return location_maximum, scale_maximum


def _fresh_panel_pvalues(bank_m: np.ndarray, observed_m: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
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


def _permutation_pvalues(maxima: np.ndarray, observed_m: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    adjusted = (1.0 + np.sum(maxima[:, :, None] >= observed_m[:, None, :], axis=1)) / (maxima.shape[1] + 1.0)
    fleet = (1.0 + np.sum(maxima >= np.max(observed_m, axis=1)[:, None], axis=1)) / (maxima.shape[1] + 1.0)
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
            "full_e_v_fixed_bank": float(np.mean(full_v)),
            "full_any_count": int(np.sum(full_v > 0)),
            "mixed_total_false": int(np.sum(mixed_v)),
            "mixed_e_v_fixed_bank": float(np.mean(mixed_v)),
            "mixed_any_count": int(np.sum(mixed_v > 0)),
            "altered_coordinate_power": float(np.mean(altered)),
        }

    bank_working = methods["bank"]["working"]
    full_joint_upper = _upper_cp(int(bank_working["full_fwer_count"]), AUDIT_SIZE, 0.975)
    mixed_joint_upper = _upper_cp(int(bank_working["mixed_fwer_count"]), AUDIT_SIZE, 0.975)
    invariants = {
        "healthy_m_pair_equal": bool(
            np.array_equal(raw["audit_m_full"][:, K_CHANGED:], raw["audit_m_mixed"][:, K_CHANGED:])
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
        "permutation_ties": {
            f"{method}_{scenario}": int(
                np.sum(
                    raw[f"{method}_permutation_maxima_{scenario}"]
                    == np.max(raw[f"audit_m_{scenario}"], axis=1)[:, None]
                )
            )
            for method in ("row", "block10")
            for scenario in ("full", "mixed")
        },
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
        "rng": "numpy PCG64 via default_rng/SeedSequence",
        "seed_recipe": {
            "development": [ROOT_SEED, 0, "subbranch"],
            "bank": [ROOT_SEED, 1],
            "audit": [ROOT_SEED, 2],
            "row_full": [ROOT_SEED, 3],
            "row_mixed": [ROOT_SEED, 4],
            "block10_full": [ROOT_SEED, 5],
            "block10_mixed": [ROOT_SEED, 6],
        },
        "n": N,
        "d": D,
        "k_changed": K_CHANGED,
        "split": SPLIT,
        "grid_start": GRID_START,
        "grid_stop": GRID_STOP,
        "phi": PHI,
        "rho": RHO,
        "shift": SHIFT,
        "bank_size": BANK_SIZE,
        "audit_size": AUDIT_SIZE,
        "permutations": PERMUTATIONS,
        "working_alpha": WORKING_ALPHA,
        "nominal_alpha": NOMINAL_ALPHA,
        "deadline_seconds": DEADLINE_SECONDS,
        "forecast_limit_seconds": FORECAST_LIMIT_SECONDS,
        "score": "integer-centered ARM Wilcoxon/Mood, max over splits and channels",
        "ties": "upper-tail comparisons use >= without epsilon",
    }


def _protocol() -> dict[str, object]:
    return {
        "schema_version": 1,
        "experiment": "E141-arm-path-audit",
        "parameters": _registered_parameters(),
        "primary_gate": {
            "working_alpha": WORKING_ALPHA,
            "two_cells": ["global maxT FWER", "mixed healthy-coordinate maxT FWER"],
            "cell_cp_one_sided_confidence": 0.975,
            "joint_confidence_by_union_bound": 0.95,
            "upper_limit": NOMINAL_ALPHA,
            "nonzero_full_false_required": True,
            "nonzero_altered_detection_required": True,
        },
        "interpretation": {
            "primary": "fixed-bank conditional maxT FWER audit",
            "marginal_theory": "whole-panel exchangeability over random bank and new panel",
            "bonferroni": "E[V] theory marginal over random bank; fixed-bank E[V] descriptive",
            "scope": "offline known Gaussian AR(1) DGP only",
        },
    }


def _development_checks() -> dict[str, object]:
    compile_started = time.perf_counter()
    warm_rng = np.random.default_rng(np.random.SeedSequence([ROOT_SEED, 0, 0]))
    warm_ranks = _rank_columns(_generate_panels(1, warm_rng))
    warm_location, warm_scale = _contributions(warm_ranks)
    _score_indices(
        warm_location,
        warm_scale,
        _identity_indices(1),
        LOCATION_INVERSE,
        SCALE_INVERSE,
    )
    compile_seconds = time.perf_counter() - compile_started

    parity_rng = np.random.default_rng(np.random.SeedSequence([ROOT_SEED, 0, 1]))
    parity_ranks = _rank_columns(_generate_panels(6, parity_rng))
    optimized_location, optimized_scale, _ = _observed_channels(parity_ranks)
    reference_location, reference_scale = _reference_channels(parity_ranks)
    parity = {
        "observed_location_max_abs": float(np.max(np.abs(optimized_location - reference_location))),
        "observed_scale_max_abs": float(np.max(np.abs(optimized_scale - reference_scale))),
    }
    if parity["observed_location_max_abs"] > 5e-14 or parity["observed_scale_max_abs"] > 5e-14:
        raise AssertionError(f"observed E140 parity failed: {parity}")

    for method, subbranch in (("row", 2), ("block10", 3)):
        rng = np.random.default_rng(np.random.SeedSequence([ROOT_SEED, 0, subbranch]))
        indices = _permutation_indices(rng, method, len(parity_ranks), 23)
        location, scale = _contributions(parity_ranks)
        optimized_l, optimized_s = _score_indices(location, scale, indices, LOCATION_INVERSE, SCALE_INVERSE)
        reference_l = np.empty_like(optimized_l)
        reference_s = np.empty_like(optimized_s)
        for panel in range(len(parity_ranks)):
            permuted = parity_ranks[panel][indices[panel]]
            ref_l, ref_s = _reference_channels(permuted)
            reference_l[panel] = ref_l
            reference_s[panel] = ref_s
        parity[f"{method}_location_max_abs"] = float(np.max(np.abs(optimized_l - reference_l)))
        parity[f"{method}_scale_max_abs"] = float(np.max(np.abs(optimized_s - reference_s)))
        if parity[f"{method}_location_max_abs"] > 5e-14:
            raise AssertionError(f"{method} location E140 parity failed")
        if parity[f"{method}_scale_max_abs"] > 5e-14:
            raise AssertionError(f"{method} scale E140 parity failed")

    crafted = np.empty((4, N, D), dtype=np.int16)
    base = np.arange(1, N + 1, dtype=np.int16)
    for panel, shift in enumerate((0, 0, 17, 61)):
        for coordinate in range(D):
            crafted[panel, :, coordinate] = np.roll(base, shift + coordinate)
    crafted_location, crafted_scale, crafted_m = _observed_channels(crafted)
    if not np.array_equal(crafted_m[0], crafted_m[1]):
        raise AssertionError("crafted equal-score tie was not exact")
    tiny_bank = np.vstack((crafted_m[0], crafted_m[0], crafted_m[2], crafted_m[3]))
    raw_p, adjusted_p, fleet_p = _fresh_panel_pvalues(tiny_bank, crafted_m[:2])
    manual_raw = np.empty_like(raw_p)
    for panel in range(2):
        for coordinate in range(D):
            manual_raw[panel, coordinate] = (1 + np.sum(tiny_bank[:, coordinate] >= crafted_m[panel, coordinate])) / 5.0
    if not np.array_equal(raw_p, manual_raw):
        raise AssertionError("crafted >= tie counts failed")
    if not np.array_equal(np.min(adjusted_p, axis=1), fleet_p):
        raise AssertionError("crafted maxT/fleet identity failed")
    if LOCATION_INVERSE[GRID_START - 1] != LOCATION_INVERSE[GRID_STOP - 1]:
        raise AssertionError("location split 10/110 symmetry failed")
    if SCALE_INVERSE[GRID_START - 1] != SCALE_INVERSE[GRID_STOP - 1]:
        raise AssertionError("scale split 10/110 symmetry failed")

    benchmark_started = time.perf_counter()
    bank_started = time.perf_counter()
    bank_rng = np.random.default_rng(np.random.SeedSequence([ROOT_SEED, 0, 10]))
    bank_ranks = _rank_columns(_generate_panels(DEV_BANK_PANELS, bank_rng))
    _observed_channels(bank_ranks)
    bank_seconds = time.perf_counter() - bank_started

    audit_started = time.perf_counter()
    audit_rng = np.random.default_rng(np.random.SeedSequence([ROOT_SEED, 0, 11]))
    full = _generate_panels(DEV_AUDIT_PANELS, audit_rng)
    mixed = full.copy()
    mixed[:, SPLIT:, :K_CHANGED] += SHIFT
    branch_seconds: dict[str, float] = {}
    for scenario, values, scenario_code in (("full", full, 0), ("mixed", mixed, 1)):
        ranks = _rank_columns(values)
        _observed_channels(ranks)
        for method, method_code in (("row", 0), ("block10", 1)):
            branch_started = time.perf_counter()
            rng = np.random.default_rng(np.random.SeedSequence([ROOT_SEED, 0, 20 + 2 * scenario_code + method_code]))
            _permutation_maxima(ranks, method, rng)
            branch_seconds[f"{method}_{scenario}"] = time.perf_counter() - branch_started
    audit_seconds = time.perf_counter() - audit_started
    benchmark_seconds = time.perf_counter() - benchmark_started
    linear_forecast = (
        bank_seconds * BANK_SIZE / DEV_BANK_PANELS + audit_seconds * AUDIT_SIZE / DEV_AUDIT_PANELS + compile_seconds
    )
    conservative_forecast = 1.25 * linear_forecast + 5.0
    result = {
        "schema_version": 1,
        "status": "pass" if conservative_forecast <= FORECAST_LIMIT_SECONDS else "stop",
        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": __import__("scipy").__version__,
            "numba": numba.__version__,
            "platform": platform.platform(),
        },
        "jit": {"cache": False, "fastmath": False, "parallel": True},
        "parity": parity,
        "crafted": {
            "exact_equal_score_tie": True,
            "upper_tail_operator": ">=",
            "epsilon": False,
            "location_split_10_110_inverse": float(LOCATION_INVERSE[9]),
            "scale_split_10_110_inverse": float(SCALE_INVERSE[9]),
            "working_fleet_max_exceedances": 159,
            "nominal_fleet_max_exceedances": 199,
            "working_bonferroni_max_exceedances": 7,
            "nominal_bonferroni_max_exceedances": 9,
            "crafted_location_digest": _array_sha256(crafted_location),
            "crafted_scale_digest": _array_sha256(crafted_scale),
        },
        "benchmark": {
            "dev_bank_panels": DEV_BANK_PANELS,
            "dev_audit_panels": DEV_AUDIT_PANELS,
            "permutations": PERMUTATIONS,
            "includes_rng_and_four_permutation_branches": True,
            "compile_seconds": compile_seconds,
            "bank_seconds": bank_seconds,
            "audit_seconds": audit_seconds,
            "branch_seconds": branch_seconds,
            "benchmark_seconds": benchmark_seconds,
            "linear_full_forecast_seconds": linear_forecast,
            "safety_multiplier": 1.25,
            "fixed_overhead_seconds": 5.0,
            "conservative_full_forecast_seconds": conservative_forecast,
            "required_max_seconds": FORECAST_LIMIT_SECONDS,
        },
    }
    return result


def prepare() -> None:
    if RAW_PATH.exists() or SUMMARY_PATH.exists() or FAILURE_PATH.exists() or PREREG_PATH.exists():
        raise FileExistsError("E141 preparation or full-run artifacts already exist")
    RESULTS.mkdir(parents=True, exist_ok=True)
    development = _development_checks()
    _write_json_exclusive(DEVELOPMENT_PATH, development)
    if development["status"] != "pass":
        print(json.dumps(development, ensure_ascii=False, indent=2, sort_keys=True))
        raise RuntimeError("development forecast exceeds 120 seconds; audit remains unopened")
    preregistration = {
        "schema_version": 1,
        "created_before_audit": True,
        "protocol": _protocol(),
        "protocol_sha256": _canonical_json_sha256(_protocol()),
        "replay_sha256": _file_sha256(Path(__file__)),
        "development_sha256": _file_sha256(DEVELOPMENT_PATH),
    }
    _write_json_exclusive(PREREG_PATH, preregistration)
    print(json.dumps(preregistration, ensure_ascii=False, indent=2, sort_keys=True))


def _validate_preregistration() -> dict[str, object]:
    preregistration = json.loads(PREREG_PATH.read_text(encoding="utf-8"))
    if preregistration["protocol"] != _protocol():
        raise AssertionError("preregistered protocol does not match code constants")
    if preregistration["protocol_sha256"] != _canonical_json_sha256(_protocol()):
        raise AssertionError("preregistered protocol hash mismatch")
    if preregistration["replay_sha256"] != _file_sha256(Path(__file__)):
        raise AssertionError("replay.py changed after preregistration")
    if preregistration["development_sha256"] != _file_sha256(DEVELOPMENT_PATH):
        raise AssertionError("development record changed after preregistration")
    development = json.loads(DEVELOPMENT_PATH.read_text(encoding="utf-8"))
    if development["status"] != "pass":
        raise AssertionError("development performance gate did not pass")
    if development["benchmark"]["conservative_full_forecast_seconds"] > FORECAST_LIMIT_SECONDS:
        raise AssertionError("development forecast exceeds registered audit-opening limit")
    return preregistration


def _record_failure(exception: Exception, elapsed: float) -> None:
    if FAILURE_PATH.exists() or RAW_PATH.exists() or SUMMARY_PATH.exists():
        return
    RESULTS.mkdir(parents=True, exist_ok=True)
    failure = {
        "schema_version": 1,
        "status": "timeout" if isinstance(exception, TimeoutError) else "failed",
        "full_run_attempts": 1,
        "exception": f"{type(exception).__name__}: {exception}",
        "elapsed_seconds": elapsed,
        "raw_written": False,
        "scientific_gate": "not_evaluated",
        "parameters": _registered_parameters(),
        "preregistration_sha256": _file_sha256(PREREG_PATH),
    }
    _write_json_exclusive(FAILURE_PATH, failure)


def run_full() -> None:
    if RAW_PATH.exists() or SUMMARY_PATH.exists() or FAILURE_PATH.exists():
        raise FileExistsError("full-run artifacts already exist; refusing to overwrite")
    preregistration = _validate_preregistration()
    started = time.perf_counter()
    timings: dict[str, float] = {}

    bank_started = time.perf_counter()
    bank_rng = np.random.default_rng(np.random.SeedSequence([ROOT_SEED, 1]))
    bank_panels = _generate_panels(BANK_SIZE, bank_rng)
    bank_data_sha256 = _array_sha256(bank_panels)
    bank_ranks = _rank_columns(bank_panels)
    del bank_panels
    bank_location, bank_scale, bank_m = _observed_channels(bank_ranks)
    del bank_ranks
    timings["bank_seconds"] = time.perf_counter() - bank_started

    audit_started = time.perf_counter()
    audit_rng = np.random.default_rng(np.random.SeedSequence([ROOT_SEED, 2]))
    full = _generate_panels(AUDIT_SIZE, audit_rng)
    mixed = full.copy()
    mixed[:, SPLIT:, :K_CHANGED] += SHIFT
    if not np.array_equal(full[:, :, K_CHANGED:], mixed[:, :, K_CHANGED:]):
        raise AssertionError("healthy paths are not bitwise paired")
    audit_full_data_sha256 = _array_sha256(full)
    audit_mixed_data_sha256 = _array_sha256(mixed)
    full_ranks = _rank_columns(full)
    mixed_ranks = _rank_columns(mixed)
    del full, mixed
    timings["audit_generation_ranking_seconds"] = time.perf_counter() - audit_started

    raw: dict[str, np.ndarray] = {
        "bank_location": bank_location,
        "bank_scale": bank_scale,
        "bank_m": bank_m,
    }
    for scenario, ranks, row_branch, block_branch in (
        ("full", full_ranks, 3, 5),
        ("mixed", mixed_ranks, 4, 6),
    ):
        scenario_started = time.perf_counter()
        location_score, scale_score, observed_m = _observed_channels(ranks)
        raw[f"audit_location_{scenario}"] = location_score
        raw[f"audit_scale_{scenario}"] = scale_score
        raw[f"audit_m_{scenario}"] = observed_m
        for method, branch in (("row", row_branch), ("block10", block_branch)):
            branch_started = time.perf_counter()
            rng = np.random.default_rng(np.random.SeedSequence([ROOT_SEED, branch]))
            maxima = _permutation_maxima(ranks, method, rng, started)
            raw[f"{method}_permutation_maxima_{scenario}"] = maxima
            adjusted, fleet = _permutation_pvalues(maxima, observed_m)
            raw[f"{method}_adjusted_{scenario}"] = adjusted
            raw[f"{method}_fleet_{scenario}"] = fleet
            timings[f"{method}_{scenario}_seconds"] = time.perf_counter() - branch_started
        timings[f"scenario_{scenario}_seconds"] = time.perf_counter() - scenario_started
    del full_ranks, mixed_ranks

    for scenario in ("full", "mixed"):
        raw_values, adjusted, fleet = _fresh_panel_pvalues(bank_m, raw[f"audit_m_{scenario}"])
        raw[f"bank_raw_{scenario}"] = raw_values
        raw[f"bank_adjusted_{scenario}"] = adjusted
        raw[f"bank_fleet_{scenario}"] = fleet
    if time.perf_counter() - started > DEADLINE_SECONDS:
        raise TimeoutError("E141 exceeded the registered 180 second deadline")

    results = _build_results(raw)
    RESULTS.mkdir(parents=True, exist_ok=True)
    raw_temporary = RESULTS / "raw.pending.npz"
    summary_temporary = RESULTS / "summary.pending.json"
    try:
        with raw_temporary.open("xb") as stream:
            np.savez(stream, **raw)
        elapsed = time.perf_counter() - started
        if elapsed > DEADLINE_SECONDS:
            raise TimeoutError("E141 exceeded the registered 180 second deadline")
        summary = {
            "schema_version": 1,
            "elapsed_seconds": elapsed,
            "timings": timings,
            "versions": {
                "python": platform.python_version(),
                "numpy": np.__version__,
                "scipy": __import__("scipy").__version__,
                "numba": numba.__version__,
                "platform": platform.platform(),
            },
            "parameters": _registered_parameters(),
            "preregistration": {
                "file_sha256": _file_sha256(PREREG_PATH),
                "protocol_sha256": preregistration["protocol_sha256"],
                "replay_sha256": preregistration["replay_sha256"],
                "development_sha256": preregistration["development_sha256"],
            },
            "hashes": {
                "raw_sha256": _file_sha256(raw_temporary),
                "bank_data_sha256": bank_data_sha256,
                "audit_full_data_sha256": audit_full_data_sha256,
                "audit_mixed_data_sha256": audit_mixed_data_sha256,
                **{name: _array_sha256(values) for name, values in raw.items()},
            },
            "results": results,
        }
        with summary_temporary.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(summary, stream, ensure_ascii=False, indent=2, sort_keys=True)
            stream.write("\n")
        if time.perf_counter() - started > DEADLINE_SECONDS:
            raise TimeoutError("E141 exceeded the registered 180 second deadline")
        raw_temporary.replace(RAW_PATH)
        summary_temporary.replace(SUMMARY_PATH)
    finally:
        if raw_temporary.exists():
            raw_temporary.unlink()
        if summary_temporary.exists():
            summary_temporary.unlink()
    print(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True))


def verify() -> None:
    _validate_preregistration()
    if FAILURE_PATH.exists():
        failure = json.loads(FAILURE_PATH.read_text(encoding="utf-8"))
        if RAW_PATH.exists() or SUMMARY_PATH.exists():
            raise AssertionError("failure receipt must not coexist with result artifacts")
        if failure["parameters"] != _registered_parameters():
            raise AssertionError("failure parameters do not match preregistration")
        if failure["raw_written"] or failure["scientific_gate"] != "not_evaluated":
            raise AssertionError("invalid failure receipt")
        print("VERIFY OK: preregistered failure receipt; no scientific artifacts exist")
        return
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    if summary["parameters"] != _registered_parameters():
        raise AssertionError("summary parameters do not match preregistration")
    if summary["hashes"]["raw_sha256"] != _file_sha256(RAW_PATH):
        raise AssertionError("raw.npz SHA-256 mismatch")
    with np.load(RAW_PATH, allow_pickle=False) as archive:
        raw = {name: archive[name] for name in archive.files}
    for name, values in raw.items():
        if summary["hashes"][name] != _array_sha256(values):
            raise AssertionError(f"array hash mismatch: {name}")
        if not np.isfinite(values).all():
            raise AssertionError(f"non-finite values: {name}")
    if raw["bank_m"].shape != (BANK_SIZE, D):
        raise AssertionError("unexpected bank shape")
    if raw["audit_m_full"].shape != (AUDIT_SIZE, D):
        raise AssertionError("unexpected audit shape")
    for scenario in ("full", "mixed"):
        fresh = _fresh_panel_pvalues(raw["bank_m"], raw[f"audit_m_{scenario}"])
        for kind, expected in zip(("raw", "adjusted", "fleet"), fresh):
            if not np.array_equal(raw[f"bank_{kind}_{scenario}"], expected):
                raise AssertionError(f"bank {kind} mismatch: {scenario}")
        for method in ("row", "block10"):
            expected = _permutation_pvalues(raw[f"{method}_permutation_maxima_{scenario}"], raw[f"audit_m_{scenario}"])
            if not np.array_equal(raw[f"{method}_adjusted_{scenario}"], expected[0]):
                raise AssertionError(f"{method} adjusted mismatch: {scenario}")
            if not np.array_equal(raw[f"{method}_fleet_{scenario}"], expected[1]):
                raise AssertionError(f"{method} fleet mismatch: {scenario}")
        for method in ("bank", "row", "block10"):
            if not np.array_equal(
                np.min(raw[f"{method}_adjusted_{scenario}"], axis=1),
                raw[f"{method}_fleet_{scenario}"],
            ):
                raise AssertionError(f"fleet/maxT identity failed: {method}/{scenario}")
    if _build_results(raw) != summary["results"]:
        raise AssertionError("summary metrics/gates do not reconstruct from raw")
    print("VERIFY OK: preregistration, hashes, ties, p-values, counters, metrics and gates match")


def main() -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--prepare", action="store_true")
    mode.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.prepare:
        prepare()
    elif args.verify:
        verify()
    else:
        started = time.perf_counter()
        try:
            run_full()
        except Exception as exception:
            _record_failure(exception, time.perf_counter() - started)
            raise


if __name__ == "__main__":
    main()
