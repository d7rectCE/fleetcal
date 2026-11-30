"""Bounded neutral-synthetic checks for E139.

This script does not execute either authors' code.  The Martin calculation is
an explicitly separate mechanism control with a simple mean-contrast statistic;
it is not a numerical replication of VC*.  The C-PP-COAD calculation checks the
active-p-value property under the assumptions stated in Proposition 1.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import platform
import time
from pathlib import Path
from typing import Any

import numpy as np
import scipy
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
ROOT = HERE.parents[1]

MARTIN_PDF = (
    ROOT
    / "docs"
    / "research"
    / "papers-post-flag-2026-11-29"
    / "04-Sequential-False-Positives"
    / "Sequential-False-Positives-2607.15423v1.pdf"
)
PPCOAD_PDF = ROOT / "docs" / "research" / "papers-post-flag-2026-11-29" / "02-C-PP-COAD" / "C-PP-COAD-2505.01783v2.pdf"

R = 30
DELTA = 7
DB = 7
ALPHA = 0.10
N_PERM = 199
B_CAL = 1000
B_EVAL = 1000

SEEDS = {
    "martin_calibration": 1390401,
    "martin_null": 1390402,
    "martin_alternative": 1390403,
    "cppcoad_property": 1390501,
    "bank_reuse": 1390502,
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def wilson_interval(count: int, total: int, confidence: float) -> tuple[float, float]:
    z = float(norm.ppf(0.5 + confidence / 2.0))
    phat = count / total
    denominator = 1.0 + z**2 / total
    center = (phat + z**2 / (2.0 * total)) / denominator
    radius = z * math.sqrt(phat * (1.0 - phat) / total + z**2 / (4.0 * total**2)) / denominator
    return center - radius, center + radius


def martin_window_minimum(
    rng: np.random.Generator,
    *,
    shift: float,
    n_perm: int,
) -> float:
    y = rng.normal(size=R + DELTA)
    if shift:
        y[R:] += shift

    monitoring_pvalues: list[float] = []
    for t in range(R + 1, R + DELTA + 1):
        observed = y[:t]
        candidate_k = np.arange(t - DB, t, dtype=int)
        cumulative = np.cumsum(observed)
        total = cumulative[-1]
        left_sum = cumulative[candidate_k - 1]
        observed_stats = np.abs(left_sum / candidate_k - (total - left_sum) / (t - candidate_k))

        tiled = np.broadcast_to(observed, (n_perm, t)).copy()
        permuted = rng.permuted(tiled, axis=1)
        perm_cumulative = np.cumsum(permuted, axis=1)
        perm_total = perm_cumulative[:, -1, None]
        perm_left = perm_cumulative[:, candidate_k - 1]
        perm_stats = np.abs(perm_left / candidate_k[None, :] - (perm_total - perm_left) / (t - candidate_k)[None, :])
        pvalues = (1 + np.sum(perm_stats >= observed_stats[None, :], axis=0)) / (n_perm + 1)
        monitoring_pvalues.append(float(np.min(pvalues)))
    return float(np.min(monitoring_pvalues))


def simulate_martin_cohort(
    *,
    seed: int,
    repetitions: int,
    shift: float,
    n_perm: int,
) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return np.fromiter(
        (martin_window_minimum(rng, shift=shift, n_perm=n_perm) for _ in range(repetitions)),
        dtype=float,
        count=repetitions,
    )


def active_property_arrays(*, seed: int, repetitions: int, bank_size: int) -> dict[str, np.ndarray]:
    rng = np.random.default_rng(seed)
    contexts = np.arange(repetitions, dtype=np.int8) % 2
    means = np.where(contexts == 0, -1.0, 1.0)
    gamma = np.where(contexts == 0, 0.2, 0.7)

    test = rng.normal(means, 1.0)
    real_bank = rng.normal(means[:, None], 1.0, size=(repetitions, bank_size))
    proxy_bank = rng.normal((means + 0.5)[:, None], 1.0, size=(repetitions, bank_size))
    test_score = np.abs(test - means)
    real_score = np.abs(real_bank - means[:, None])
    proxy_score = np.abs(proxy_bank - means[:, None])
    pvalue = (1.0 + np.sum(real_score >= test_score[:, None], axis=1)) / (bank_size + 1.0)
    proxy_pvalue = np.sum(proxy_score >= test_score[:, None], axis=1) / (bank_size + 1.0)
    acquisition_probability = 1.0 - gamma * proxy_pvalue
    acquired = rng.random(repetitions) < acquisition_probability
    active = np.where(
        acquired,
        pvalue / (1.0 - gamma),
        proxy_pvalue,
    )
    return {
        "context": contexts,
        "pvalue": pvalue,
        "proxy_pvalue": proxy_pvalue,
        "gamma": gamma,
        "acquisition_probability": acquisition_probability,
        "acquired": acquired.astype(np.int8),
        "active_pvalue": active,
    }


def bank_reuse_arrays(*, seed: int, repetitions: int, bank_size: int) -> dict[str, np.ndarray]:
    rng = np.random.default_rng(seed)
    test_1 = rng.normal(size=repetitions)
    test_2 = rng.normal(size=repetitions)
    shared = rng.normal(size=(repetitions, bank_size))
    fresh_1 = rng.normal(size=(repetitions, bank_size))
    fresh_2 = rng.normal(size=(repetitions, bank_size))

    def conformal(test: np.ndarray, bank: np.ndarray) -> np.ndarray:
        return (1.0 + np.sum(bank >= test[:, None], axis=1)) / (bank_size + 1.0)

    return {
        "shared_p1": conformal(test_1, shared),
        "shared_p2": conformal(test_2, shared),
        "fresh_p1": conformal(test_1, fresh_1),
        "fresh_p2": conformal(test_2, fresh_2),
    }


def summarize_active(data: dict[str, np.ndarray]) -> dict[str, Any]:
    total = len(data["active_pvalue"])
    thresholds = []
    threshold_passes = []
    for threshold in (0.01, 0.05, 0.10):
        count = int(np.sum(data["active_pvalue"] <= threshold))
        lower, upper = wilson_interval(count, total, 0.99)
        passed = upper <= threshold + 0.01
        threshold_passes.append(passed)
        thresholds.append(
            {
                "threshold": threshold,
                "count": count,
                "total": total,
                "rate": count / total,
                "wilson_99_low": lower,
                "wilson_99_high": upper,
                "criterion_upper": threshold + 0.01,
                "passed": passed,
            }
        )
    observed_acquisition = float(np.mean(data["acquired"]))
    expected_acquisition = float(np.mean(data["acquisition_probability"]))
    acquisition_difference = abs(observed_acquisition - expected_acquisition)
    # The printed PDF equation omits the +1 used by the released code and by
    # the standard split-conformal p-value. Recover it from the saved corrected
    # value; n=49 was frozen in the protocol.
    printed_eq10 = data["pvalue"] - 1.0 / 50.0
    printed_zero_count = int(np.sum(np.isclose(printed_eq10, 0.0, atol=1e-15)))
    context_acquisition = []
    for context in (0, 1):
        mask = data["context"] == context
        context_acquisition.append(
            {
                "context": context,
                "gamma": float(data["gamma"][mask][0]),
                "observed_rate": float(np.mean(data["acquired"][mask])),
                "mean_probability": float(np.mean(data["acquisition_probability"][mask])),
            }
        )
    return {
        "repetitions": total,
        "bank_size": 49,
        "proxy_bank_size": 49,
        "thresholds": thresholds,
        "observed_acquisition_rate": observed_acquisition,
        "mean_acquisition_probability": expected_acquisition,
        "absolute_acquisition_difference": acquisition_difference,
        "acquisition_criterion": 0.01,
        "acquisition_passed": acquisition_difference <= 0.01,
        "context_acquisition": context_acquisition,
        "corrected_code_property_passed": bool(all(threshold_passes) and acquisition_difference <= 0.01),
        "printed_equation_10": {
            "formula": "count/(n+1), without +1 in numerator",
            "zero_count": printed_zero_count,
            "zero_rate": printed_zero_count / total,
            "superuniform_at_u_zero": printed_zero_count == 0,
            "status": "failed" if printed_zero_count else "not_rejected",
        },
    }


def summarize_bank_reuse(data: dict[str, np.ndarray]) -> dict[str, Any]:
    shared_correlation = float(np.corrcoef(data["shared_p1"], data["shared_p2"])[0, 1])
    fresh_correlation = float(np.corrcoef(data["fresh_p1"], data["fresh_p2"])[0, 1])
    difference = shared_correlation - fresh_correlation
    return {
        "repetitions": len(data["shared_p1"]),
        "illustrative_bank_size": 49,
        "shared_bank_correlation": shared_correlation,
        "fresh_bank_correlation": fresh_correlation,
        "correlation_difference": difference,
        "criterion_difference": 0.01,
        "mechanism_passed": difference >= 0.01,
        "interpretation": (
            "Illustration of dependence induced by bank reuse; not the effect size for the released benchmark."
        ),
    }


def write_svg_figure(martin: dict[str, Any], reuse: dict[str, Any]) -> None:
    """Write a small two-panel figure from saved summaries."""
    report_dir = HERE / "report"
    report_dir.mkdir(parents=True, exist_ok=True)
    sfwer = float(martin["null_sfwer"])
    fresh = float(reuse["fresh_bank_correlation"])
    shared = float(reuse["shared_bank_correlation"])
    sfwer_height = 220.0 * sfwer / 0.20
    fresh_height = max(0.0, 220.0 * fresh / 0.025)
    shared_height = max(0.0, 220.0 * shared / 0.025)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="390" viewBox="0 0 900 390">
<style>text{{font-family:Arial,sans-serif;fill:#222}} .title{{font-size:18px;font-weight:bold}} .label{{font-size:14px}} .small{{font-size:12px}}</style>
<rect width="900" height="390" fill="white"/>
<text x="225" y="28" text-anchor="middle" class="title">A. Martin: простой механизм, не VC*</text>
<line x1="80" y1="320" x2="400" y2="320" stroke="#444"/>
<line x1="80" y1="210" x2="400" y2="210" stroke="#d97706" stroke-dasharray="6 4"/>
<text x="405" y="214" class="small">номинал 0,10</text>
<rect x="190" y="{320 - sfwer_height:.2f}" width="90" height="{sfwer_height:.2f}" fill="#c2410c"/>
<text x="235" y="{310 - sfwer_height:.2f}" text-anchor="middle" class="label">{sfwer:.3f}</text>
<text x="235" y="344" text-anchor="middle" class="label">sFWER</text>
<text x="675" y="28" text-anchor="middle" class="title">B. Зависимость p-value от банка</text>
<line x1="530" y1="320" x2="850" y2="320" stroke="#444"/>
<rect x="590" y="{320 - fresh_height:.2f}" width="80" height="{fresh_height:.2f}" fill="#2563eb"/>
<rect x="720" y="{320 - shared_height:.2f}" width="80" height="{shared_height:.2f}" fill="#7c3aed"/>
<text x="630" y="{310 - fresh_height:.2f}" text-anchor="middle" class="label">{fresh:.4f}</text>
<text x="760" y="{310 - shared_height:.2f}" text-anchor="middle" class="label">{shared:.4f}</text>
<text x="630" y="344" text-anchor="middle" class="label">свежий</text>
<text x="760" y="344" text-anchor="middle" class="label">повторный</text>
<text x="450" y="378" text-anchor="middle" class="small">Источник: сохранённые артефакты E139; разные панели показывают разные свойства.</text>
</svg>\n"""
    (report_dir / "results.svg").write_text(svg, encoding="utf-8")


def source_audit() -> dict[str, Any]:
    return {
        "martin": {
            "local_pdf_sha256": sha256(MARTIN_PDF),
            "version": "arXiv:2607.15423v1, 2026-07-16",
            "target_table_cell": {
                "alpha_delta": 0.1,
                "delta": 7,
                "p": 1,
                "tau": 0.0,
                "reported_rejection_rate": 0.08,
            },
            "reported_simulation": {
                "run_in": 30,
                "days_back": 7,
                "permutation_resamples": 5000,
                "calibration_paths": 1000,
                "evaluation_paths": 1000,
            },
            "blocker": (
                "Main PDF omits the VC* formula and exact permutation implementation; "
                "the cited supplementary sections are not in the local artifact or the "
                "main arXiv HTML; code and seeds are not supplied."
            ),
            "replication_status_before_run": "critical_blocker",
        },
        "cppcoad": {
            "local_pdf_sha256": sha256(PPCOAD_PDF),
            "version": "arXiv:2505.01783v2, 2026-08-19",
            "public_code_commit": "be5ae84d96179eb2e0f6dc35ec519decbca269b3",
            "guarantee": "smoothed decaying-memory FDR, equation (6)",
            "not_guaranteed": ["ordinary FDR", "sFWER", "fleet E[V]"],
            "formal_domain": [
                "arbitrary fixed context sequence",
                "test points independent conditional on the full context sequence",
                "fresh exchangeable real calibration data at every time step",
                "independent valid active p-values Z_t",
                "LORD assumptions from the cited result",
            ],
            "paper_real_bank_size": "not numerically specified",
            "paper_real_bank_source": (
                "fresh iid nominal samples from P(X|C_t); experiment text says the "
                "last data third is evenly partitioned across time steps"
            ),
            "released_synthetic_bank_size": 50,
            "released_code_deviations": [
                "PDF Eq. (10) omits the +1 numerator correction used in methods.py",
                "runner.py reuses one remaining normal calibration pool at every step",
                "runner.py computes P_t before U_t even when U_t=0",
                "methods.py contains a cycling chunk implementation but run_experiment does not call it",
                "gamma is capped at 0.50 in runner.py although the paper allows context values in (0,1]",
            ],
        },
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
        },
    }


def run_smoke() -> None:
    started = time.perf_counter()
    martin = simulate_martin_cohort(
        seed=SEEDS["martin_calibration"],
        repetitions=3,
        shift=0.0,
        n_perm=19,
    )
    active = active_property_arrays(seed=SEEDS["cppcoad_property"], repetitions=400, bank_size=9)
    reuse = bank_reuse_arrays(seed=SEEDS["bank_reuse"], repetitions=1000, bank_size=9)
    checks = {
        "martin_three_paths_finite": bool(np.all(np.isfinite(martin)) and np.all((martin > 0) & (martin <= 1))),
        "active_values_nonnegative": bool(np.all(active["active_pvalue"] >= 0)),
        "acquisition_probabilities_in_unit_interval": bool(
            np.all((active["acquisition_probability"] >= 0) & (active["acquisition_probability"] <= 1))
        ),
        "bank_arrays_finite": bool(all(np.all(np.isfinite(values)) for values in reuse.values())),
    }
    payload = {
        "status": "pass" if all(checks.values()) else "fail",
        "checks": checks,
        "martin_minima": martin.tolist(),
        "elapsed_seconds": time.perf_counter() - started,
    }
    write_json(RESULTS / "smoke.json", payload)
    if payload["status"] != "pass":
        raise RuntimeError("Smoke checks failed")
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def save_martin_raw(
    calibration: np.ndarray,
    null: np.ndarray,
    alternative: np.ndarray,
    threshold: float,
) -> None:
    path = RESULTS / "martin-control-raw.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["cohort", "replicate", "window_min_p", "alert"])
        for cohort, values in (
            ("calibration", calibration),
            ("null", null),
            ("alternative_tau_0.5", alternative),
        ):
            for replicate, value in enumerate(values):
                alert = "" if cohort == "calibration" else int(value <= threshold)
                writer.writerow([cohort, replicate, f"{value:.12g}", alert])


def summarize_martin_from_csv(path: Path, threshold: float) -> dict[str, Any]:
    cohorts: dict[str, list[float]] = {
        "calibration": [],
        "null": [],
        "alternative_tau_0.5": [],
    }
    with path.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            cohorts[row["cohort"]].append(float(row["window_min_p"]))
    null_count = sum(value <= threshold for value in cohorts["null"])
    alt_count = sum(value <= threshold for value in cohorts["alternative_tau_0.5"])
    null_total = len(cohorts["null"])
    alt_total = len(cohorts["alternative_tau_0.5"])
    null_low, null_high = wilson_interval(null_count, null_total, 0.95)
    null_rate = null_count / null_total
    return {
        "label": "mechanism_control_not_vcstar_replication",
        "run_in": R,
        "monitoring_window": DELTA,
        "days_back": DB,
        "alpha_delta": ALPHA,
        "permutation_resamples": N_PERM,
        "calibration_paths": len(cohorts["calibration"]),
        "null_paths": null_total,
        "alternative_paths": alt_total,
        "threshold": threshold,
        "null_alerts": null_count,
        "null_sfwer": null_rate,
        "null_wilson_95_low": null_low,
        "null_wilson_95_high": null_high,
        "null_criterion_ci_contains_nominal": null_low <= ALPHA <= null_high,
        "null_criterion_absolute_difference": abs(null_rate - ALPHA) <= 0.03,
        "mechanism_control_passed": bool(null_low <= ALPHA <= null_high and abs(null_rate - ALPHA) <= 0.03),
        "alternative_alerts": alt_count,
        "alternative_detection_rate": alt_count / alt_total,
        "published_target_cell": 0.08,
        "published_cell_comparison_allowed": False,
    }


def run_full() -> None:
    started = time.perf_counter()
    RESULTS.mkdir(parents=True, exist_ok=True)
    audit = source_audit()
    write_json(RESULTS / "source-audit.json", audit)

    calibration = simulate_martin_cohort(
        seed=SEEDS["martin_calibration"],
        repetitions=B_CAL,
        shift=0.0,
        n_perm=N_PERM,
    )
    rank = max(1, math.floor(ALPHA * B_CAL))
    threshold = float(np.sort(calibration)[rank - 1])
    null = simulate_martin_cohort(
        seed=SEEDS["martin_null"],
        repetitions=B_EVAL,
        shift=0.0,
        n_perm=N_PERM,
    )
    alternative = simulate_martin_cohort(
        seed=SEEDS["martin_alternative"],
        repetitions=B_EVAL,
        shift=0.5,
        n_perm=N_PERM,
    )
    save_martin_raw(calibration, null, alternative, threshold)
    martin_summary = summarize_martin_from_csv(RESULTS / "martin-control-raw.csv", threshold)
    write_json(RESULTS / "martin-control.json", martin_summary)

    active = active_property_arrays(seed=SEEDS["cppcoad_property"], repetitions=20_000, bank_size=49)
    np.savez_compressed(RESULTS / "cppcoad-property-raw.npz", **active)
    active_summary = summarize_active(active)
    write_json(RESULTS / "cppcoad-property.json", active_summary)

    reuse = bank_reuse_arrays(seed=SEEDS["bank_reuse"], repetitions=20_000, bank_size=49)
    np.savez_compressed(RESULTS / "bank-reuse-raw.npz", **reuse)
    reuse_summary = summarize_bank_reuse(reuse)
    write_json(RESULTS / "bank-reuse.json", reuse_summary)

    elapsed = time.perf_counter() - started
    summary = {
        "experiment": "E139-sfwer-ppcoad-replication",
        "elapsed_seconds": elapsed,
        "budget_seconds": 180.0,
        "budget_passed": elapsed < 180.0,
        "seeds": SEEDS,
        "martin": martin_summary,
        "cppcoad_active_property": active_summary,
        "cppcoad_bank_reuse": reuse_summary,
        "replication_status": {
            "martin_table_1": "not_replicated_critical_method_blocker",
            "martin_mechanism_control": ("passed" if martin_summary["mechanism_control_passed"] else "failed"),
            "cppcoad_proposition": (
                "printed_eq10_invalid_but_corrected_code_property_supported"
                if active_summary["corrected_code_property_passed"]
                and not active_summary["printed_equation_10"]["superuniform_at_u_zero"]
                else "property_test_failed_or_inconclusive"
            ),
            "cppcoad_released_benchmark": ("not_a_replication_of_proposition_conditions_due_to_bank_reuse"),
        },
    }
    write_json(RESULTS / "summary.json", summary)
    if elapsed >= 180.0:
        raise RuntimeError(f"Runtime budget exceeded: {elapsed:.3f} seconds")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def derive_from_saved_raw() -> None:
    """Rebuild derived summaries only; never rerun simulations."""
    summary_path = RESULTS / "summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    martin_saved = json.loads((RESULTS / "martin-control.json").read_text(encoding="utf-8"))
    martin = summarize_martin_from_csv(RESULTS / "martin-control-raw.csv", martin_saved["threshold"])
    with np.load(RESULTS / "cppcoad-property-raw.npz") as loaded:
        active = {key: loaded[key] for key in loaded.files}
    active_summary = summarize_active(active)
    with np.load(RESULTS / "bank-reuse-raw.npz") as loaded:
        reuse = {key: loaded[key] for key in loaded.files}
    reuse_summary = summarize_bank_reuse(reuse)

    write_json(RESULTS / "source-audit.json", source_audit())
    write_json(RESULTS / "martin-control.json", martin)
    write_json(RESULTS / "cppcoad-property.json", active_summary)
    write_json(RESULTS / "bank-reuse.json", reuse_summary)
    summary["martin"] = martin
    summary["cppcoad_active_property"] = active_summary
    summary["cppcoad_bank_reuse"] = reuse_summary
    summary["replication_status"]["cppcoad_proposition"] = (
        "printed_eq10_invalid_but_corrected_code_property_supported"
        if active_summary["corrected_code_property_passed"]
        and not active_summary["printed_equation_10"]["superuniform_at_u_zero"]
        else "property_test_failed_or_inconclusive"
    )
    write_json(summary_path, summary)
    write_svg_figure(martin, reuse_summary)
    print(
        json.dumps(
            {
                "status": "derived_from_saved_raw",
                "simulation_rerun": False,
                "printed_eq10_zero_count": active_summary["printed_equation_10"]["zero_count"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


def compare_numbers(left: Any, right: Any, path: str = "root") -> None:
    if isinstance(left, dict):
        if set(left) != set(right):
            raise AssertionError(f"Key mismatch at {path}")
        for key in left:
            compare_numbers(left[key], right[key], f"{path}.{key}")
    elif isinstance(left, list):
        if len(left) != len(right):
            raise AssertionError(f"Length mismatch at {path}")
        for index, (a, b) in enumerate(zip(left, right, strict=True)):
            compare_numbers(a, b, f"{path}[{index}]")
    elif isinstance(left, float):
        if not math.isclose(left, float(right), rel_tol=1e-11, abs_tol=1e-12):
            raise AssertionError(f"Value mismatch at {path}: {left} != {right}")
    elif left != right:
        raise AssertionError(f"Value mismatch at {path}: {left} != {right}")


def verify() -> None:
    summary = json.loads((RESULTS / "summary.json").read_text(encoding="utf-8"))
    martin_saved = json.loads((RESULTS / "martin-control.json").read_text(encoding="utf-8"))
    martin = summarize_martin_from_csv(RESULTS / "martin-control-raw.csv", martin_saved["threshold"])
    compare_numbers(martin, martin_saved, "martin")
    compare_numbers(martin, summary["martin"], "summary.martin")

    with np.load(RESULTS / "cppcoad-property-raw.npz") as loaded:
        active = {key: loaded[key] for key in loaded.files}
    active_summary = summarize_active(active)
    active_saved = json.loads((RESULTS / "cppcoad-property.json").read_text(encoding="utf-8"))
    compare_numbers(active_summary, active_saved, "active")
    compare_numbers(active_summary, summary["cppcoad_active_property"], "summary.active")

    with np.load(RESULTS / "bank-reuse-raw.npz") as loaded:
        reuse = {key: loaded[key] for key in loaded.files}
    reuse_summary = summarize_bank_reuse(reuse)
    reuse_saved = json.loads((RESULTS / "bank-reuse.json").read_text(encoding="utf-8"))
    compare_numbers(reuse_summary, reuse_saved, "reuse")
    compare_numbers(reuse_summary, summary["cppcoad_bank_reuse"], "summary.reuse")
    write_svg_figure(martin, reuse_summary)

    audit = json.loads((RESULTS / "source-audit.json").read_text(encoding="utf-8"))
    if audit["martin"]["local_pdf_sha256"] != sha256(MARTIN_PDF):
        raise AssertionError("Martin PDF hash changed")
    if audit["cppcoad"]["local_pdf_sha256"] != sha256(PPCOAD_PDF):
        raise AssertionError("C-PP-COAD PDF hash changed")
    print(
        json.dumps(
            {
                "status": "verified",
                "artifacts": 8,
                "simulation_rerun": False,
                "martin_rows": B_CAL + 2 * B_EVAL,
                "cppcoad_rows": len(active["active_pvalue"]),
                "bank_reuse_pairs": len(reuse["shared_p1"]),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--smoke", action="store_true")
    group.add_argument("--run", action="store_true")
    group.add_argument("--derive", action="store_true")
    group.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.smoke:
        run_smoke()
    elif args.run:
        run_full()
    elif args.derive:
        derive_from_saved_raw()
    else:
        verify()


if __name__ == "__main__":
    main()
