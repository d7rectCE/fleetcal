"""Simulate dependent turbine errors and transform a whole observed panel."""

import numba as nb
import numpy as np
from scipy.signal import lfilter


@nb.njit(cache=True)
def apply_volatility(innovations, alpha, beta):
    hours, models = innovations.shape
    shocks = np.empty_like(innovations)
    for model in range(models):
        omega = 1 - alpha[model] - beta[model]
        variance = 1.0
        for hour in range(hours):
            shock = np.sqrt(variance) * innovations[hour, model]
            shocks[hour, model] = shock
            variance = omega + alpha[model] * shock**2 + beta[model] * variance
    return shocks


def generate_panel(rng, total, phi, alpha, beta, loadings, df, *, burn=350):
    """Render a stationary signed panel with common Gaussian shocks and t-tail dependence."""
    phi, alpha, beta, loadings = (np.asarray(series, dtype=float) for series in (phi, alpha, beta, loadings))
    if not (phi.shape == alpha.shape == beta.shape == loadings.shape) or phi.ndim != 1:
        raise ValueError("Specify one coefficient of each kind per model")
    if not np.all((np.abs(phi) < 1) & (alpha >= 0) & (beta >= 0) & (alpha + beta < 1) & (np.abs(loadings) <= 1)):
        raise ValueError("Expected stationary AR/GARCH coefficients and loadings in [-1, 1]")
    models = len(phi)
    count = total + burn
    common = rng.standard_normal((count, 1))
    individual = rng.standard_normal((count, models))
    gaussian = common * loadings + individual * np.sqrt(1 - loadings**2)
    if df:
        if df <= 2:
            raise ValueError("The t innovations require finite variance")
        chi_square = rng.chisquare(df, size=(count, 1))
        gaussian *= np.sqrt((df - 2) / chi_square)
    innovations = apply_volatility(gaussian, alpha, beta)
    panel = np.empty((total, models))
    for model, coefficient in enumerate(phi):
        series = lfilter([np.sqrt(1 - coefficient**2)], [1.0, -coefficient], innovations[:, model])
        panel[:, model] = series[burn:]
    return panel


def sample_panel_mask(rng, daily_masks, horizon, phase):
    """Sample calendar days jointly and preserve within-day availability dependence."""
    if daily_masks.ndim != 3 or daily_masks.shape[1] != 24 or len(daily_masks) == 0:
        raise ValueError("Expected a nonempty mask bank of shape (days, 24, turbines)")
    days = (horizon + phase + 23) // 24
    selected = rng.integers(len(daily_masks), size=days)
    return daily_masks[selected].reshape(days * 24, daily_masks.shape[2])[phase : phase + horizon].copy()


def add_scale_shift(signed, changed, instant, magnitude, healthy_location=0):
    """Change dispersion about the predeclared healthy location of selected models."""
    result = np.array(signed, copy=True)
    changed = np.asarray(changed, dtype=bool)
    if changed.shape != (result.shape[1],) or not 0 <= instant <= len(result) or magnitude <= 0:
        raise ValueError("Invalid panel alternative")
    location = np.broadcast_to(healthy_location, result.shape)
    center = location[instant:, changed]
    result[instant:, changed] = center + magnitude * (result[instant:, changed] - center)
    return result


def ref_standardize(reference, monitor):
    location = np.nanmean(reference, axis=0)
    scale = np.nanstd(reference, axis=0)
    if not np.all(np.isfinite(location) & np.isfinite(scale) & (scale > 1e-12)):
        raise ValueError("Each monitored model needs a varying reference loss")
    return (reference - location) / scale, (monitor - location) / scale


def panel_median(values, minimum):
    available = np.isfinite(values).sum(axis=1) >= minimum
    median = np.full(len(values), np.nan)
    median[available] = np.nanmedian(values[available], axis=1)
    return median


def panel_scores(reference, monitor, minimum, *, center_panel):
    """Use fixed model-specific reference scales and optionally remove the current panel median."""
    if reference.ndim != 2 or monitor.ndim != 2 or reference.shape[1] != monitor.shape[1]:
        raise ValueError("Reference and monitoring must have the same ordered models")
    if not 1 <= minimum <= reference.shape[1]:
        raise ValueError("Unexpected minimum number of available models")
    ref, period = ref_standardize(np.abs(reference), np.abs(monitor))
    common_ref = panel_median(ref, minimum)
    common_period = panel_median(period, minimum)
    if center_panel:
        ref, period = ref_standardize(ref - common_ref[:, None], period - common_period[:, None])
    return ref, period, common_ref, common_period
