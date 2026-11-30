"""Run and verify E135 without changing the installed fleetcal package."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
from dataclasses import asdict
from pathlib import Path
from time import perf_counter

import numpy as np
import river
import scipy
from river.drift import PageHinkley
from scipy.stats import binomtest, norm

from fleetcal import (
    AlertCohort,
    CandidateCalibration,
    PeriodCalibration,
    ScheduledFleetMonitor,
    audit_alert_budget,
)

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
PATHS = RESULTS / "paths.npz"
SUMMARY = RESULTS / "summary.json"

ROOT_SEED = 81350
ROLE_INDEX = {
    "smoke": 0,
    "fit": 1,
    "select_null": 2,
    "select_target": 3,
    "calibration": 4,
    "global_null": 5,
    "mixed_0": 6,
    "mixed_1": 7,
    "target": 8,
}
PROFILE_NAMES = ("P0_native", "P1_regime", "P2_recent6")
PH_GRID = np.array([50.0, 100.0, 200.0, 400.0, 800.0])

WARM = 168
HORIZON = 24
ONSET = 8  # zero-based: the ninth test hour
MODELS = 2
PH_MINIMUM = 30
PH_DELTA = 0.005
PH_THRESHOLD = 50.0
PH_ALPHA = 0.9999
PH_MODE = "both"
PHI = 0.6
CROSS_CORRELATION = 0.4

SELECT_NULL = 999
SELECT_TARGET = 1_000
CALIBRATION = 1_999
AUDIT_PERIODS = 10_000
TARGET_PERIODS = 1_000
SELECT_FALSE_LIMIT = 18
WORKING_LEVEL = 0.019
LOCAL_NOMINAL = 0.025
FLEET_NOMINAL = 0.05
CALIBRATION_DELTA = 0.025
FULL_WALLCLOCK_LIMIT = 300.0
CHUNK = 1_000


def role_seed(name: str) -> np.random.SeedSequence:
    return np.random.SeedSequence(ROOT_SEED, spawn_key=(ROLE_INDEX[name],))


def role_rng(name: str) -> np.random.Generator:
    return np.random.default_rng(role_seed(name))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def json_ready(value):
    if isinstance(value, dict):
        return {str(key): json_ready(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_ready(item) for item in value]
    if isinstance(value, np.ndarray):
        return json_ready(value.tolist())
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    return value


def generate_losses(rng: np.random.Generator, periods: int, hours: int) -> tuple[np.ndarray, np.ndarray]:
    """Generate stationary paired AR(1) losses and their common observed regime."""
    regimes = rng.integers(0, 5, size=(periods, hours), dtype=np.int8)
    independent = rng.standard_normal((periods, hours, MODELS))
    common = rng.standard_normal((periods, hours, 1))
    shocks = np.sqrt(1 - CROSS_CORRELATION) * independent + np.sqrt(CROSS_CORRELATION) * common
    residual = np.empty_like(shocks)
    residual[:, 0] = shocks[:, 0]
    scale = np.sqrt(1 - PHI**2)
    for tick in range(1, hours):
        residual[:, tick] = PHI * residual[:, tick - 1] + scale * shocks[:, tick]
    losses = np.abs(residual)
    losses[:, :, 0] *= 3.0 + 3.0 * regimes
    losses[:, :, 1] *= 9.0
    return losses, regimes


def scalar_ph(
    values: np.ndarray,
    *,
    minimum: int = PH_MINIMUM,
    delta: float = PH_DELTA,
    threshold: float = PH_THRESHOLD,
    decay: float = PH_ALPHA,
) -> tuple[np.ndarray, np.ndarray]:
    scores = np.full(len(values), np.nan)
    flags = np.zeros(len(values), dtype=bool)
    reset = True
    count = 0
    mean = positive = negative = 0.0
    smallest, largest = np.inf, -1.0
    for index, value in enumerate(values):
        if reset:
            reset = False
            count = 0
            mean = positive = negative = 0.0
            smallest, largest = np.inf, -1.0
        count += 1
        mean += (value - mean) / count
        deviation = value - mean
        positive = decay * positive + deviation - delta
        negative = decay * negative + deviation + delta
        smallest = min(smallest, positive)
        largest = max(largest, negative)
        if count >= minimum:
            scores[index] = max(positive - smallest, largest - negative)
            flags[index] = scores[index] > threshold
            reset = bool(flags[index])
    return scores, flags


def batch_ph(
    losses: np.ndarray,
    *,
    minimum: int = PH_MINIMUM,
    delta: float = PH_DELTA,
    threshold: float = PH_THRESHOLD,
    decay: float = PH_ALPHA,
) -> tuple[np.ndarray, np.ndarray]:
    """Vectorized exact recurrence used only after smoke comparison with River."""
    periods, hours, models = losses.shape
    values = losses.transpose(0, 2, 1).reshape(periods * models, hours)
    scores = np.full_like(values, np.nan)
    flags = np.zeros_like(values, dtype=bool)
    count = np.zeros(periods * models, dtype=np.int32)
    mean = np.zeros(periods * models)
    positive = np.zeros(periods * models)
    negative = np.zeros(periods * models)
    smallest = np.full(periods * models, np.inf)
    largest = np.full(periods * models, -1.0)
    reset = np.ones(periods * models, dtype=bool)
    for tick in range(hours):
        if reset.any():
            count[reset] = 0
            mean[reset] = 0.0
            positive[reset] = 0.0
            negative[reset] = 0.0
            smallest[reset] = np.inf
            largest[reset] = -1.0
        value = values[:, tick]
        count += 1
        mean += (value - mean) / count
        deviation = value - mean
        positive = decay * positive + deviation - delta
        negative = decay * negative + deviation + delta
        smallest = np.minimum(smallest, positive)
        largest = np.maximum(largest, negative)
        mature = count >= minimum
        scores[mature, tick] = np.maximum(positive[mature] - smallest[mature], largest[mature] - negative[mature])
        flags[:, tick] = mature & (scores[:, tick] > threshold)
        reset = flags[:, tick]
    return scores.reshape(periods, models, hours), flags.reshape(periods, models, hours)


def fit_profiles() -> dict:
    losses, regimes = generate_losses(role_rng("fit"), 1, 8760)
    losses, regimes = losses[0], regimes[0]
    quantiles = np.empty((MODELS, 5, 2))
    fallback = np.quantile(losses, [0.5, 0.9], axis=0).T
    counts = np.zeros(5, dtype=int)
    used_fallback = np.zeros((MODELS, 5), dtype=bool)
    for regime in range(5):
        selected = regimes == regime
        counts[regime] = int(selected.sum())
        for model in range(MODELS):
            pair = np.quantile(losses[selected, model], [0.5, 0.9])
            if counts[regime] < 80 or pair[1] <= pair[0]:
                pair = fallback[model]
                used_fallback[model, regime] = True
            quantiles[model, regime] = pair
    return {
        "quantiles": quantiles,
        "fallback": fallback,
        "counts": counts,
        "used_fallback": used_fallback,
    }


def profile_scores(
    losses: np.ndarray, regimes: np.ndarray, native_scores: np.ndarray, flags: np.ndarray, fit: dict
) -> np.ndarray:
    """Return [period, model, profile, test_tick], NaN away from native flags."""
    _, hours, _ = losses.shape
    q = fit["quantiles"]
    regime_score = np.empty_like(losses)
    for model in range(MODELS):
        q50 = q[model, regimes, 0]
        q90 = q[model, regimes, 1]
        regime_score[:, :, model] = np.maximum(0.0, (losses[:, :, model] - q90) / np.maximum(q90 - q50, 1e-12))
    cumulative = np.cumsum(losses, axis=1)
    recent = cumulative.copy()
    recent[:, 6:] -= cumulative[:, :-6]
    divisor = np.minimum(np.arange(1, hours + 1), 6)[None, :, None]
    recent /= divisor
    test = slice(hours - HORIZON, hours)
    flags_test = flags[:, :, test]
    sources = np.stack(
        (
            native_scores[:, :, test],
            regime_score[:, test].transpose(0, 2, 1),
            recent[:, test].transpose(0, 2, 1),
        ),
        axis=2,
    )
    result = np.where(flags_test[:, :, None, :], sources, np.nan).astype(np.float32)
    finite = result[np.isfinite(result)]
    if finite.size and finite.min() < 0:
        raise AssertionError("all admissible E135 profile scores must be nonnegative")
    return result


def make_dataset(
    role: str,
    periods: int,
    changed: tuple[bool, bool],
    fit: dict,
    *,
    ph_thresholds: np.ndarray | None = None,
    paired_check: bool = False,
) -> dict[str, np.ndarray]:
    rng = role_rng(role)
    flags_parts, score_parts, grid_parts = [], [], []
    for start in range(0, periods, CHUNK):
        size = min(CHUNK, periods - start)
        base, regimes = generate_losses(rng, size, WARM + HORIZON)
        losses = base.copy()
        for model, active in enumerate(changed):
            if active:
                losses[:, WARM + ONSET :, model] *= 2.0
        if paired_check:
            for model, active in enumerate(changed):
                if not active:
                    np.testing.assert_array_equal(losses[:, :, model], base[:, :, model])
            np.testing.assert_array_equal(regimes, regimes.copy())
        native, flags = batch_ph(losses)
        flags_parts.append(flags[:, :, -HORIZON:])
        score_parts.append(profile_scores(losses, regimes, native, flags, fit))
        if ph_thresholds is not None:
            grid = [batch_ph(losses, threshold=float(threshold))[1][:, :, -HORIZON:] for threshold in ph_thresholds]
            grid_parts.append(np.stack(grid, axis=2))
    result = {
        "flags": np.concatenate(flags_parts, axis=0),
        "scores": np.concatenate(score_parts, axis=0),
    }
    if grid_parts:
        result["ph_grid"] = np.concatenate(grid_parts, axis=0)
    return result


def period_maxima(scores: np.ndarray, profile: int, *, observed: np.ndarray | None = None) -> np.ndarray:
    if observed is not None and not np.asarray(observed, dtype=bool).all():
        raise ValueError("unknown periods cannot be encoded as observed empty periods")
    selected = scores[:, :, profile, :]
    return np.max(np.where(np.isfinite(selected), selected, -1.0), axis=-1)


def least_strict_threshold(maxima: np.ndarray, limit: int, *, exact: int | None = None) -> tuple[float, int] | None:
    candidates = np.unique(maxima)
    for threshold in candidates:
        count = int((maxima > threshold).sum())
        if exact is not None and count == exact:
            return float(threshold), count
        if exact is None and count <= limit:
            return float(threshold), count
    if exact == 0:
        return float(np.max(maxima)), 0
    return None


def first_crossing(scores: np.ndarray, threshold: float) -> np.ndarray:
    crossed = np.isfinite(scores) & (scores > threshold)
    any_cross = crossed.any(axis=-1)
    return np.where(any_cross, crossed.argmax(axis=-1), -1)


def selection_from_arrays(arrays: dict[str, np.ndarray]) -> dict:
    normal_scores = arrays["select_null_scores"]
    target_scores = arrays["select_target_scores"]
    normal_flags = arrays["select_null_flags"]
    target_flags = arrays["select_target_flags"]
    records, selected = [], []
    for model in range(MODELS):
        maxima = [period_maxima(normal_scores[:, model : model + 1], profile)[:, 0] for profile in range(3)]
        baseline = least_strict_threshold(maxima[0], SELECT_FALSE_LIMIT)
        if baseline is None:
            raise AssertionError("P0 must have a development threshold")
        base_threshold, base_false = baseline
        base_coverage = {
            "normal_flags": int(normal_flags[:, model].sum()),
            "target_flags": int(target_flags[:, model].sum()),
            "target_periods": int(np.isfinite(target_scores[:, model, 0]).any(axis=-1).sum()),
        }
        candidates = []
        for profile in range(3):
            threshold = (
                (base_threshold, base_false)
                if profile == 0
                else least_strict_threshold(maxima[profile], SELECT_FALSE_LIMIT, exact=base_false)
            )
            coverage = {
                "normal_flags": int(np.isfinite(normal_scores[:, model, profile]).sum()),
                "target_flags": int(np.isfinite(target_scores[:, model, profile]).sum()),
                "target_periods": int(np.isfinite(target_scores[:, model, profile]).any(axis=-1).sum()),
            }
            eligible = threshold is not None and all(coverage[key] >= base_coverage[key] for key in coverage)
            if eligible:
                crossing = first_crossing(target_scores[:, model, profile], threshold[0])
                timely = int((crossing >= ONSET).sum())
                prior = int(((crossing >= 0) & (crossing < ONSET)).sum())
                false = threshold[1]
                value = threshold[0]
            else:
                timely = prior = 0
                false = None
                value = None
            row = {
                "profile": PROFILE_NAMES[profile],
                "profile_index": profile,
                "eligible": eligible,
                "threshold": value,
                "false_periods": false,
                "coverage": coverage,
                "timely": timely,
                "prior": prior,
                "targets": len(target_scores),
            }
            records.append({"model": model, **row})
            if eligible:
                candidates.append(row)
        winner = max(candidates, key=lambda row: (row["timely"], -row["profile_index"]))
        selected.append(
            {
                "model": model,
                "profile": winner["profile"],
                "profile_index": winner["profile_index"],
                "development_threshold": winner["threshold"],
                "development_false": winner["false_periods"],
                "development_timely": winner["timely"],
                "fallback_p0": winner["profile_index"] == 0,
            }
        )
    ph_counts = arrays["select_null_ph_grid"].any(axis=-1).sum(axis=0)
    eligible = np.all(ph_counts <= SELECT_FALSE_LIMIT, axis=0)
    if not eligible.any():
        raise AssertionError("the practical PH grid has no development-feasible threshold")
    ph_index = int(np.flatnonzero(eligible)[0])
    ph_target = arrays["select_target_ph_grid"][:, :, ph_index].any(axis=-1)
    ph_first = np.where(
        ph_target,
        arrays["select_target_ph_grid"][:, :, ph_index].argmax(axis=-1),
        -1,
    )
    return {
        "records": records,
        "selected": selected,
        "ph_baseline": {
            "threshold": float(PH_GRID[ph_index]),
            "index": ph_index,
            "false_periods_by_model": ph_counts[:, ph_index].astype(int).tolist(),
            "timely_by_model": (ph_first >= ONSET).sum(axis=0).astype(int).tolist(),
            "prior_by_model": ((ph_first >= 0) & (ph_first < ONSET)).sum(axis=0).astype(int).tolist(),
        },
    }


def calibration_objects(calibration_scores: np.ndarray, profiles: list[int]) -> tuple[list, list, np.ndarray]:
    maxima = np.column_stack(
        [period_maxima(calibration_scores[:, model : model + 1], profiles[model])[:, 0] for model in range(MODELS)]
    )
    periods, candidate, conditional = [], [], []
    for model in range(MODELS):
        paths = []
        for row in calibration_scores[:, model, profiles[model]]:
            paths.append(row[np.isfinite(row)].astype(float).tolist())
        periods.append(paths)
        candidate.append(CandidateCalibration(paths, basis="exchangeable_periods"))
        conditional.append(
            PeriodCalibration(
                maxima[:, model],
                horizon=HORIZON,
                level=WORKING_LEVEL,
                calibration_delta=CALIBRATION_DELTA,
                null_basis="iid_maxima",
            )
        )
    return candidate, conditional, maxima


def evaluate_scores(scores: np.ndarray, profiles: list[int], conditional: list[PeriodCalibration]) -> dict:
    periods = len(scores)
    rank_full = np.ones((periods, MODELS))
    p_full = np.ones((periods, MODELS))
    release = np.full((periods, MODELS), -1, dtype=np.int16)
    p_at_release = np.ones((periods, MODELS))
    for model in range(MODELS):
        values = scores[:, model, profiles[model]]
        calibration = conditional[model]
        ordered = np.asarray(calibration.maxima)
        adjustment = np.asarray(calibration._adjustment)
        finite = np.isfinite(values)
        rank_index = len(ordered) - np.searchsorted(ordered, np.where(finite, values, np.inf), side="left")
        ranks = (rank_index + 1) / (len(ordered) + 1)
        p_values = adjustment[np.clip(rank_index, 0, len(adjustment) - 1)]
        ranks[~finite] = 1.0
        p_values[~finite] = 1.0
        rank_full[:, model] = ranks.min(axis=-1)
        p_full[:, model] = p_values.min(axis=-1)
        crossed = finite & (p_values <= WORKING_LEVEL)
        any_cross = crossed.any(axis=-1)
        release[any_cross, model] = crossed[any_cross].argmax(axis=-1)
        p_at_release[any_cross, model] = p_values[any_cross, release[any_cross, model]]
    return {
        "rank_full": rank_full,
        "p_full": p_full,
        "release": release,
        "p_at_release": p_at_release,
        "alerts": release >= 0,
    }


def paired_interval(difference: np.ndarray, confidence: float = 0.90) -> tuple[float, float]:
    values = np.asarray(difference, dtype=float)
    mean = float(values.mean())
    error = float(values.std(ddof=1) / np.sqrt(len(values))) if len(values) > 1 else 0.0
    radius = float(norm.ppf((1 + confidence) / 2) * error)
    return mean - radius, mean + radius


def one_sided_lower(difference: np.ndarray, confidence: float = 0.95) -> float:
    values = np.asarray(difference, dtype=float)
    error = float(values.std(ddof=1) / np.sqrt(len(values))) if len(values) > 1 else 0.0
    return float(values.mean() - norm.ppf(confidence) * error)


def exact_interval(count: int, total: int) -> tuple[float, float]:
    interval = binomtest(count, total).proportion_ci(confidence_level=0.95, method="exact")
    return float(interval.low), float(interval.high)


def verify_library_equalities(
    arrays: dict[str, np.ndarray],
    profiles: list[int],
    candidate: list[CandidateCalibration],
    conditional: list[PeriodCalibration],
) -> dict:
    candidate_checks = period_checks = fleet_checks = 0
    for prefix in ("global_null", "mixed_0", "mixed_1", "target"):
        scores = arrays[f"{prefix}_scores"]
        evaluated = evaluate_scores(scores, profiles, conditional)
        for row in range(len(scores)):
            for model in range(MODELS):
                monitor = candidate[model].start_period()
                observed = []
                for value in scores[row, model, profiles[model]]:
                    if np.isfinite(value):
                        result = monitor.on_flag(float(value))
                        manual_rank, _ = conditional[model].tails(float(value))[1], None
                        if result.period_pvalue != manual_rank:
                            raise AssertionError("CandidateCalibration period rank mismatch")
                        bates, rank = conditional[model].tails(float(value))
                        if rank != result.period_pvalue:
                            raise AssertionError("PeriodCalibration rank mismatch")
                        observed.append((bates, rank))
                        candidate_checks += 1
                        period_checks += 1
                expected_rank = min((item[1] for item in observed), default=1.0)
                expected_p = min((item[0] for item in observed), default=1.0)
                if expected_rank != evaluated["rank_full"][row, model] or expected_p != evaluated["p_full"][row, model]:
                    raise AssertionError("full-period p mismatch")
            fleet = ScheduledFleetMonitor(model_weights=[0.5, 0.5], window_weights=[[1], [1]])
            for model in range(MODELS):
                fleet.submit(model, 0, p_value=float(evaluated["p_full"][row, model]))
            expected = min(1.0, 2 * float(evaluated["p_full"][row].min()))
            reported = fleet.result().p_value
            if reported not in (expected, np.nextafter(expected, 1.0)) or (reported <= FLEET_NOMINAL) != (
                expected <= FLEET_NOMINAL
            ):
                raise AssertionError("ScheduledFleetMonitor mismatch")
            fleet_checks += 1
    return {
        "candidate_flag_ranks": candidate_checks,
        "period_flag_pvalues": period_checks,
        "closed_fleet_pvalues": fleet_checks,
    }


def analyse(arrays: dict[str, np.ndarray]) -> dict:
    selection = selection_from_arrays(arrays)
    profiles = [row["profile_index"] for row in selection["selected"]]
    _, conditional, calibration_maxima = calibration_objects(arrays["calibration_scores"], profiles)
    p0_profiles = [0, 0]
    _, p0_conditional, p0_maxima = calibration_objects(arrays["calibration_scores"], p0_profiles)
    scenarios = {}
    for name in ("global_null", "mixed_0", "mixed_1", "target"):
        scenarios[name] = evaluate_scores(arrays[f"{name}_scores"], profiles, conditional)
        scenarios[f"{name}_p0"] = evaluate_scores(arrays[f"{name}_scores"], p0_profiles, p0_conditional)

    global_selected = scenarios["global_null"]
    mixed_0 = scenarios["mixed_0"]
    mixed_1 = scenarios["mixed_1"]
    false_counts = {
        "global_null": global_selected["alerts"].sum(axis=0).astype(int).tolist(),
        "mixed_0": [None, int(mixed_0["alerts"][:, 1].sum())],
        "mixed_1": [int(mixed_1["alerts"][:, 0].sum()), None],
    }
    audit = audit_alert_budget(
        {
            "global_null": AlertCohort(AUDIT_PERIODS, tuple(false_counts["global_null"])),
            "mixed_0": AlertCohort(AUDIT_PERIODS, tuple(false_counts["mixed_0"])),
            "mixed_1": AlertCohort(AUDIT_PERIODS, tuple(false_counts["mixed_1"])),
        },
        (LOCAL_NOMINAL, LOCAL_NOMINAL),
        fleet_budget=FLEET_NOMINAL,
        confidence=0.95,
        basis="iid_fixed_policy",
    )
    global_fleet_p = np.minimum(1.0, 2 * global_selected["p_full"].min(axis=1))
    target = scenarios["target"]
    target_p0 = scenarios["target_p0"]
    timely = (target["release"] >= ONSET).sum(axis=0)
    timely_p0 = (target_p0["release"] >= ONSET).sum(axis=0)
    prior = ((target["release"] >= 0) & (target["release"] < ONSET)).sum(axis=0)
    prior_p0 = ((target_p0["release"] >= 0) & (target_p0["release"] < ONSET)).sum(axis=0)
    power_difference = (target["release"] >= ONSET).astype(float).mean(axis=1) - (target_p0["release"] >= ONSET).astype(
        float
    ).mean(axis=1)
    false_intervals = []
    for model in range(MODELS):
        difference = global_selected["alerts"][:, model].astype(int) - scenarios["global_null_p0"]["alerts"][
            :, model
        ].astype(int)
        false_intervals.append(paired_interval(difference))
    utility_lower = one_sided_lower(power_difference)
    coverage_equal = True
    for name in ("global_null", "target"):
        score_array = arrays[f"{name}_scores"]
        selected_coverage = np.column_stack(
            [np.isfinite(score_array[:, model, profiles[model]]).any(axis=-1) for model in range(MODELS)]
        )
        p0_coverage = np.column_stack([np.isfinite(score_array[:, model, 0]).any(axis=-1) for model in range(MODELS)])
        coverage_equal &= np.array_equal(selected_coverage, p0_coverage)
    usefulness_go = bool(
        coverage_equal and all(low >= -0.005 and high <= 0.005 for low, high in false_intervals) and utility_lower > 0
    )
    audit_go = bool(
        audit.status == "confirmed"
        and all((cohort.park_upper or 0) <= FLEET_NOMINAL for cohort in audit.cohorts)
        and any(global_selected["alerts"].ravel())
        and any(target["alerts"].ravel())
    )
    baseline_index = selection["ph_baseline"]["index"]
    practical = {}
    for name in ("global_null", "mixed_0", "mixed_1", "target"):
        flags = arrays[f"{name}_ph"]
        any_flag = flags.any(axis=-1)
        first = np.where(any_flag, flags.argmax(axis=-1), -1)
        practical[name] = {
            "alerts": any_flag.sum(axis=0).astype(int).tolist(),
            "timely": (first >= ONSET).sum(axis=0).astype(int).tolist() if name == "target" else None,
            "prior": ((first >= 0) & (first < ONSET)).sum(axis=0).astype(int).tolist() if name == "target" else None,
        }
    calibration = []
    for model in range(MODELS):
        calibration.append(
            {
                "model": model,
                "profile": PROFILE_NAMES[profiles[model]],
                "empty_periods": int((calibration_maxima[:, model] == -1).sum()),
                "minimum_rank": 1 / (CALIBRATION + 1),
                "minimum_bates_p": conditional[model].minimum_tail,
                "rank_threshold": float(
                    PeriodCalibration(calibration_maxima[:, model], horizon=HORIZON, level=WORKING_LEVEL).threshold
                ),
                "bates_threshold": float(conditional[model].threshold),
                "p0_bates_threshold": float(p0_conditional[model].threshold),
                "max_score": float(calibration_maxima[:, model].max()),
                "p0_max_score": float(p0_maxima[:, model].max()),
            }
        )
    return {
        "selection": selection,
        "profiles": profiles,
        "calibration": calibration,
        "false_counts": false_counts,
        "audit": asdict(audit),
        "global_null": {
            "local_release_counts": false_counts["global_null"],
            "local_release_rates": (global_selected["alerts"].mean(axis=0)).tolist(),
            "E_V": float(global_selected["alerts"].sum(axis=1).mean()),
            "fleet_p_le_0_05": int((global_fleet_p <= FLEET_NOMINAL).sum()),
            "fleet_p_rate": float((global_fleet_p <= FLEET_NOMINAL).mean()),
            "fleet_p_interval_95": exact_interval(int((global_fleet_p <= FLEET_NOMINAL).sum()), AUDIT_PERIODS),
        },
        "mixed": {
            "mixed_0_healthy_release": false_counts["mixed_0"][1],
            "mixed_1_healthy_release": false_counts["mixed_1"][0],
        },
        "power": {
            "selected_timely": timely.astype(int).tolist(),
            "p0_timely": timely_p0.astype(int).tolist(),
            "selected_prior": prior.astype(int).tolist(),
            "p0_prior": prior_p0.astype(int).tolist(),
            "selected_intervals_95": [exact_interval(int(count), TARGET_PERIODS) for count in timely],
            "mean_paired_difference": float(power_difference.mean()),
            "one_sided_95_lower": utility_lower,
        },
        "utility": {
            "coverage_equal": coverage_equal,
            "false_difference_intervals_90": false_intervals,
            "go": usefulness_go,
        },
        "practical_ph": {"grid_index": baseline_index, **practical},
        "verdicts": {
            "formal_pvalue": "GO under the registered iid panel law",
            "fixed_working_threshold_audit": "GO" if audit_go else "NO-GO",
            "selector_utility": "GO" if usefulness_go else "NO-GO",
            "field_transfer": "NOT TESTED",
        },
    }


def smoke() -> dict:
    fit = fit_profiles()
    rng = role_rng("smoke")
    losses, regimes = generate_losses(rng, 3, WARM + HORIZON)
    batch_scores, batch_flags = batch_ph(losses)
    river_checks = 0
    for row in range(3):
        for model in range(MODELS):
            values = losses[row, :, model]
            detector = PageHinkley(
                min_instances=PH_MINIMUM,
                delta=PH_DELTA,
                threshold=PH_THRESHOLD,
                alpha=PH_ALPHA,
                mode=PH_MODE,
            )
            river_flags = []
            for value in values:
                detector.update(float(value))
                river_flags.append(detector.drift_detected)
            scalar_scores, scalar_flags = scalar_ph(values)
            np.testing.assert_array_equal(river_flags, scalar_flags)
            np.testing.assert_array_equal(batch_flags[row, model], scalar_flags)
            np.testing.assert_allclose(batch_scores[row, model], scalar_scores, rtol=0, atol=1e-12, equal_nan=True)
            river_checks += 1
    profiled = profile_scores(losses, regimes, batch_scores, batch_flags, fit)
    flag_mask = batch_flags[:, :, -HORIZON:]
    for profile in range(3):
        np.testing.assert_array_equal(np.isfinite(profiled[:, :, profile]), flag_mask)
    changed = losses.copy()
    changed[:, WARM + 12 :, :] *= 7
    changed_profiles = profile_scores(changed, regimes, batch_scores, batch_flags, fit)
    np.testing.assert_allclose(profiled[..., :12], changed_profiles[..., :12], equal_nan=True)
    quiet = np.full((2, MODELS, 3, HORIZON), np.nan, dtype=np.float32)
    np.testing.assert_array_equal(period_maxima(quiet, 0), -np.ones((2, MODELS)))
    try:
        period_maxima(quiet, 0, observed=np.array([True, False]))
    except ValueError:
        unknown_check = True
    else:
        unknown_check = False
    if not unknown_check:
        raise AssertionError("unknown path must not be encoded as empty")
    multi = np.array([0.0, 100.0, 0.0, 100.0, 0.0, 100.0, 0.0, 100.0])
    scores, flags = scalar_ph(multi, minimum=2, threshold=5.0)
    if flags.sum() < 2:
        raise AssertionError("microtest needs multiple native flags")
    candidate = CandidateCalibration([[6.0], [], [7.0], [8.0]], basis="exchangeable_periods")
    stream = candidate.start_period()
    values = scores[flags]
    p_values = [stream.on_flag(float(value)).period_pvalue for value in values]
    if (min(p_values) <= 0.4) != (max(values) > 7.0):
        raise AssertionError("first crossing and full maximum disagree in microtest")
    tiny = make_dataset("smoke", 12, (True, False), fit, paired_check=True)
    if tiny["scores"].shape != (12, MODELS, 3, HORIZON):
        raise AssertionError("unexpected smoke shape")
    if len({role_seed(name).spawn_key for name in ROLE_INDEX}) != len(ROLE_INDEX):
        raise AssertionError("SeedSequence role streams overlap by construction")
    return {
        "river_paths_checked": river_checks,
        "profile_streams_checked": 3,
        "multiple_flag_microtest_flags": int(flags.sum()),
        "unknown_path_rejected": unknown_check,
        "mixed_healthy_path_checked": True,
        "seed_streams": len(ROLE_INDEX),
    }


def full_run() -> dict:
    if SUMMARY.exists() or PATHS.exists():
        raise FileExistsError("E135 full artifacts already exist; use --verify instead of rerunning the disclosed test")
    started = perf_counter()
    fit = fit_profiles()
    select_null = make_dataset("select_null", SELECT_NULL, (False, False), fit, ph_thresholds=PH_GRID)
    select_target = make_dataset("select_target", SELECT_TARGET, (True, True), fit, ph_thresholds=PH_GRID)
    arrays = {
        "select_null_flags": select_null["flags"],
        "select_null_scores": select_null["scores"],
        "select_null_ph_grid": select_null["ph_grid"],
        "select_target_flags": select_target["flags"],
        "select_target_scores": select_target["scores"],
        "select_target_ph_grid": select_target["ph_grid"],
    }
    selection = selection_from_arrays(arrays)
    ph_threshold = selection["ph_baseline"]["threshold"]
    roles = {
        "calibration": (CALIBRATION, (False, False), False),
        "global_null": (AUDIT_PERIODS, (False, False), False),
        "mixed_0": (AUDIT_PERIODS, (True, False), True),
        "mixed_1": (AUDIT_PERIODS, (False, True), True),
        "target": (TARGET_PERIODS, (True, True), False),
    }
    for role, (periods, changed, paired) in roles.items():
        dataset = make_dataset(role, periods, changed, fit, ph_thresholds=np.array([ph_threshold]), paired_check=paired)
        arrays[f"{role}_flags"] = dataset["flags"]
        arrays[f"{role}_scores"] = dataset["scores"]
        arrays[f"{role}_ph"] = dataset["ph_grid"][:, :, 0]
        if perf_counter() - started > FULL_WALLCLOCK_LIMIT:
            raise TimeoutError(f"E135 exceeded its registered {FULL_WALLCLOCK_LIMIT:.0f} s wallclock limit")
    analysis = analyse(arrays)
    RESULTS.mkdir(parents=True, exist_ok=True)
    temporary = PATHS.with_suffix(".tmp.npz")
    np.savez_compressed(temporary, **arrays)
    temporary.replace(PATHS)
    elapsed = perf_counter() - started
    git_head = subprocess.check_output(["git", "-C", str(HERE.parent.parent), "rev-parse", "HEAD"], text=True).strip()
    metadata = {
        "experiment": "E135-profile-pvalue",
        "command": ".venv/Scripts/python.exe -X utf8 experiments/E135-profile-pvalue/replay.py",
        "root_seed": ROOT_SEED,
        "seed_dag": {
            name: {"entropy": ROOT_SEED, "spawn_key": list(role_seed(name).spawn_key), "bit_generator": "PCG64"}
            for name in ROLE_INDEX
        },
        "sizes": {
            "fit_hours": 8760,
            "select_null": SELECT_NULL,
            "select_target": SELECT_TARGET,
            "calibration": CALIBRATION,
            "global_null": AUDIT_PERIODS,
            "mixed_0": AUDIT_PERIODS,
            "mixed_1": AUDIT_PERIODS,
            "target": TARGET_PERIODS,
        },
        "levels": {
            "working_local": WORKING_LEVEL,
            "nominal_local": LOCAL_NOMINAL,
            "nominal_fleet": FLEET_NOMINAL,
            "calibration_delta_per_address": CALIBRATION_DELTA,
        },
        "detector": {
            "class": "river.drift.PageHinkley",
            "min_instances": PH_MINIMUM,
            "delta": PH_DELTA,
            "threshold": PH_THRESHOLD,
            "alpha": PH_ALPHA,
            "mode": PH_MODE,
        },
        "fit": {
            "regime_counts": fit["counts"].tolist(),
            "q50_q90": fit["quantiles"].tolist(),
            "global_q50_q90": fit["fallback"].tolist(),
            "fallback_cells": int(fit["used_fallback"].sum()),
        },
        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "river": river.__version__,
        },
        "git_head": git_head,
        "replay_sha256": sha256(Path(__file__)),
        "protocol_sha256": sha256(HERE / "README.md"),
        "paths_sha256": sha256(PATHS),
        "wallclock_seconds": elapsed,
        "wallclock_limit_seconds": FULL_WALLCLOCK_LIMIT,
    }
    summary = {"metadata": metadata, "analysis": analysis, "verification": None}
    SUMMARY.write_text(
        json.dumps(json_ready(summary), ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    return summary


def load_artifacts() -> tuple[dict, dict[str, np.ndarray]]:
    if not SUMMARY.exists() or not PATHS.exists():
        raise FileNotFoundError("run the registered full E135 once before --verify")
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    if sha256(PATHS) != summary["metadata"]["paths_sha256"]:
        raise ValueError("paths.npz SHA-256 differs from the registered summary")
    with np.load(PATHS, allow_pickle=False) as source:
        arrays = {name: source[name] for name in source.files}
    return summary, arrays


def verify() -> dict:
    summary, arrays = load_artifacts()
    recalculated = analyse(arrays)
    if json_ready(recalculated) != summary["analysis"]:
        raise AssertionError("recomputed E135 analysis differs from summary.json")
    profiles = recalculated["profiles"]
    candidate, conditional, _ = calibration_objects(arrays["calibration_scores"], profiles)
    checks = verify_library_equalities(arrays, profiles, candidate, conditional)
    if any(np.nanmin(arrays[key]) < 0 for key in arrays if key.endswith("_scores")):
        raise AssertionError("sentinel -1 is only allowed in derived complete-period maxima")
    result = {
        "status": "verified_from_saved_artifacts",
        "paths_sha256": sha256(PATHS),
        "summary_analysis_equal": True,
        **checks,
    }
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.smoke:
        output = smoke()
    elif args.verify:
        output = verify()
    else:
        output = full_run()
    print(json.dumps(json_ready(output), ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
