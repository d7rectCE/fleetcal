"""Bounded CHASM sanity/stress and ARM S3 Gaussian replication for E138."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
RAW_PATH = RESULTS / "raw.npz"
SUMMARY_PATH = RESULTS / "summary.json"

CHASM_ROOT_SEED = 13801
CHASM_REPS = 200
CHASM_RESAMPLES = 199
CHASM_CONFIDENCE = 0.95
ARM_REPS = 200
ARM_N = 120
ARM_D = 20
ARM_K = 3
ARM_ALPHA = 0.10
ARM_B_REF = 999
ARM_B_WY = 499
ARM_EXPECTED_F1 = 0.986607142857143
ARM_EXPECTED_POWER = 1.0
DEADLINE_SECONDS = 180.0


def _chasm_l_location_score(first: np.ndarray, second: np.ndarray) -> float:
    """Official CHASM L-location score; L1 equals the arithmetic mean."""
    range_first = np.ptp(first, axis=0)
    range_second = np.ptp(second, axis=0)
    mean_first = np.mean(first, axis=0) / range_first
    mean_second = np.mean(second, axis=0) / range_second
    difference = np.abs(mean_first - mean_second)
    return float(np.min(-np.log(difference + np.finfo(float).eps)))


def _chasm_decision(
    segment1: np.ndarray,
    segment2: np.ndarray,
    rng: np.random.Generator,
    n_resamples: int,
) -> tuple[bool, float, float]:
    midpoint = len(segment1) // 2
    first = segment1[:midpoint]
    second = segment1[midpoint:]
    boot = np.empty(n_resamples, dtype=np.float64)
    for index in range(n_resamples):
        sample_first = first[rng.integers(0, len(first), len(first))]
        sample_second = second[rng.integers(0, len(second), len(second))]
        boot[index] = _chasm_l_location_score(sample_first, sample_second)
    lower = float(np.quantile(boot, 1.0 - CHASM_CONFIDENCE))
    observed = _chasm_l_location_score(segment1, segment2)
    return observed < lower, lower, observed


def _stationary_ar1(rng: np.random.Generator, length: int, dimension: int, phi: float) -> np.ndarray:
    values = np.empty((length, dimension), dtype=np.float64)
    values[0] = rng.standard_normal(dimension)
    innovation_scale = np.sqrt(1.0 - phi**2)
    for index in range(1, length):
        values[index] = phi * values[index - 1] + innovation_scale * rng.standard_normal(dimension)
    return values


def run_chasm(reps: int, n_resamples: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    scenarios = np.random.SeedSequence(CHASM_ROOT_SEED).spawn(3)
    decisions = np.zeros((3, reps), dtype=np.uint8)
    lower_bounds = np.empty((3, reps), dtype=np.float64)
    observed = np.empty((3, reps), dtype=np.float64)
    for scenario_index, sequence in enumerate(scenarios):
        rng = np.random.default_rng(sequence)
        for rep in range(reps):
            if scenario_index == 2:
                segment1 = _stationary_ar1(rng, 100, 2, 0.8)
                segment2 = _stationary_ar1(rng, 100, 2, 0.8)
            else:
                segment1 = rng.standard_normal((100, 2))
                segment2 = rng.standard_normal((100, 2))
                if scenario_index == 1:
                    segment2 += 1.0
            decision, lower, stat = _chasm_decision(segment1, segment2, rng, n_resamples)
            decisions[scenario_index, rep] = decision
            lower_bounds[scenario_index, rep] = lower
            observed[scenario_index, rep] = stat
    return decisions, lower_bounds, observed


def _rank_columns(values: np.ndarray) -> np.ndarray:
    order = np.argsort(values, axis=0)
    ranks = np.empty_like(order, dtype=np.float64)
    sequence = np.arange(1, values.shape[0] + 1)
    for column in range(values.shape[1]):
        ranks[order[:, column], column] = sequence
    return ranks


def _arm_m_from_ranks(ranks: np.ndarray, grid: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    n = ranks.shape[0]
    centered = ranks - (n + 1) / 2.0
    squared = centered**2
    location_sum = np.cumsum(centered, axis=0)[grid - 1]
    scale_sum = np.cumsum(squared - squared.mean(axis=0, keepdims=True), axis=0)[grid - 1]
    scale_variance = squared.var(axis=0)
    split = grid.astype(float)[:, None]
    variance_location = split * (n - split) * (n + 1) / 12.0
    variance_scale = split * (n - split) / float(n) * scale_variance[None, :]
    z_location = np.abs(location_sum) / np.sqrt(variance_location)
    z_scale = np.abs(scale_sum) / np.sqrt(np.maximum(variance_scale, 1e-12))
    maximum_location = z_location.max(axis=0)
    maximum_scale = z_scale.max(axis=0)
    return (
        np.maximum(maximum_location, maximum_scale),
        maximum_location,
        maximum_scale,
    )


def _arm_reference(grid: np.ndarray) -> np.ndarray:
    rng = np.random.default_rng(333)
    ranks = np.empty((ARM_N, ARM_B_REF), dtype=np.float64)
    sequence = np.arange(1, ARM_N + 1)
    for index in range(ARM_B_REF):
        ranks[:, index] = rng.permutation(sequence)
    reference, _, _ = _arm_m_from_ranks(ranks, grid)
    return np.sort(reference)


def run_arm(reps: int, b_wy: int, started: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    grid = np.arange(10, ARM_N - 10 + 1)
    _arm_reference(grid)  # Mirrors construction of the official ARM object.
    rejections = np.zeros((reps, ARM_D), dtype=np.uint8)
    f1 = np.empty(reps, dtype=np.float64)
    power = np.empty(reps, dtype=np.float64)
    truth = set(range(ARM_K))
    for rep in range(reps):
        if time.perf_counter() - started > DEADLINE_SECONDS:
            raise TimeoutError("E138 exceeded the registered 180 second deadline")
        data_rng = np.random.default_rng(6000 + rep)
        values = data_rng.standard_normal((ARM_N, ARM_D))
        values[60:, :ARM_K] += 1.8
        ranks = _rank_columns(values)
        observed, _, _ = _arm_m_from_ranks(ranks, grid)
        permutation_rng = np.random.default_rng(rep)
        max_distribution = np.empty(b_wy, dtype=np.float64)
        for draw in range(b_wy):
            permutation = permutation_rng.permutation(ARM_N)
            permuted, _, _ = _arm_m_from_ranks(ranks[permutation], grid)
            max_distribution[draw] = permuted.max()
        max_distribution.sort()
        positions = np.searchsorted(max_distribution, observed, side="left")
        adjusted = (1.0 + (b_wy - positions)) / (b_wy + 1.0)
        rejected = np.flatnonzero(adjusted <= ARM_ALPHA)
        rejections[rep, rejected] = 1
        selected = set(rejected.tolist())
        true_positives = len(selected & truth)
        precision = true_positives / max(len(selected), 1)
        recall = true_positives / ARM_K
        f1[rep] = 0.0 if precision + recall == 0.0 else 2.0 * precision * recall / (precision + recall)
        power[rep] = recall
    return rejections, f1, power


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _results_from_arrays(chasm_decisions: np.ndarray, arm_f1: np.ndarray, arm_power: np.ndarray) -> dict[str, object]:
    chasm_rates = chasm_decisions.mean(axis=1)
    chasm_gate = bool(chasm_rates[0] <= 0.10 and chasm_rates[1] - chasm_rates[0] >= 0.50)
    observed_f1 = float(arm_f1.mean())
    observed_power = float(arm_power.mean())
    arm_gate = bool(
        len(arm_f1) == ARM_REPS
        and abs(observed_f1 - ARM_EXPECTED_F1) <= 1e-12
        and abs(observed_power - ARM_EXPECTED_POWER) <= 1e-12
    )
    return {
        "chasm": {
            "iid_null_rate": float(chasm_rates[0]),
            "iid_alternative_rate": float(chasm_rates[1]),
            "serial_ar1_null_rate": float(chasm_rates[2]),
            "alternative_minus_iid_null": float(chasm_rates[1] - chasm_rates[0]),
            "sanity_gate": chasm_gate,
            "exact_author_replication": False,
            "r0_blocker": "paper tables omit seeds and official small config has no archived result",
        },
        "arm": {
            "arm_f1": observed_f1,
            "arm_power": observed_power,
            "reps": len(arm_f1),
            "expected_arm_f1": ARM_EXPECTED_F1,
            "expected_arm_power": ARM_EXPECTED_POWER,
            "replication_gate": arm_gate,
        },
    }


def run_full() -> None:
    if RAW_PATH.exists() or SUMMARY_PATH.exists():
        raise FileExistsError("full-run artifacts already exist; refusing to overwrite")
    started = time.perf_counter()
    chasm_decisions, chasm_lower, chasm_observed = run_chasm(CHASM_REPS, CHASM_RESAMPLES)
    arm_rejections, arm_f1, arm_power = run_arm(ARM_REPS, ARM_B_WY, started)
    elapsed = time.perf_counter() - started
    if elapsed > DEADLINE_SECONDS:
        raise TimeoutError("E138 exceeded the registered 180 second deadline")
    RESULTS.mkdir(parents=True, exist_ok=True)
    with RAW_PATH.open("xb") as stream:
        np.savez_compressed(
            stream,
            chasm_decisions=chasm_decisions,
            chasm_lower_bounds=chasm_lower,
            chasm_observed=chasm_observed,
            arm_rejections=arm_rejections,
            arm_f1=arm_f1,
            arm_power=arm_power,
        )
    results = _results_from_arrays(chasm_decisions, arm_f1, arm_power)
    summary = {
        "schema_version": 1,
        "elapsed_seconds": elapsed,
        "python": platform.python_version(),
        "numpy": np.__version__,
        "platform": platform.platform(),
        "raw_sha256": _sha256(RAW_PATH),
        "parameters": {
            "chasm_root_seed": CHASM_ROOT_SEED,
            "chasm_reps": CHASM_REPS,
            "chasm_resamples": CHASM_RESAMPLES,
            "chasm_confidence": CHASM_CONFIDENCE,
            "arm_reps": ARM_REPS,
            "arm_n": ARM_N,
            "arm_d": ARM_D,
            "arm_k": ARM_K,
            "arm_alpha": ARM_ALPHA,
            "arm_b_ref": ARM_B_REF,
            "arm_b_wy": ARM_B_WY,
        },
        "results": results,
    }
    with SUMMARY_PATH.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(summary, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True))


def verify() -> None:
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    if summary["raw_sha256"] != _sha256(RAW_PATH):
        raise AssertionError("raw.npz SHA-256 mismatch")
    expected_parameters = {
        "chasm_root_seed": CHASM_ROOT_SEED,
        "chasm_reps": CHASM_REPS,
        "chasm_resamples": CHASM_RESAMPLES,
        "chasm_confidence": CHASM_CONFIDENCE,
        "arm_reps": ARM_REPS,
        "arm_n": ARM_N,
        "arm_d": ARM_D,
        "arm_k": ARM_K,
        "arm_alpha": ARM_ALPHA,
        "arm_b_ref": ARM_B_REF,
        "arm_b_wy": ARM_B_WY,
    }
    if summary["parameters"] != expected_parameters:
        raise AssertionError("summary parameters do not match registered constants")
    with np.load(RAW_PATH, allow_pickle=False) as raw:
        expected_names = {
            "chasm_decisions",
            "chasm_lower_bounds",
            "chasm_observed",
            "arm_rejections",
            "arm_f1",
            "arm_power",
        }
        if set(raw.files) != expected_names:
            raise AssertionError("unexpected raw.npz members")
        decisions = raw["chasm_decisions"]
        lower_bounds = raw["chasm_lower_bounds"]
        observed = raw["chasm_observed"]
        arm_f1 = raw["arm_f1"]
        arm_power = raw["arm_power"]
        if decisions.shape != (3, CHASM_REPS):
            raise AssertionError("unexpected CHASM decision shape")
        if lower_bounds.shape != decisions.shape or observed.shape != decisions.shape:
            raise AssertionError("unexpected CHASM statistic shapes")
        if not np.isfinite(lower_bounds).all() or not np.isfinite(observed).all():
            raise AssertionError("non-finite CHASM statistics")
        if not np.array_equal(decisions.astype(bool), observed < lower_bounds):
            raise AssertionError("CHASM decisions do not match saved statistics")
        recomputed = _results_from_arrays(decisions, arm_f1, arm_power)
        if recomputed != summary["results"]:
            raise AssertionError("summary metrics do not match raw arrays")
        rejection_matrix = raw["arm_rejections"]
        if rejection_matrix.shape != (ARM_REPS, ARM_D):
            raise AssertionError("unexpected ARM rejection shape")
        recomputed_power = rejection_matrix[:, :ARM_K].sum(axis=1) / ARM_K
        if not np.array_equal(recomputed_power, arm_power):
            raise AssertionError("ARM power does not match rejection matrix")
        selected = rejection_matrix.sum(axis=1)
        true_positives = rejection_matrix[:, :ARM_K].sum(axis=1)
        precision = true_positives / np.maximum(selected, 1)
        recall = true_positives / ARM_K
        recomputed_f1 = np.divide(
            2.0 * precision * recall,
            precision + recall,
            out=np.zeros_like(precision, dtype=np.float64),
            where=(precision + recall) != 0.0,
        )
        if not np.array_equal(recomputed_f1, arm_f1):
            raise AssertionError("ARM F1 does not match rejection matrix")
    print("VERIFY OK: raw hash, shapes, metrics and registered gates match")


def smoke() -> None:
    started = time.perf_counter()
    decisions, _, _ = run_chasm(2, 9)
    rejections, f1, power = run_arm(2, 9, started)
    if decisions.shape != (3, 2) or rejections.shape != (2, ARM_D):
        raise AssertionError("smoke shapes failed")
    if not np.isfinite(f1).all() or not np.isfinite(power).all():
        raise AssertionError("smoke produced non-finite ARM metrics")
    print("SMOKE OK: CHASM 3x2 decisions; ARM 2 panels")


def main() -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.smoke:
        smoke()
    elif args.verify:
        verify()
    else:
        run_full()


if __name__ == "__main__":
    main()
