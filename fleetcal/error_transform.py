"""Causal transformation of binary errors. Fitted probabilities are estimates."""

from dataclasses import dataclass

import numpy as np

PIT = ("pit1", "pit6", "factor", "full")
MODES = ("raw", "disjoint", "median", *PIT, "noise")


def _bits(values):
    x = np.asarray(values)
    if np.ma.isMaskedArray(values) or x.ndim != 1 or x.dtype.kind not in "iu" or not np.isin(x, [-1, 0, 1]).all():
        raise ValueError("use a 1D integer array of errors 0/1 or -1 for missing")
    return x.astype(np.int8)


def background(panel):
    """External rows only. A negative fraction denotes insufficient coverage."""
    x = np.asarray(panel)
    if (
        np.ma.isMaskedArray(panel)
        or x.ndim != 2
        or x.shape[0] != 34
        or x.dtype.kind not in "iu"
        or not np.isin(x, [-1, 0, 1]).all()
    ):
        raise ValueError("expected 34 external error rows with values -1/0/1")
    n = (x >= 0).sum(axis=0)
    return np.where(n >= 20, (x == 1).sum(axis=0) / np.maximum(1, n), -1.0)


def _vector(v, n, random=False):
    a = np.asarray(v)
    if a.shape != (n,) or np.ma.isMaskedArray(v) or a.dtype.kind not in "iuf":
        raise ValueError("expected an aligned numeric vector")
    valid = ((a >= 0) & (a < 1)) if random else ((a == -1) | ((a >= 0) & (a <= 1)))
    if not valid.all():
        raise ValueError("invalid uniform draw or external fraction")
    return a.astype(float)


def _context(x, external, mode, history=None):
    p = np.pad(x.astype(np.int16) + 1, (6, 0))
    if history is not None:
        p[:6] = history + 1
    prev = p[5:-1]
    memory = p[:-6] if mode in ("full", "pit6") else 0
    bins = (
        np.where(external < 0, 5, np.searchsorted([0.05, 0.15, 0.30, 0.50], external, side="right"))
        if mode in ("full", "factor")
        else 0
    )
    return prev, prev * 18 + memory * 6 + bins


def _encode(x, external, draws, mode, table, offset, history=None):
    if mode == "raw":
        return x.copy()
    if mode == "disjoint":
        return np.where((np.arange(x.size) + offset) % 12 < 6, x, -1).astype(np.int8)
    if mode == "median":
        return np.where(x < 0, -1, x ^ (external > 0.5)).astype(np.int8)
    if mode == "noise":
        u = draws
    else:
        p = table[_context(x, external, mode, history)[1]]
        u = np.where(x == 1, p * draws, p + (1 - p) * draws)
    # A draw below .06 forces 1, one at or above .66 forces 0.
    # In between, carry the last observed output. Start from Bernoulli(.15).
    mask = x >= 0
    z = u[mask]
    out = np.full(x.shape, -1, dtype=np.int8)
    if z.size:
        reset = (z < 0.06) | (z >= 0.66)
        reset[0] = True
        state = z < 0.06
        state[0] = z[0] < 0.15
        out[mask] = state[np.maximum.accumulate(np.where(reset, np.arange(z.size), 0))]
    return out


@dataclass(frozen=True)
class ErrorTransform:
    """One frozen table per address. Each transform call begins a new path."""

    mode: str
    probabilities: tuple[float, ...]

    def __post_init__(self):
        if self.mode not in MODES or len(self.probabilities) != (54 if self.mode in PIT else 0):
            raise ValueError("unknown mode or wrong table length")
        if not all(0 < p < 1 for p in self.probabilities):
            raise ValueError("conditional probabilities must be interior")

    @classmethod
    def fit(cls, errors, external, mode="full"):
        x = _bits(errors)
        ext = _vector(external, len(x))
        if mode not in PIT:
            return cls(mode, ())
        seen = x >= 0
        if not seen.any():
            raise ValueError("no training observations")
        prev, context = _context(x, ext, mode)
        base = (float((x == 1).sum()) + 0.5) / (seen.sum() + 1)

        def smooth(key, n, prior):
            return (np.bincount(key[x == 1], minlength=n) + 20 * prior) / (np.bincount(key[seen], minlength=n) + 20)

        local = smooth(prev, 3, base)
        if mode == "pit1":
            return cls(mode, tuple(np.repeat(local, 18).tolist()))
        return cls(mode, tuple(smooth(context, 54, np.repeat(local, 18)).tolist()))

    def transform(self, errors, external, draws, *, offset=0, history=None):
        """One calendar path, including missing ticks. offset is measured from midnight."""
        if type(offset) is not int:
            raise ValueError("expected integer grid offset")
        x = _bits(errors)
        if history is not None:
            history = _bits(history)
            if history.shape != (6,):
                raise ValueError("history must give the six preceding ticks")
        return _encode(
            x,
            _vector(external, len(x)),
            _vector(draws, len(x), True),
            self.mode,
            np.asarray(self.probabilities),
            offset,
            history,
        )
