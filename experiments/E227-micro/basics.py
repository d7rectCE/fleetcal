"""Batch Gaussian two-sample diagnostics on the fixed 720-tick E225 grid.

Each method gets a separate Bonferroni correction for 100 addresses and
all five scales and their scheduled times. The pooled t test assumes
independent Gaussian observations and equal variances under its null.
The F test assumes independent Gaussian observations. Block averaging
does not guarantee independence. AR checks require the stated coefficient
and independent Gaussian innovations with equal variances under the null.
These checks do not certify calibration under dependence or heavy tails.
"""

import numpy as np
from scipy.special import fdtr, stdtr

HORIZON = 720
FLEET_SIZE = 100
WIDTHS = (16, 32, 64, 128, 256)
METHODS = ("t", "t_block4", "t_block8", "f", "ar05", "ar09")


def _prefix(values):
    return np.pad(np.cumsum(values, axis=1), ((0, 0), (1, 0)))


def _moments(values):
    changes = np.zeros_like(values, dtype=bool)
    changes[:, 1:] = values[:, 1:] != values[:, :-1]
    return _prefix(values), _prefix(values * values), _prefix(changes)


def _summary(moments, starts, n):
    sums, squares, changes = moments
    stops = starts + n
    total = sums[:, stops] - sums[:, starts]
    centered = squares[:, stops] - squares[:, starts] - total * total / n
    constant = changes[:, stops] == changes[:, starts + 1]
    return total / n, np.where(constant, 0, centered)


def _t(left, right, n):
    lm, ls = left
    rm, rs = right
    valid = (ls > 0) & (rs > 0)
    statistic = np.divide(
        np.abs(lm - rm),
        np.sqrt(np.where(valid, (ls + rs) / (n * (n - 1)), 1.0)),
    )
    return np.where(valid, 2 * stdtr(2 * n - 2, -statistic), 1.0)


def _f(left, right, n):
    ls, rs = left[1], right[1]
    valid = (ls > 0) & (rs > 0)
    ratio = np.divide(np.minimum(ls, rs), np.maximum(ls, rs), out=np.ones_like(ls), where=valid)
    return np.where(valid, 2 * fdtr(n - 1, n - 1, ratio), 1.0)


def _place(target, ends, p, penalty):
    target[:, ends] = np.minimum(target[:, ends], np.minimum(1, p * penalty))


def scores(x):
    """Return adjusted p-values, with array column zero corresponding to tick one."""
    x = np.asarray(x, dtype=np.float64)
    if x.ndim != 2 or x.shape[1] != HORIZON or not np.isfinite(x).all():
        raise ValueError(f"x must have shape (n, {HORIZON}) and contain only finite numbers")
    # Only center on the first observation. Never read a future extremum.
    x = x - x[:, :1]
    result = {name: np.ones(x.shape) for name in METHODS}
    raw = _moments(x)
    innovations = {key: _moments(x[:, 1:] - rho * x[:, :-1]) for key, rho in (("ar05", 0.5), ("ar09", 0.9))}
    groups = {}
    for block, offsets in ((4, (0,)), (8, (0, 4))):
        for offset in offsets:
            length = (HORIZON - offset) // block * block
            means = x[:, offset : offset + length].reshape(len(x), length // block, block).mean(axis=2)
            groups[block, offset] = _moments(means)

    for width in WIDTHS:
        starts = np.arange(0, HORIZON - 2 * width + 1, width // 4)
        ends = starts + 2 * width - 1
        penalty = len(WIDTHS) * len(ends) * FLEET_SIZE
        left, right = _summary(raw, starts, width), _summary(raw, starts + width, width)
        _place(result["t"], ends, _t(left, right, width), penalty)
        _place(result["f"], ends, _f(left, right, width), penalty)

        for block, key in ((4, "t_block4"), (8, "t_block8")):
            n = width // block
            for offset in np.unique(starts % block):
                mask = starts % block == offset
                first = (starts[mask] - offset) // block
                data = groups[block, offset]
                _place(result[key], ends[mask], _t(_summary(data, first, n), _summary(data, first + n, n), n), penalty)

        for key, data in innovations.items():
            n = width - 1
            # Difference at raw tick s+1 is stored at position s; no bridge.
            left, right = _summary(data, starts, n), _summary(data, starts + width, n)
            _place(result[key], ends, _t(left, right, n), penalty)
    return result
