"""E252. Simulate full joint parks, reusing paths but never independent quotas."""

import sys
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E251-shared-null"))
from shared import LABELS, TH, K, M, decisions, zone

from core import A, Q, e, mask  # isort: skip

ORDER = ("A", "A_U", "copies", "copies_U", "HL", "HL_U", "two_Q", "two_Q_U")
FLOOR = np.array([a[0] for a in zone()])
BINS = K - LABELS[0]
LR = Q / A


def mapping():
    # 0..99 are A, 100..199 H/L, 200..201 Q, 202..211 U.
    a = np.arange(100)
    groups = np.repeat(np.arange(10), 10)
    mixed = a + 100
    dirty = a.copy()
    dirty[:2] += 200
    ids = np.stack([a, a, groups, groups, mixed, mixed, dirty, dirty])
    for index in (1, 5, 7):
        ids[index, 2:12] += 200 if index != 5 else 100
    ids[3, 20:30] = 202
    return ids


IDS = mapping()
CHANGED = IDS >= 202
DIRTY = (IDS == 200) | (IDS == 201)
HEALTHY = ~(DIRTY | CHANGED)


@njit
def build(u, dates):
    out = np.empty((len(u), 212, 1440), np.uint8)
    for i in range(len(u)):
        for j in range(212):
            a, b = 60, 660
            source = j
            if 100 <= j < 200:
                source = j - 100
                if j % 2:
                    a, b = 55, 638
                else:
                    a, b = 65, 680
            if j >= 200:
                source = j - 200
                if j < 202:
                    a, b = 180, 780
            out[i, j, 0] = u[i, source, 0] < 150
            for t in range(1, 1440):
                if j >= 202 and t == 719 + dates[i]:
                    a, b = 180, 780
                out[i, j, t] = u[i, source, t] < (b if out[i, j, t - 1] else a)
    return out


@njit
def exclusions(paths, ids, sizes, length):
    """Sum first m transitions on each tape with one address removed."""
    totals = np.empty((len(ids), 2), np.int64)
    offsets = np.zeros((len(ids) + 1, 2), np.int64)
    sums = np.zeros((2, len(ids) * (length - 1) + 1), np.int32)
    for j in range(len(ids)):
        v = paths[ids[j]]
        x = offsets[j, 0]
        y = offsets[j, 1]
        for t in range(1, length):
            if v[t - 1] == 0:
                sums[0, x + 1] = sums[0, x] + v[t]
                x += 1
            else:
                sums[1, y + 1] = sums[1, y] + v[t]
                y += 1
        offsets[j + 1, 0] = x
        offsets[j + 1, 1] = y
    for j in range(len(ids)):
        for bit in (0, 1):
            m = sizes[bit]
            first, last = offsets[j, bit], offsets[j + 1, bit]
            if offsets[-1, bit] - (last - first) < m:
                totals[j, bit] = -1
            elif first >= m:
                totals[j, bit] = sums[bit, m]
            else:
                totals[j, bit] = sums[bit, m + (last - first)] - sums[bit, last] + sums[bit, first]
    return totals


@njit
def thresholds(paths):
    indices = np.empty((len(paths), len(IDS), 100), np.int16)
    for i in range(len(paths)):
        # Alternatives that only replace A by U have identical histories.
        for mode in range(len(IDS)):
            if mode in (1, 3, 7):
                indices[i, mode] = indices[i, mode - 1]
                continue
            counts = exclusions(paths[i], IDS[mode], M, 720)
            for j in range(100):
                a, b = counts[j]
                u, v = a - FLOOR[0], b - FLOOR[1]
                if a < 0 or b < 0:
                    idx = -2
                elif 0 <= u < BINS.shape[0] and 0 <= v < BINS.shape[1]:
                    idx = BINS[u, v]
                else:
                    idx = -1
                indices[i, mode, j] = idx
    return indices


@njit
def screen(paths, indices):
    """d_t <= a_t. Recompute the complete path if any crossing is possible."""
    selected = np.full((len(paths), 212), -1, np.int32)
    count = 0
    for i in range(len(paths)):
        mins = np.full(212, len(TH), np.int32)
        for mode in range(len(IDS)):
            for j in range(100):
                k = indices[i, mode, j]
                idx = IDS[mode, j]
                if k >= 0 and k < mins[idx]:
                    mins[idx] = k
        for j in range(212):
            if mins[j] == len(TH):
                continue
            cutoff = 529 * TH[mins[j]] * (1 - 1e-8)
            path = paths[i, j]
            active = 0.0
            for t in range(1, 721):
                bit = 2 * path[t + 718] + path[t + 719]
                active = (active + (t <= 529)) * LR[bit]
                if active + max(529 - t, 0) >= cutoff:
                    selected[i, j] = count
                    count += 1
                    break
    return selected


@njit
def lookup_stops(indices, selected, ticks):
    times = np.zeros(indices.shape, np.int16)
    for i in range(len(indices)):
        for mode in range(len(IDS)):
            for j in range(100):
                pos = selected[i, IDS[mode, j]]
                k = indices[i, mode, j]
                if pos >= 0 and k >= 0:
                    times[i, mode, j] = ticks[k, pos]
    return times


def full(paths, check=False):
    if not len(paths):
        return np.zeros((len(TH), 0), np.int16), 1.0
    offsets, events = e.histories(paths)
    if check:
        e.check_reference(paths, offsets, events, min(5, len(paths)))
    flags = mask(offsets, events)
    _, _, ticks, gap = decisions(paths, flags, np.zeros(len(paths), dtype=np.int64), TH)
    if gap < 1e-10:
        raise ArithmeticError("near threshold")
    return ticks, gap


def park_batch(draws, dates, audit=False):
    paths = build(draws, dates)
    bins = thresholds(paths)
    selected = screen(paths, bins)
    filtered = paths[selected >= 0]
    ticks, gap = full(filtered, audit)
    times = lookup_stops(bins, selected, ticks)
    for j in (1, 3, 7):
        keep = ~CHANGED[j]
        assert np.array_equal(times[:, j, keep], times[:, j - 1, keep])
    if audit:
        from audit import compare

        compare(draws[0], paths[0], int(dates[0]), bins[0], times[0])
    return bins, times, len(filtered), gap
