"""One causal marginal forecaster for all numeric archives and one supervised task."""

import warnings

import numpy as np
from numba import njit
from scipy.spatial import cKDTree


@njit
def scores(symbols, warm):
    rows, channels = symbols.shape
    result = np.full((rows - warm, 2), np.nan)
    fixed = np.zeros((channels, 4))
    for j in range(channels):
        count = 0
        for i in range(warm):
            z = symbols[i, j]
            if z >= 0:
                fixed[j, z] += 1
                count += 1
        if not count:
            raise ValueError("untrained feature")
        fixed[j] /= count
    rolling = fixed.copy()
    for i in range(warm, rows):
        f = a = 0.0
        count = 0
        for j in range(channels):
            z = symbols[i, j]
            if z < 0:
                continue
            count += 1
            for b in range(4):
                label = 1.0 if b == z else 0.0
                f += (fixed[j, b] - label) ** 2
                a += (rolling[j, b] - label) ** 2
                rolling[j, b] += (label - rolling[j, b]) / 24
        if count:
            result[i - warm, 0] = f / (2 * count)
            result[i - warm, 1] = a / (2 * count)
    return result


def numeric(values, block):
    n = len(values) // block
    x = np.where(np.isfinite(values), values, np.nan)
    if block > 1:
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message="All-NaN slice encountered", category=RuntimeWarning)
            x = np.nanmedian(x[: n * block].reshape(n, block, -1), axis=1)
    warm = max(8, min(256, n // 10))
    if warm >= n:
        raise ValueError("too short to forecast")
    keep = np.sum(np.isfinite(x[:warm]), axis=0) >= max(4, (warm + 1) // 2)
    cols = np.flatnonzero(keep)
    symbols = np.full((n, len(cols)), -1, dtype=np.int8)
    for j, col in enumerate(cols):
        raw = x[:, col]
        ref = np.sort(raw[:warm][np.isfinite(raw[:warm])])
        available = np.isfinite(raw)
        v = raw[available]
        mid = ref.searchsorted(v, "left") + ref.searchsorted(v, "right")
        symbols[available, j] = np.minimum(3, 2 * mid // len(ref))
    losses = scores(symbols, warm)
    valid = np.isfinite(losses).all(axis=1)
    clock = (np.arange(warm, n) + 1) * block - 1
    meta = {
        "warmup": warm,
        "columns": cols.tolist(),
        "skipped": int((~valid).sum()),
        "block_length": block,
        "trailing": len(values) % block,
    }
    return clock[valid], np.clip(losses[valid], 0, 1), n - warm, meta


def classifier(data):
    warm = 2048
    raw = data[:, :-1]
    classes = np.array([2, 3, 4, 5, 11, 12])
    y = classes.searchsorted(data[:, -1])
    assert np.array_equal(classes[y], data[:, -1])
    train = raw[:warm]
    sigma = train.std(axis=0)
    x = (raw - train.mean(axis=0)) / np.where(sigma > 0, sigma, 1)
    ref = cKDTree(x[:warm])
    target = np.eye(len(classes))[y]
    losses = np.zeros((len(data) - warm, 2))
    hits = np.zeros(2, dtype=int)
    for start in range(warm, len(x), 128):
        stop = min(start + 128, len(x))
        current = x[start:stop]
        control = cKDTree(x[start - warm : start])
        for j, (tree, offset) in enumerate(((ref, 0), (control, start - warm))):
            _, idx = tree.query(current, k=5, workers=1)
            pred = target[idx + offset].mean(axis=1)
            hits[j] += int((np.argmax(pred, axis=1) == y[start:stop]).sum())
            losses[start - warm : stop - warm, j] = 0.5 * np.square(pred - target[start:stop]).sum(axis=1)
    return (
        np.arange(warm, len(data)),
        losses,
        len(losses),
        {
            "warmup": warm,
            "accuracy": (hits / len(losses)).tolist(),
            "classes": classes.tolist(),
            "block_length": 1,
            "skipped": 0,
        },
    )
