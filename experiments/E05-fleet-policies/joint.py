"""Fit a low-cost joint null and reuse the same preprocessing throughout a panel replay."""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from panels import generate_panel, panel_scores, ref_standardize, sample_panel_mask


@dataclass(frozen=True)
class JointNull:
    phi: np.ndarray
    alpha: np.ndarray
    beta: np.ndarray
    loadings: np.ndarray
    location: np.ndarray
    scale: np.ndarray
    df: float

    def sample(self, rng, hours):
        errors = generate_panel(rng, hours, self.phi, self.alpha, self.beta, self.loadings, self.df)
        return self.location + self.scale * errors


def fit_joint(reference, fit_individual):
    """Estimate one joint factor by the correlation matrix of available signed errors."""
    fitted = [fit_individual(reference[:, model], garch=True) for model in range(reference.shape[1])]
    correlation = pd.DataFrame(reference).corr(min_periods=128).fillna(0).to_numpy(copy=True)
    np.fill_diagonal(correlation, 1)
    eigenvalues, basis = np.linalg.eigh(correlation)
    loadings = np.clip(basis[:, -1] * np.sqrt(max(eigenvalues[-1] - 1, 0)), -0.95, 0.95)
    return JointNull(
        phi=np.array([np.clip(item.ar[0], -0.98, 0.98) if len(item.ar) else 0 for item in fitted]),
        alpha=np.array([item.volatility[1] for item in fitted]),
        beta=np.array([item.volatility[2] for item in fitted]),
        loadings=loadings,
        location=np.nanmean(reference, axis=0),
        scale=np.nanstd(reference, axis=0),
        df=float(np.median([item.innovation_df for item in fitted])),
    )


def full_days(mask, phase):
    offset = (-phase) % 24
    count = (len(mask) - offset) // 24
    if count < 3:
        raise ValueError("Expected at least three full UTC mask days in the reference")
    return mask[offset : offset + count * 24].reshape(count, 24, mask.shape[1])


def traces(reference, monitor, score, minimum):
    raw, raw_period, common_ref, common_period = panel_scores(reference, monitor, minimum, center_panel=False)
    _, centered_period = ref_standardize(raw - common_ref[:, None], raw_period - common_period[:, None])
    common_spread = np.nanstd(common_ref)
    if not np.isfinite(common_spread) or common_spread <= 0:
        raise ValueError("Common signal needs an available reference")
    common_z = (common_period - np.nanmean(common_ref)) / common_spread
    local = np.stack(
        [np.column_stack([score(series) for series in panel.T]) for panel in [raw_period, centered_period]]
    )
    return local, score(common_z)


def bootstrap_joint(rng, joint, reference_mask, phase, horizon, reps, minimum, score):
    """Generate healthy panels from the fitted model and reapply reference statistics."""
    n, k = reference_mask.shape
    mask_days = full_days(reference_mask, phase)
    local_maxima = np.empty((reps, 2, k))
    global_maxima = np.empty(reps)
    for index in range(reps):
        monitor_mask = sample_panel_mask(rng, mask_days, horizon, (n + phase) % 24)
        reference = np.where(reference_mask, joint.sample(rng, n), np.nan)
        monitor = np.where(monitor_mask, joint.sample(rng, horizon), np.nan)
        local, common = traces(reference, monitor, score, minimum)
        local_maxima[index] = local.max(axis=1)
        global_maxima[index] = common.max()
    return np.sort(local_maxima, axis=0), np.sort(global_maxima)


def thresholds(maxima, q):
    rank = np.searchsorted(np.arange(1, len(maxima) + 1) / (len(maxima) + 1), q, side="right")
    return maxima[-rank] if rank else np.full(maxima.shape[1:], np.inf)


def first_hits(values, cutoff):
    crossed = values > cutoff
    return np.where(crossed.any(axis=-2), crossed.argmax(axis=-2), values.shape[-2])
