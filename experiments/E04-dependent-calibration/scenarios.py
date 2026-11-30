"""Synthetic signed residuals with explicit healthy variation and injected changes."""

import numba as nb
import numpy as np
from scipy.signal import lfilter


@nb.njit(cache=True)
def variance_regimes(uniforms, probability, ratio, initial):
    weights = np.empty(len(uniforms))
    active = initial
    for i in range(len(uniforms)):
        if uniforms[i] < probability:
            active = not active
        weights[i] = ratio if active else 1.0
    return weights / np.sqrt((1.0 + ratio**2) / 2)


@nb.njit(cache=True)
def garch_innovations(innovations, alpha, beta):
    omega = 1 - alpha - beta
    variance = 1.0
    for hour in range(len(innovations)):
        innovations[hour] *= np.sqrt(variance)
        variance = omega + alpha * innovations[hour] ** 2 + beta * variance
    return innovations


def synthetic_series(rng, config, n, h, phase, alternative):
    burn = config.get("burn", 350)
    total = burn + n + h
    df = config["df"]
    if df:
        innovation = rng.standard_t(df, size=total) * np.sqrt((df - 2) / df)
    else:
        innovation = rng.standard_normal(total)
    if "garch_alpha" in config:
        innovation = garch_innovations(innovation, config["garch_alpha"], config["garch_beta"])

    volatility = config.get("volatility_ratio", 1.0)
    if volatility != 1.0:
        innovation *= variance_regimes(
            rng.random(total), config["volatility_transition"], volatility, bool(rng.integers(2))
        )
    phi = config["phi"]
    main = lfilter([np.sqrt(1 - phi**2)], [1, -phi], innovation)[burn:]
    slow = config.get("slow_share", 0.0)
    if slow:
        slow_phi = config["slow_phi"]
        component = lfilter([np.sqrt(1 - slow_phi**2)], [1, -slow_phi], rng.standard_normal(total))[burn:]
        main = np.sqrt(1 - slow) * main + np.sqrt(slow) * component

    clock = (phase + np.arange(n + h)) * (np.pi / 12)
    center = config.get("location", 0.0) + config.get("daily_location", 0.0) * np.sin(clock)
    scale = np.exp(config.get("daily_log_scale", 0.0) * np.cos(clock))
    variation = main * scale
    tau = int(alternative.get("tau", h))
    index = n + tau
    delta = float(alternative.get("magnitude", 0.0))
    change = alternative["kind"]
    if change == "scale":
        variation[index:] *= delta
    elif change == "shift":
        variation[index:] += delta
    elif change == "ramp":
        rise = int(alternative["rise"])
        variation[index:] += delta * np.minimum(1.0, np.arange(1, h - tau + 1) / rise)
    elif change == "cyclic":
        period = int(alternative["period"])
        variation[index:] += delta * np.sin(2 * np.pi * np.arange(h - tau) / period)
    elif change == "pulse":
        variation[index : index + int(alternative["length"])] += delta
    elif change != "null":
        raise ValueError(f"Unknown alternative: {change}")
    observed = (center + variation) * config.get("unit_sd", 1.0)
    return observed[:n], observed[n:]


def sample_mask(rng, bank, length, phase):
    """Choose independent UTC-aligned days from a frozen historical mask bank."""
    if bank is None:
        return np.ones(length, dtype=bool)
    if bank.shape[1] != 24:
        raise ValueError("Mask bank must contain complete UTC calendar days")
    days = (length + phase + 23) // 24
    sampled = bank[rng.integers(len(bank), size=days)].ravel()
    return sampled[phase : phase + length].copy()
