"""E175. Lexicographic calibration and first crossing times on 720 binary observations.

Supply one independent continuous U per path. Its value is shared by all
five methods and all times. Thresholds for the first five columns are pairs,
not interpolated quantiles. The two uncalibrated columns never use U.
"""

import math

import numpy as np
from numba import njit, prange

HORIZON = 720
LOG_2000 = math.log(2000.0)
LOG_25_1 = math.log(0.25 / 0.15)
LOG_25_0 = math.log(0.75 / 0.85)
LOG_40_1 = math.log(0.40 / 0.15)
LOG_40_0 = math.log(0.60 / 0.85)
START_40 = -0.30 * (0.40 - 0.15) / (0.15 * 0.85)
START_25 = -0.30 * (0.25 - 0.15) / (0.15 * 0.85)


@njit(inline="always")
def _above(score, u, threshold, tie):
    return score > threshold or (score == threshold and u > tie)


@njit
def _scan(path, u, cuts, times, history):
    # Numba specializes away the crossing or diagnostic code when passed None.
    mean = acc = low = cusum = 0.0
    count = flags = ones = 0
    z40 = z25 = -math.inf
    peak_ph = peak_window = peak40 = peak25 = -math.inf
    peak_cusum = 0.0
    for i in range(HORIZON):
        bit = int(path[i])
        count += 1
        mean += (1.0 / count) * (bit - mean)
        acc = 0.9999 * acc + (bit - mean) - 0.01
        low = min(low, acc)
        flag = count >= 30 and acc - low > 8.0
        ph = acc - low if flag else -math.inf
        ones += bit
        if i >= 64:
            ones -= int(path[i - 64])
        window = float(ones) if i >= 63 else -math.inf
        step25 = LOG_25_1 if bit else LOG_25_0
        cusum = max(0.0, cusum + step25)
        z40 += LOG_40_1 if bit else LOG_40_0
        z25 += step25
        peak_ph = max(peak_ph, ph)
        peak_window = max(peak_window, window)
        peak_cusum = max(peak_cusum, cusum)
        peak40 = max(peak40, z40)
        peak25 = max(peak25, z25)
        if history is not None:
            history[i, 0] = ph
            history[i, 1] = window
            history[i, 2] = cusum
            history[i, 3] = z40
            history[i, 4] = z25
        if cuts is not None:
            # At the last tick only, a path that was empty throughout can
            # beat a bank of equally empty paths by its U alone.
            last = i + 1 == HORIZON
            if (flag or (last and peak_ph == -math.inf)) and not times[0] and _above(ph, u, cuts[0, 0], cuts[0, 1]):
                times[0] = i + 1
            if i >= 63 and not times[1] and _above(window, u, cuts[1, 0], cuts[1, 1]):
                times[1] = i + 1
            if not times[2] and _above(cusum, u, cuts[2, 0], cuts[2, 1]):
                times[2] = i + 1
            if flags or last:
                # Earlier flags guarantee both finite Z scores at the current tick.
                if not times[3] and _above(z40, u, cuts[3, 0], cuts[3, 1]):
                    times[3] = i + 1
                if not times[4] and _above(z25, u, cuts[4, 0], cuts[4, 1]):
                    times[4] = i + 1
                if not times[5] and z40 >= LOG_2000:
                    times[5] = i + 1
                if not times[6] and z25 >= LOG_2000:
                    times[6] = i + 1
        if flag:
            # Open j after reading the current scores. It earns its first
            # factor on the next observation. Older starts remain available.
            flags += 1
            penalty = math.log(flags * (flags + 1))
            z40 = max(z40, START_40 - penalty)
            z25 = max(z25, START_25 - penalty)
            mean = acc = low = 0.0
            count = 0
    return peak_ph, peak_window, peak_cusum, peak40, peak25


@njit
def bank(bits, u):
    """Max pairs (score, U) by PH8, sum64, CUSUM, log-Z40, log-Z25."""
    if bits.ndim != 2 or bits.shape[1] != HORIZON or not len(bits) or u.shape != (len(bits),):
        raise ValueError("Expected (n, 720) binary array and (n,) U array with n > 0")
    result = np.full((5, 2), -np.inf, dtype=np.float64)
    for i in range(len(bits)):
        peaks = _scan(bits[i], u[i], None, None, None)
        for k in range(5):
            if _above(peaks[k], u[i], result[k, 0], result[k, 1]):
                result[k, 0] = peaks[k]
                result[k, 1] = u[i]
    return result


@njit(parallel=True)
def batch_banks(bits, u):
    """One bank for each first-axis slice of (b, n, 720), U shape (b, n)."""
    if bits.ndim != 3 or bits.shape[2] != HORIZON or not bits.shape[1] or u.shape != bits.shape[:2]:
        raise ValueError("Expected (b, n, 720) and (b, n) arrays with n > 0")
    result = np.empty((len(bits), 5, 2), np.float64)
    for i in prange(len(bits)):
        result[i] = bank(bits[i], u[i])
    return result


@njit(parallel=True)
def first(bits, u, thresholds):
    """Return one-based crossing times, zero for no crossing, int16 (n, 7).

    Columns 0..4 use strict lexicographic comparison to (n, 5, 2) cutoffs.
    Columns 5 and 6 use log-Z40 and log-Z25 >= log(2000) respectively.
    """
    if bits.ndim != 2 or bits.shape[1] != HORIZON or u.shape != (len(bits),) or thresholds.shape != (len(bits), 5, 2):
        raise ValueError("Expected (n, 720), (n,) and (n, 5, 2) arrays")
    out = np.zeros((len(bits), 7), np.int16)
    for i in prange(len(bits)):
        _scan(bits[i], u[i], thresholds[i], out[i], None)
    return out
