"""E147: paired native-score calibration benchmark; see the preregistered README."""

from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.metadata
import json
import math
import os
import platform
import subprocess
import sys
import time
from functools import lru_cache
from pathlib import Path

os.environ.setdefault("DO_NOT_TRACK", "1")
os.environ.setdefault("NML_DISABLE_USAGE_LOGGING", "1")

import numpy as np
import psutil
from scipy.stats import beta, binom

ROOT = Path(__file__).resolve().parent
CODE = ROOT.parents[1]
sys.path.insert(0, str(CODE))
from fleetcal.period import conditional_rank_bounds, strict_threshold

CONFIG = {
    "schema": "fleetcal.e147.v1",
    "seed": 20261130147,
    "cohorts": [0, 1],
    "laws": ["iid_gaussian", "ar_gaussian", "ar_t3", "garch"],
    "horizon": 96,
    "window": 24,
    "reference_size": 2048,
    "banks": 16,
    "sizes": [19, 59, 118, 1999],
    "fleets": [1, 10, 100],
    "null_paths": 40000,
    "alternative_paths": 1000,
    "model_paths": 4095,
    "panel_paths": 2000,
    "rho": 0.3,
    "alpha": 0.05,
    "delta": 0.05,
    "alternatives": ["bias", "ramp", "scale", "rare", "recurrent"],
    "scopes": ["all_chunks", "native_flags"],
    "methods": ["period_rank", "simple_threshold", "bates_simes", "wilks", "model_replay"],
    "compute_seconds": 1200,
    "versions": {"evidently": "0.7.23", "nannyml": "0.13.1"},
}


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n"


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def seed(cohort, law, role, index=0):
    roles = {"score_fit": 1, "bank": 2, "model": 3, "audit": 4, "alternative": 5, "panel": 6, "parity": 7, "smoke": 8}
    return int(
        np.random.SeedSequence([CONFIG["seed"], cohort, CONFIG["laws"].index(law), roles[role], index]).generate_state(
            1
        )[0]
    )


def json_write(path, value):
    path.write_text(canonical(value), encoding="utf-8")


def csv_write(path, rows):
    if not rows:
        raise ValueError("refuse an empty result table")
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def checked_deadline(deadline):
    if time.perf_counter() > deadline:
        raise TimeoutError("registered 1200-second compute limit exceeded; no scientific restart")


@lru_cache(maxsize=1024)
def wilks_rank(size, q, delta):
    allowed = np.flatnonzero(binom.cdf(np.arange(size), size, q) <= delta)
    return int(allowed[-1] + 1) if len(allowed) else 0


def cutoff(maxima, q, method, delta=0.05):
    ordered = np.sort(np.asarray(maxima, dtype=float))
    if len(ordered) == 0 or np.isnan(ordered).any() or np.isposinf(ordered).any():
        raise ValueError("reference maxima must be observed, finite or a complete-empty -inf")
    m = len(ordered)
    if method in ("period_rank", "simple_threshold", "model_replay"):
        return float(strict_threshold(ordered, q)), 1 / (m + 1)
    if method == "bates_simes":
        bounds = np.asarray(conditional_rank_bounds(m, delta))
        rank = int(np.count_nonzero(bounds <= q))
        return (float(ordered[-rank]) if rank else math.inf), float(bounds[0])
    if method == "wilks":
        rank = wilks_rank(m, q, delta)
        return (float(ordered[-rank]) if rank else math.inf), None
    raise ValueError(method)


def maxima(scores, threshold, scope, *, inclusive=False):
    values = np.asarray(scores)
    if values.ndim != 2 or not np.isfinite(values).all():
        raise ValueError("incomplete score path cannot be an empty path")
    if scope == "all_chunks":
        return values.max(axis=1)
    if scope == "native_flags":
        return np.where(values >= threshold if inclusive else values > threshold, values, -np.inf).max(axis=1)
    raise ValueError(scope)


def first_crossings(scores, threshold, native_threshold, scope, *, inclusive=False):
    hit = scores > threshold
    if scope == "native_flags":
        native = scores >= native_threshold if inclusive else scores > native_threshold
        hit &= native
    return np.where(hit.any(axis=1), hit.argmax(axis=1), -1)


@lru_cache(maxsize=32768)
def binomial_bounds(count, total):
    lower = float(beta.ppf(0.05, count, total - count + 1)) if count else 0.0
    upper = float(beta.isf(0.05, count + 1, total - count)) if count < total else 1.0
    return lower, upper


def rate_record(values, q):
    count = int(np.count_nonzero(values))
    total = len(values)
    lower, upper = binomial_bounds(count, total)
    status = "within_fixed_bank_bound" if upper <= q else "above_fixed_bank_bound" if lower > q else "inconclusive"
    return {
        "count": count,
        "n": total,
        "rate": count / total,
        "lower95": lower,
        "upper95": upper,
        "fixed_bank_status": status,
    }


def get_kernels():
    import kernels

    return kernels


def api_call(reference, paths, window, folder, name):
    folder.mkdir(exist_ok=True, parents=True)
    ref_path, input_path, output_path = (folder / f"{name}-{part}" for part in ("ref.npy", "paths.npy", "api.json"))
    np.save(ref_path, reference, allow_pickle=False)
    np.save(input_path, paths, allow_pickle=False)
    executable = CODE / "experiments" / "E05-fleet-policies" / ".venv" / "Scripts" / "python.exe"
    command = [
        str(executable),
        "-B",
        "-X",
        "utf8",
        str(ROOT / "native.py"),
        "--reference",
        str(ref_path),
        "--paths",
        str(input_path),
        "--window",
        str(window),
        "--output",
        str(output_path),
    ]
    completed = subprocess.run(command, check=False, capture_output=True, text=True, encoding="utf-8", timeout=180)
    (folder / f"{name}-api.log").write_text(completed.stdout + completed.stderr, encoding="utf-8")
    if completed.returncode:
        raise RuntimeError(f"native API failed: {completed.stderr[-1500:]}")
    return json.loads(output_path.read_text(encoding="utf-8"))


def parity(folder):
    kernel = get_kernels()
    fits, records = {}, []
    for cohort in CONFIG["cohorts"]:
        for law in CONFIG["laws"]:
            reference = kernel.generate(law, 1, CONFIG["reference_size"], seed(cohort, law, "score_fit"))[0]
            toy = kernel.generate(law, 6, CONFIG["horizon"], seed(cohort, law, "parity"))
            toy[0] = 0.0
            toy[1] = 1.0
            toy[2, ::7] = 0.0
            toy[3, :4] = np.nan  # eligible missing chunk: 20/24
            toy[4, :5] = np.nan  # unavailable chunk: 19/24, never a complete-empty path
            result = api_call(reference, toy, CONFIG["window"], folder, f"{cohort}-{law}")
            if result["versions"] != CONFIG["versions"]:
                raise AssertionError(f"wrong native versions: {result['versions']}")
            expected = kernel.native_scores(reference, toy, CONFIG["window"])
            actual = np.asarray(result["scores"], dtype=float)
            if not np.array_equal(np.isnan(expected), np.isnan(actual)):
                raise AssertionError("native eligibility/missing-mask parity failed")
            error = float(np.nanmax(np.abs(expected - actual)))
            if error > 1e-12:
                raise AssertionError(f"native score parity failed: {error}")
            upper, lower = float(result["upper"]), float(result["lower"])
            flags = np.stack([actual[:, :, 0] >= 0.1, actual[:, :, 1] > upper], axis=-1)
            if not np.array_equal(flags, np.asarray(result["native_flags_upper"])):
                raise AssertionError("native flag parity failed")
            fits[(cohort, law)] = (reference, upper, lower)
            records.append(
                {
                    "cohort": cohort,
                    "law": law,
                    "max_error": error,
                    "versions": result["versions"],
                    "upper": upper,
                    "lower": lower,
                    "reference_sha256": hashlib.sha256(reference.tobytes()).hexdigest(),
                    "timing": result["timing"],
                    "reference_chunking": result["reference_chunking"],
                    "library_flags": result["library_flags"],
                    "api_alert_fixtures": result["api_alert_fixtures"],
                }
            )
    json_write(folder / "parity.json", records)
    return fits


def smoke(fits):
    kernel = get_kernels()
    timing = []
    for law in ("iid_gaussian", "ar_t3", "garch"):
        ref = fits[(0, law)][0]
        start = time.perf_counter()
        toy = kernel.generate(law, 256, CONFIG["horizon"], seed(0, law, "smoke"))
        scores = kernel.native_scores(ref, toy, CONFIG["window"])
        elapsed = time.perf_counter() - start
        if scores.shape != (256, 4, 2) or not np.isfinite(scores).all():
            raise AssertionError("smoke shape/completeness failure")
        timing.append({"law": law, "paths": 256, "hot_seconds": elapsed})
    return timing


def semantic_fixtures():
    kernel = get_kernels()
    rng = np.random.default_rng(140147)
    x, residual = rng.normal(size=(2, 96))
    prediction = x
    target = prediction + residual
    shifted_x = x + 2
    shifted_target = shifted_x + residual
    if not np.allclose(target - prediction, shifted_target - shifted_x, atol=1e-15, rtol=0):
        raise AssertionError("covariate fixture altered forecast errors")
    # f(X)=0: Y=X versus Y=-X changes P(Y|X) but leaves |error|
    # exactly unchanged, including at the same individual observations.
    if not np.array_equal(np.abs(x), np.abs(-x)):
        raise AssertionError("concept-without-loss fixture failed")
    reference = rng.normal(size=2048)
    a = kernel.native_scores(reference, x[None, :], 24)
    b = kernel.native_scores(reference, -x[None, :], 24)
    if not np.array_equal(a, b):
        raise AssertionError("loss-preserving concept change altered score")
    return {
        "covariate_shift_same_error": True,
        "concept_change_same_absolute_loss_and_scores": True,
        "concept_change_increased_loss": float(np.abs(3 * x).mean()) > float(np.abs(x).mean()),
        "interpretation": "loss-channel sensitivity is not universal concept drift identification",
    }


def summarize_cell(cohort, law, reference, upper, lower, folder, deadline):
    kernel = get_kernels()
    h, w = CONFIG["horizon"], CONFIG["window"]
    banks = []
    models = []
    fit = kernel.fit_ar(reference)
    started = time.perf_counter()
    for bank in range(CONFIG["banks"]):
        checked_deadline(deadline)
        paths = kernel.generate(law, max(CONFIG["sizes"]), h, seed(cohort, law, "bank", bank))
        banks.append(kernel.native_scores(reference, paths, w))
        simulated = kernel.simulate_model(CONFIG["model_paths"], h, seed(cohort, law, "model", bank), **fit)
        models.append(kernel.native_scores(reference, simulated, w))
    bank_scores, model_scores = np.asarray(banks), np.asarray(models)
    bank_seconds = time.perf_counter() - started
    checked_deadline(deadline)
    start = time.perf_counter()
    null_scores = kernel.native_scores(
        reference, kernel.generate(law, CONFIG["null_paths"], h, seed(cohort, law, "audit")), w
    )
    paired = kernel.generate(law, CONFIG["alternative_paths"], h, seed(cohort, law, "alternative"))
    alternatives = np.asarray(
        [
            kernel.native_scores(reference, kernel.transform(paired, mode, seed(cohort, law, "alternative", i + 1)), w)
            for i, mode in enumerate(CONFIG["alternatives"])
        ]
    )
    score_seconds = time.perf_counter() - start
    from annotations import annotate_paths

    json_write(
        folder / f"annotations-{cohort}-{law}.json",
        {
            "basis": "iid_independent_complete_synthetic_paths",
            "bank": 0,
            "m": max(CONFIG["sizes"]),
            "scope_records": {
                scope: annotate_paths(null_scores[:8], bank_scores[0], upper, scope=scope, delta=CONFIG["delta"])
                for scope in CONFIG["scopes"]
            },
        },
    )
    np.savez_compressed(
        folder / f"scores-{cohort}-{law}.npz",
        reference=reference,
        bank=bank_scores,
        model=model_scores,
        null=null_scores,
        alternatives=alternatives,
        native_upper=upper,
        native_lower=lower,
    )
    checked_deadline(deadline)
    rows = analyze_scores(cohort, law, bank_scores, model_scores, null_scores, alternatives, upper, lower)
    csv_write(folder / f"rates-{cohort}-{law}.csv", rows)
    timing = {
        "cohort": cohort,
        "law": law,
        "fitted_model": fit,
        "bank_and_model_kernel_seconds": bank_seconds,
        "audit_and_alternative_kernel_seconds": score_seconds,
        "bank_array_bytes": int(bank_scores.nbytes),
        "model_array_bytes": int(model_scores.nbytes),
        "audit_array_bytes": int(null_scores.nbytes),
    }
    json_write(folder / f"cost-{cohort}-{law}.json", timing)
    return rows, timing


def analyze_scores(cohort, law, bank_scores, model_scores, null_scores, alternatives, upper, lower):
    rows = []
    for detector, name in enumerate(("evidently_w1", "nannyml_mae")):
        native_threshold = 0.1 if detector == 0 else upper
        data = {
            "null": null_scores[:, :, detector],
            **{mode: alternatives[i, :, :, detector] for i, mode in enumerate(CONFIG["alternatives"])},
        }
        for k in CONFIG["fleets"]:
            q = CONFIG["alpha"] / k
            for mode, score in data.items():
                original = score >= native_threshold if detector == 0 else score > native_threshold
                decisions = {"native_upper": original}
                if detector == 1:
                    decisions["native_two_sided"] = original | (score < lower)
                for method, hits in decisions.items():
                    cross = np.where(hits.any(axis=1), hits.argmax(axis=1), -1)
                    rows.append(make_row(cohort, law, name, "native", 0, -1, k, method, mode, cross, None, None))
        for scope in CONFIG["scopes"]:
            null_max = maxima(data["null"], native_threshold, scope, inclusive=detector == 0)
            for bank in range(CONFIG["banks"]):
                for m in CONFIG["sizes"]:
                    calibration_max = maxima(
                        bank_scores[bank, :m, :, detector], native_threshold, scope, inclusive=detector == 0
                    )
                    model_max = maxima(
                        model_scores[bank, :, :, detector], native_threshold, scope, inclusive=detector == 0
                    )
                    for k in CONFIG["fleets"]:
                        q = CONFIG["alpha"] / k
                        previous = None
                        for method in CONFIG["methods"]:
                            cut, floor = cutoff(model_max if method == "model_replay" else calibration_max, q, method)
                            null_release = null_max > cut
                            for mode, score in data.items():
                                cross = first_crossings(score, cut, native_threshold, scope, inclusive=detector == 0)
                                if mode == "null" and not np.array_equal(cross >= 0, null_release):
                                    raise AssertionError("period maximum/first-crossing mismatch")
                                if method == "period_rank" and mode == "null":
                                    previous = cross.copy()
                                if (
                                    method == "simple_threshold"
                                    and mode == "null"
                                    and not np.array_equal(previous, cross)
                                ):
                                    raise AssertionError("rank/simple-threshold equivalence failure")
                                rows.append(
                                    make_row(cohort, law, name, scope, m, bank, k, method, mode, cross, cut, floor)
                                )
    return rows


def make_row(cohort, law, name, scope, m, bank, k, method, mode, cross, cut, floor):
    q = CONFIG["alpha"] / k
    row = {
        "cohort": cohort,
        "law": law,
        "detector": name,
        "scope": scope,
        "m": m,
        "bank": bank,
        "K": k,
        "q": q,
        "method": method,
        "scenario": mode,
        "threshold": "inf"
        if cut is not None and math.isinf(cut) and cut > 0
        else "-inf"
        if cut is not None and math.isinf(cut)
        else cut,
        "grid_floor": floor,
        "reachable_grid": None if floor is None else floor <= q,
        "model_based": method == "model_replay",
        "decision_status": "unreachable"
        if cut == math.inf
        else "native_not_budget_calibrated"
        if cut is None
        else "reachable",
        "empirical_bank_periods": 0 if method.startswith("native") or method == "model_replay" else m,
        "simulated_bank_paths": CONFIG["model_paths"] if method == "model_replay" else 0,
    }
    row.update(rate_record(cross >= 0, q))
    row["EV_homogeneous"] = k * row["rate"]
    row["EV_upper95"] = k * row["upper95"]
    row["early"] = int(np.count_nonzero((cross >= 0) & (cross < 2))) if mode != "null" else 0
    row["post_change"] = int(np.count_nonzero(cross >= 2)) if mode != "null" else 0
    row["median_delay_ticks_among_post_change"] = (
        float(np.median((cross[cross >= 2] + 1) * 24 - 48)) if mode != "null" and np.any(cross >= 2) else None
    )
    row["inference"] = "conditional_fixed_bank_local_CI" if mode == "null" else "alternative_CI_not_null_test"
    return row


def panels(cohort, fits, folder, deadline):
    kernel = get_kernels()
    law = "ar_gaussian"
    reference, upper, _ = fits[(cohort, law)]
    n, h, maximum_k = CONFIG["panel_paths"], CONFIG["horizon"], max(CONFIG["fleets"])
    common = kernel.generate(law, n, h, seed(cohort, law, "panel", 0))
    individual = kernel.generate(law, n * maximum_k, h, seed(cohort, law, "panel", 1)).reshape(n, maximum_k, h)
    residual = math.sqrt(CONFIG["rho"]) * common[:, None, :] + math.sqrt(1 - CONFIG["rho"]) * individual
    baseline = kernel.native_scores(reference, residual.reshape(-1, h), CONFIG["window"]).reshape(n, maximum_k, 4, 2)
    saved = np.load(folder / f"scores-{cohort}-{law}.npz", allow_pickle=False)
    rows = []
    for k in CONFIG["fleets"]:
        checked_deadline(deadline)
        for fraction in (0.0, 0.1, 0.5):
            changed = min(k, max(1, math.ceil(k * fraction))) if fraction else 0
            scores = baseline[:, :k].copy()
            if changed:
                alt = residual[:, :changed].copy()
                alt[:, :, h // 2 :] += 1.0
                scores[:, :changed] = kernel.native_scores(reference, alt.reshape(-1, h), CONFIG["window"]).reshape(
                    n, changed, 4, 2
                )
            assert np.array_equal(scores[:, changed:], baseline[:, changed:k])
            for d, name in enumerate(("evidently_w1", "nannyml_mae")):
                native_threshold = 0.1 if d == 0 else upper
                for scope in CONFIG["scopes"]:
                    values = scores[:, :, :, d].reshape(n * k, 4)
                    for method in ("native_upper", *CONFIG["methods"]):
                        if method == "native_upper":
                            hit = values >= native_threshold if d == 0 else values > native_threshold
                            flags = hit.any(axis=1).reshape(n, k)
                        else:
                            source = (
                                saved["model"][0, :, :, d] if method == "model_replay" else saved["bank"][0, :, :, d]
                            )
                            cut, _ = cutoff(
                                maxima(source, native_threshold, scope, inclusive=d == 0), CONFIG["alpha"] / k, method
                            )
                            flags = (
                                first_crossings(values, cut, native_threshold, scope, inclusive=d == 0) >= 0
                            ).reshape(n, k)
                        v = flags[:, changed:].sum(axis=1)
                        ev, se = float(v.mean()), float(v.std(ddof=1) / math.sqrt(n))
                        rows.append(
                            {
                                "cohort": cohort,
                                "bank": 0,
                                "m": max(CONFIG["sizes"]),
                                "K": k,
                                "changed": changed,
                                "fraction": fraction,
                                "detector": name,
                                "scope": scope,
                                "method": method,
                                "panels": n,
                                "healthy_addresses": k - changed,
                                "mean_false_addresses": ev,
                                "panel_mean_lower95_normal_descriptive": max(0.0, ev - 1.96 * se),
                                "panel_mean_upper95_normal_descriptive": min(float(k - changed), ev + 1.96 * se),
                                "native_or_significant_detection_rate": float(flags[:, :changed].mean())
                                if changed
                                else None,
                                "healthy_scores_unchanged": True,
                            }
                        )
    csv_write(folder / f"panels-{cohort}.csv", rows)
    saved.close()
    return rows


def operating_grid():
    rows = []
    n = CONFIG["null_paths"]
    for k in CONFIG["fleets"]:
        q = CONFIG["alpha"] / k
        counts = np.arange(n + 1)
        acceptable = counts[binom.cdf(counts, n, q) <= 0.05]
        rejected = counts[binom.sf(counts - 1, n, q) < 0.05]
        rows.append(
            {
                "K": k,
                "q": q,
                "n": n,
                "maximum_count_for_upper95_le_q": int(acceptable[-1]) if len(acceptable) else None,
                "minimum_count_for_lower95_gt_q": int(rejected[0]) if len(rejected) else None,
                "rank_floors": {str(m): 1 / (m + 1) for m in CONFIG["sizes"]},
            }
        )
    return rows


def development_gate(folder):
    executable = CODE / "experiments" / "E05-fleet-policies" / ".venv" / "Scripts" / "python.exe"
    output = folder / "real-development.json"
    command = [
        str(executable),
        "-B",
        "-X",
        "utf8",
        str(ROOT / "native.py"),
        "--real-development",
        "--output",
        str(output),
    ]
    completed = subprocess.run(command, check=False, capture_output=True, text=True, encoding="utf-8", timeout=180)
    (folder / "real-development.log").write_text(completed.stdout + completed.stderr, encoding="utf-8")
    if completed.returncode:
        raise RuntimeError(f"bounded historical API parity failed: {completed.stderr[-1500:]}")
    return json.loads(output.read_text(encoding="utf-8"))


def source_hashes():
    sources = {
        name: digest(ROOT / name)
        for name in (
            "README.md",
            "benchmark.py",
            "kernels.py",
            "native.py",
            "annotations.py",
            "test_benchmark.py",
            "test_kernels.py",
            "test_annotations.py",
        )
    }

    sources["../../fleetcal/period.py"] = digest(CODE / "fleetcal" / "period.py")
    return sources


def verify(folder):
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["config"] == CONFIG
    assert manifest["sources"] == source_hashes(), "source changed after freeze"
    for name, value in manifest["artifacts"].items():
        assert digest(folder / name) == value, name
    count = 0
    for cohort in CONFIG["cohorts"]:
        for law in CONFIG["laws"]:
            with np.load(folder / f"scores-{cohort}-{law}.npz", allow_pickle=False) as payload:
                expected = analyze_scores(
                    cohort,
                    law,
                    payload["bank"],
                    payload["model"],
                    payload["null"],
                    payload["alternatives"],
                    float(payload["native_upper"]),
                    float(payload["native_lower"]),
                )
                from annotations import annotate_paths

                journal = {
                    "basis": "iid_independent_complete_synthetic_paths",
                    "bank": 0,
                    "m": max(CONFIG["sizes"]),
                    "scope_records": {
                        scope: annotate_paths(
                            payload["null"][:8],
                            payload["bank"][0],
                            float(payload["native_upper"]),
                            scope=scope,
                            delta=CONFIG["delta"],
                        )
                        for scope in CONFIG["scopes"]
                    },
                }
                assert (folder / f"annotations-{cohort}-{law}.json").read_text(encoding="utf-8") == canonical(journal)
            with (folder / f"rates-{cohort}-{law}.csv").open(encoding="utf-8", newline="") as stream:
                actual = list(csv.DictReader(stream))
            assert len(expected) == len(actual)
            for a, b in zip(expected, actual, strict=True):
                assert all(str(v) == b[k] if v is not None else b[k] == "" for k, v in a.items())
            count += len(actual)
    print(f"Verified source/artifact hashes and deterministically recomputed {count} result rows.")
    return count


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args(argv)
    folder = ROOT / "results"
    if args.verify:
        verify(folder)
        return
    if not args.all:
        parser.error("specify --all or --verify")
    if folder.exists() and any(folder.iterdir()):
        raise RuntimeError("results must be empty; refuse to mix or overwrite previous artifacts")
    folder.mkdir(exist_ok=True)
    receipt = folder / "run-receipt.json"
    if receipt.exists():
        raise RuntimeError("run receipt already exists; use --verify, do not overwrite or retry an audit")
    json_write(receipt, {"state": "preflight", "config": CONFIG})
    try:
        json_write(folder / "preflight-sources.json", source_hashes())
        json_write(folder / "operating-grid.json", operating_grid())
        fits = parity(folder / "parity")
        development_gate(folder)
        timings = smoke(fits)
        json_write(folder / "smoke.json", timings)
        json_write(folder / "semantics.json", semantic_fixtures())
        # Conservative forecast: score kernels for all explicit bank/model,
        # audit, alternatives and panel paths, plus a fivefold overhead margin.
        paths = 2 * 4 * (16 * (1999 + 4095) + 40000 + 5 * 1000) + 2 * 2000 * 100 * 2
        forecast = max(t["hot_seconds"] / t["paths"] for t in timings) * paths * 5
        if forecast > CONFIG["compute_seconds"]:
            raise TimeoutError(f"preflight projected {forecast:.1f}s exceeds 1200s; audit not opened")
        frozen = {
            "config": CONFIG,
            "sources": source_hashes(),
            "projected_seconds": forecast,
            "environment": {
                "python": sys.version,
                "platform": platform.platform(),
                "packages": {name: importlib.metadata.version(name) for name in ("numpy", "scipy", "numba", "psutil")},
            },
            "command": sys.argv,
        }
        json_write(folder / "freeze.json", frozen)
        started = time.perf_counter()
        deadline = started + CONFIG["compute_seconds"]
        json_write(receipt, {"state": "running", **frozen})
        costs = []
        for cohort in CONFIG["cohorts"]:
            for law in CONFIG["laws"]:
                checked_deadline(deadline)
                ref, upper, lower = fits[(cohort, law)]
                rows, cost = summarize_cell(cohort, law, ref, upper, lower, folder, deadline)
                costs.append(cost)
                json_write(
                    folder / "checkpoint.json",
                    {"completed_cells": costs, "elapsed_seconds": time.perf_counter() - started, "resumable": False},
                )
                print(cohort, law, len(rows), f"elapsed={time.perf_counter() - started:.2f}s", flush=True)
            panels(cohort, fits, folder, deadline)
        checked_deadline(deadline)
        elapsed = time.perf_counter() - started
        json_write(folder / "costs.json", costs)
        assert source_hashes() == frozen["sources"], "source changed during confirm"
        artifacts = {
            p.relative_to(folder).as_posix(): digest(p)
            for p in folder.rglob("*")
            if p.is_file() and p.name not in ("manifest.json", "run-receipt.json")
        }
        manifest = {**frozen, "artifacts": artifacts}
        json_write(folder / "manifest.json", manifest)
        json_write(
            receipt,
            {
                "state": "complete",
                "compute_seconds": elapsed,
                "peak_working_set_bytes": psutil.Process().memory_info().peak_wset,
                "manifest_sha256": digest(folder / "manifest.json"),
            },
        )
        verify(folder)
    except Exception as error:
        json_write(
            receipt,
            {"state": "STOP", "error_type": type(error).__name__, "reason": str(error), "no_retry_after_audit": True},
        )
        raise


if __name__ == "__main__":
    main()
