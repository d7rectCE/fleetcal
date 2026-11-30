"""Small, explicit p-value journals for complete E147 synthetic score paths."""

from __future__ import annotations

import numpy as np

from fleetcal.period import conditional_rank_bounds


def annotate_paths(scores, bank_scores, upper, *, scope, delta=0.05):
    if not np.isfinite(upper):
        raise ValueError("native upper threshold must be finite")
    if not np.isfinite(delta) or not 0 < delta < 1:
        raise ValueError("delta must be finite and strictly between zero and one")
    values = np.asarray(scores, dtype=float)
    bank = np.asarray(bank_scores, dtype=float)
    if values.ndim != 3 or bank.ndim != 3 or values.shape[1:] != bank.shape[1:] or values.shape[2] != 2:
        raise ValueError("expected matching complete (paths, chunks, two detectors) arrays")
    if not len(bank) or not np.isfinite(values).all() or not np.isfinite(bank).all():
        raise ValueError("incomplete synthetic paths cannot be empty candidate paths")
    if scope not in ("all_chunks", "native_flags"):
        raise ValueError("unknown score scope")
    m = len(bank)
    bounds = conditional_rank_bounds(m, delta)
    records = []
    for detector, name in enumerate(("evidently_w1", "nannyml_mae")):
        threshold = 0.1 if detector == 0 else upper
        native_bank = bank[:, :, detector] >= threshold if detector == 0 else bank[:, :, detector] > threshold
        maxima = (
            np.where(native_bank, bank[:, :, detector], -np.inf).max(axis=1)
            if scope == "native_flags"
            else bank[:, :, detector].max(axis=1)
        )
        for path, trajectory in enumerate(values[:, :, detector]):
            running = 1.0
            running_fixed = 1.0
            ticks = []
            for chunk, score in enumerate(trajectory):
                native = bool(score >= threshold if detector == 0 else score > threshold)
                eligible = scope == "all_chunks" or native
                count = int(np.count_nonzero(maxima >= score)) if eligible else None
                p = (1 + count) / (m + 1) if eligible else None
                fixed = float(bounds[count]) if eligible else None
                if eligible:
                    running = min(running, p)
                    running_fixed = min(running_fixed, fixed)
                ticks.append(
                    {
                        "chunk": chunk,
                        "score": float(score),
                        "native_flag": native,
                        "current_p_value": p,
                        "current_fixed_bank_p_value": fixed,
                        "running_min_p_value": running,
                        "running_min_fixed_bank_p_value": running_fixed,
                    }
                )
            records.append(
                {
                    "path": path,
                    "detector": name,
                    "scope": scope,
                    "reference_periods": m,
                    "marginal_basis": "exchangeable_complete_paths",
                    "fixed_bank_basis": "bates_simes_conditional_bound_with_probability_at_least_1_minus_delta_over_iid_bank",
                    "calibration_delta": delta,
                    "closed_period_p_value": running,
                    "closed_period_fixed_bank_p_value": running_fixed,
                    "ticks": ticks,
                }
            )
    return records
