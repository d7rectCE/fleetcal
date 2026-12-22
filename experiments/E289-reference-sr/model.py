"""E289. Per-address independent-use reference SR and the fixed E288 controls."""

import numpy as np
from numba import njit

H = 720
LIMIT = 721
CASES = ("cal", "A", "B", "C", "hetero", "AQ", "BQ")
NAMES = ("safe", "full", "plug", "nominal", "solo", "oracleA", "meanA", "tuned", "equal")
PLUG = 1184307.5211784388
SOLO = 75507762.10358214
ORACLE = 1016771.4525225749
SAFE = 1058000.0
FULL = 1440000.0


def block_tail():
    z = np.zeros((2, 121, 2))
    z[:, 0, :] = np.eye(2)
    for _ in range(120):
        y = z @ np.array([[0.94, 0.06], [0.34, 0.66]])
        z[:, :, 0] = y[:, :, 0]
        z[:, 1:, 1] = y[:, :-1, 1]
        z[:, 0, 1] = 0
    mass = z.sum(axis=2)
    return mass, np.column_stack([mass[:, ::-1].cumsum(axis=1)[:, ::-1][:, 1:], np.zeros(2)])


PMF, GT = block_tail()


@njit(cache=True)
def generate(u, onset, law):
    x = np.empty(u.shape, np.uint8)
    for i in range(len(x)):
        p0, p1 = 24, 264
        if law == 2 or law == 6 or (law == 4 and i % 20 < 10):
            p0, p1 = 30, 280
        elif law == 3:
            p0, p1 = 16, 220
        x[i, 0] = u[i, 0] < 60
        for j in range(1, 1440):
            if j == 719 + onset[i]:
                p0, p1 = 72, 312
            x[i, j] = u[i, j] < (p1 if x[i, j - 1] else p0)
    return x


def data(seed, case, index, n=25):
    key = CASES.index(case)
    rng, d, tie = [np.random.default_rng([seed, key, index, j]) for j in range(3)]
    count = n * 100
    onset = np.full(count, LIMIT, np.int16)
    if key >= 5:
        groups = count // 20
        onset[20 * np.arange(groups) + d.integers(20, size=groups)] = d.integers(1, 530, size=groups)
    x = generate(rng.integers(400, size=(count, 1440), dtype=np.uint16), onset, key)
    return x, onset, tie.random((count, 6))


def factors():
    lut = np.zeros((2, 2, 2, 42))
    for a, d in enumerate((41, 121)):
        for mode, m in enumerate(((11, 40), (6, 14))[a]):
            for bit in (0, 1):
                for s in range(m + 2):
                    lut[a, mode, bit, s] = (d + 100 * bit) * (m + 1) / (d * (m + 1) + 100 * s)
    return lut


LUT = factors()


@njit(cache=True)
def fresh(row, prefix, offset, left, right, starts, threshold, extra):
    # prefix[a] stores the whole group. Skip this target's [left,right) segment.
    cursor = np.zeros(2, np.int64)
    r = peak = 0.0
    alarm = adjusted = empty = LIMIT
    for t in range(1, 721):
        a = row[718 + t]
        mode = int(r >= 100.0)
        m = (40 if mode else 11) if a == 0 else (14 if mode else 6)
        k = cursor[a]
        end = k + m
        skip = right[a] - left[a]
        if end > offset[a] - skip:
            empty = t
            break
        start_raw = k + skip * (k > left[a])
        end_raw = end + skip * (end > left[a])
        s = prefix[a, end_raw] - prefix[a, start_raw]
        if k <= left[a] < end:
            s -= prefix[a, right[a]] - prefix[a, left[a]]
        cursor[a] = end
        b = row[719 + t]
        r = (r + (t <= starts)) * LUT[a, mode, b, s + b]
        peak = max(peak, r)
        # A tiny conservative buffer on the two analytic thresholds.
        if alarm == LIMIT and r >= threshold * (1.0 + 1e-10):
            alarm = t
        if adjusted == LIMIT and r >= extra:
            adjusted = t
    return alarm, adjusted, empty, peak


@njit(cache=True)
def evaluate(x, ties, tuned, equal, cal):
    result = np.full((len(x), 11), LIMIT, np.int16)
    peaks = np.zeros((len(x), 2))
    prefix = np.empty((2, 20 * 719 + 1), np.int64)
    off = np.empty((21, 2), np.int64)
    f = np.empty((2, 2, 2))
    truth = np.array([[41 / 47, 3.0], [11 / 17, 39 / 33]])
    for start in range(0, len(x), 20):
        prefix[:, 0] = 0
        off[0, :] = 0
        for j in range(20):
            path = x[start + j]
            off[j + 1, :] = off[j, :]
            for t in range(1, 720):
                a = path[t - 1]
                h = off[j + 1, a]
                prefix[a, h + 1] = prefix[a, h] + path[t]
                off[j + 1, a] += 1
        for j in range(20):
            i = start + j
            row = x[i]
            first, emp, empty, maxr = fresh(row, prefix, off[20], off[j], off[j + 1], 529, SAFE, tuned)
            peaks[i, 0] = maxr
            result[i, 0], result[i, 7], result[i, 9] = first, emp, empty
            if not cal:
                first, _, empty, _ = fresh(row, prefix, off[20], off[j], off[j + 1], 720, FULL, np.inf)
                result[i, 1], result[i, 10] = first, empty
            for a in range(2):
                q = 0.18 if a == 0 else 0.78
                for z in range(2):
                    lo, hi = (off[j, a], off[j + 1, a]) if z else (0, off[20, a])
                    p = (prefix[a, hi] - prefix[a, lo] + 0.5) / (hi - lo + 1)
                    f[z, a, 0] = (1 - q) / (1 - p)
                    f[z, a, 1] = q / p
            rg = rl = ra = 0.0
            for block in range(6):
                prev = row[719 + 120 * block]
                hits = 0
                for t in range(block * 120 + 1, block * 120 + 121):
                    a, b = row[718 + t], row[719 + t]
                    rg = (rg + 1) * f[0, a, b]
                    peaks[i, 1] = max(peaks[i, 1], rg)
                    if cal:
                        continue
                    hits += b
                    rl = (rl + 1) * f[1, a, b]
                    ra = (ra + 1) * truth[a, b]
                    if rg >= PLUG and result[i, 2] == LIMIT:
                        result[i, 2] = t
                    if rg >= FULL and result[i, 3] == LIMIT:
                        result[i, 3] = t
                    if rl >= SOLO and result[i, 4] == LIMIT:
                        result[i, 4] = t
                    if ra >= ORACLE and result[i, 5] == LIMIT:
                        result[i, 5] = t
                    if rg >= equal and result[i, 8] == LIMIT:
                        result[i, 8] = t
                if not cal:
                    pval = GT[prev, hits] + (1 - ties[i, block]) * PMF[prev, hits]
                    if pval <= 1 / 12000 and result[i, 6] == LIMIT:
                        result[i, 6] = (block + 1) * 120
    return result, peaks
