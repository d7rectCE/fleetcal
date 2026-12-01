from __future__ import annotations

import numpy as np
from scipy.signal import lfilter
from scipy.stats import beta


def ar_paths(rng, shape, phi):
    innovations = rng.standard_normal(shape)
    innovations[..., 1:] *= np.sqrt(1 - phi * phi)
    return lfilter([1.0], [1.0, -phi], innovations, axis=-1)


def chunk_mae(paths, horizon, window):
    paths = np.asarray(paths, dtype=np.float64)
    if paths.ndim < 1 or paths.shape[-1] != horizon or horizon % window or not np.isfinite(paths).all():
        raise ValueError("a complete finite path is required")
    losses = np.abs(paths)
    return losses.reshape(*paths.shape[:-1], horizon // window, window).mean(axis=-1)


def fit_upper(paths, window, multiplier):
    size = paths.shape[-1]
    full = size // window * window
    chunks = chunk_mae(paths[..., :full], full, window)
    if full < size:
        tail = np.abs(paths[..., full:]).mean(axis=-1, keepdims=True)
        chunks = np.concatenate((chunks, tail), axis=-1)
    return chunks.mean(axis=-1) + multiplier * chunks.std(axis=-1, ddof=0)


def batch(config, generators, count, alternative=False):
    fit_rng, bank_rng, query_rng = generators
    horizon, window = config["horizon"], config["chunk_size"]
    fit = ar_paths(fit_rng, (count, config["fit_ticks"]), config["phi"])
    upper = fit_upper(fit, window, config["native_upper_multiplier"])
    bank = chunk_mae(
        ar_paths(bank_rng, (count, config["bank_paths"], horizon), config["phi"]),
        horizon,
        window,
    )
    bank_mae_mean_max = bank.mean(axis=-1).max(axis=-1)
    bank_flags_max = np.where(bank > upper[:, None, None], bank, -np.inf).max(axis=-1)
    base = ar_paths(query_rng, (count, horizon), config["phi"])
    base_mae = chunk_mae(base, horizon, window)
    query_mae = base_mae
    if alternative:
        changed = base.copy()
        change_offset = config["first_changed_tick"] - 1
        changed[:, change_offset:] += config["bias"]
        assert np.array_equal(changed[:, :change_offset], base[:, :change_offset])
        query_mae = chunk_mae(changed, horizon, window)
        assert np.array_equal(query_mae[:, : change_offset // window], base_mae[:, : change_offset // window])
    return {
        "upper": upper,
        "bank_flags_max": bank_flags_max,
        "bank_mae_mean_max": bank_mae_mean_max,
        "base_mae": base_mae,
        "query_mae": query_mae,
    }


def first_close(mask, window):
    return np.where(mask.any(axis=-1), (mask.argmax(axis=-1) + 1) * window, 0)


def decisions(data, query_field, config):
    query = data[query_field]
    native = query > data["upper"][:, None]
    bank = data["bank_flags_max"]
    q = config["alpha"] / config["primary_k"]
    floor = 1 / (bank.shape[-1] + 1)
    assert floor <= q < 2 * floor
    assert config["alpha"] / config["abstention_k"] < floor
    assert np.all(np.isneginf(bank) | (bank > data["upper"][:, None]))
    size = config["batch_repetitions"]
    exceed = np.concatenate(
        [
            (bank[offset : offset + size, :, None] >= query[offset : offset + size, None, :]).sum(axis=1)
            for offset in range(0, len(query), size)
        ]
    )
    ranks = (1 + exceed) / (bank.shape[-1] + 1)
    rank = native & (ranks <= q)
    threshold = native & (query > bank.max(axis=-1)[:, None])
    assert np.array_equal(rank, threshold)
    assert not np.any(rank & ~native)
    window = config["chunk_size"]
    rank_first = first_close(rank, window)
    threshold_first = first_close(threshold, window)
    assert np.array_equal(rank_first, threshold_first)
    mean_release = query.mean(axis=-1) > data["bank_mae_mean_max"]
    return {
        "native": first_close(native, window),
        "rank": rank_first,
        "threshold": threshold_first,
        "mean": np.where(mean_release, config["horizon"], 0),
    }


def clopper_pearson(successes, trials, confidence=0.95):
    lower = beta.ppf(1 - confidence, successes, trials - successes + 1) if successes else 0.0
    upper = beta.ppf(confidence, successes + 1, trials - successes) if successes != trials else 1.0
    return float(lower), float(upper)
