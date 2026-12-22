"""Shared E231–233 replay. Independent detector gates, one fixed address quota."""

import math
from fractions import Fraction

import numpy as np
from numba import njit

from fleetcal.block_tail import best_tail, tail
from fleetcal.native import _river_detector

NAMES = ("adwin", "ddm", "ph", "or")
H = 720
LF = np.zeros(2 * H + 1)
for _i in range(1, len(LF)):
    LF[_i] = LF[_i - 1] + math.log(_i)


@njit(cache=True)
def _mass(n, successes, width, hits):
    fail = width - hits
    others = n - successes
    return (
        LF[successes]
        - LF[hits]
        - LF[successes - hits]
        + LF[others]
        - LF[fail]
        - LF[others - fail]
        - LF[n]
        + LF[width]
        + LF[n - width]
    )


@njit(cache=True)
def _cross(prefix, m, n, mean_only):
    # For exchangeable binary (or two-valued repeated) blocks, count subsets
    # by a hypergeometric tail. The exact branch covers close comparisons.
    if n == 0:
        return 0
    size = m + n
    total = prefix[size]
    windows = 1 if mean_only else m * (m + 1) // 2
    threshold = 1.0 / (2000 * windows)
    log_threshold = math.log(threshold)
    for w in range(n if mean_only else 1, n + 1):
        if not mean_only and prefix[size - w] == prefix[size - w + 1]:
            # Adding a zero to a suffix cannot decrease its upper tail.
            continue
        hits = total - prefix[size - w]
        if hits * size <= w * total:
            # E[X] >= hits implies P(X>=hits) >= 1/(w-hits+1).
            continue
        log_mass = _mass(size, total, w, hits)
        if log_mass > log_threshold + 1e-7:
            continue
        term = math.exp(log_mass)
        probability = term
        for j in range(hits, min(w, total)):
            term *= ((total - j) * (w - j)) / ((j + 1) * (size - total - w + j + 1))
            probability += term
            if probability > threshold * (1 + 1e-7):
                break
        if probability < threshold * (1 - 1e-7):
            return 1
        if probability <= threshold * (1 + 1e-7):
            return -1
    return 0


def _decide(prefix, m, n, mean_only=False):
    verdict = _cross(prefix, m, n, mean_only)
    if verdict != -1:
        return bool(verdict)
    bits = np.diff(prefix[: m + n + 1]).tolist()
    if mean_only:
        return tail(bits, n) <= Fraction(1, 2000)
    return best_tail(bits, n)[0] <= Fraction(1, 2000 * (m * (m + 1) // 2))


def _bits(path):
    if np.ma.isMaskedArray(path):
        raise ValueError("unmask and validate each complete path")
    data = np.asarray(path)
    if data.shape != (H,) or data.dtype.kind not in "biu" or not np.all((data == 0) | (data == 1)):
        raise ValueError("expected 720 binary observations")
    return data.astype(np.int8, copy=False)


def _events(query):
    flags = {}
    bits = query.tolist()
    for name in NAMES[:-1]:
        obj = _river_detector(name)
        update = obj.update
        row = []
        for tick, x in enumerate(bits, 1):
            update(x)
            if obj.drift_detected:
                row.append(tick)
        flags[name] = row
    flags["or"] = sorted(set().union(*flags.values()))
    return flags


def decide(reference, query, flags, block=1):
    values = np.concatenate((reference, query))
    if block == 24:
        # Only the aligned repeated-bit stress has two-valued whole days.
        if not np.all(values.reshape(-1, 24) == values[::24, None]):
            raise ValueError("the block-24 shortcut needs constant blocks")
        values = values[::24]
    elif block != 1:
        raise ValueError("unsupported block")
    m = H // block
    prefix = np.empty(2 * m + 1, dtype=np.int64)
    prefix[0] = 0
    np.cumsum(values, dtype=np.int64, out=prefix[1:])
    passed = {}

    def first(times):
        for t in times:
            n = t // block
            if n not in passed:
                passed[n] = _decide(prefix, m, n)
            if passed[n]:
                return t
        return None

    strict, confirm = {}, {}
    for name in NAMES:
        times = flags[name]
        strict[name] = first(times)
        checks = range(24 * ((times[0] + 23) // 24), H + 1, 24) if times else ()
        confirm[name] = first(sorted(set(times).union(checks)))
    return {"flags": flags, "strict": strict, "confirm": confirm, "mean": H if _decide(prefix, m, m, True) else None}


def evaluate(reference, query):
    """No fitting, online decisions up to a single period, 1/2000 per address."""
    ref, path = _bits(reference), _bits(query)
    return decide(ref, path, _events(path))
