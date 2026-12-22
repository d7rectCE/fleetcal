"""Spertus et al., LocalizedDetector, ARL, five disjoint unit paths.

See multichangepoints R/{graphs,detectors}.R and bandwidth/focus in
simulations/localization_graph_simulations.R. Work in units of 100 R:
threshold cut/100 in ARL, or cut/72000 in PFA with flat time spending.
Only current crossings affect the next allowance; no reset at first alarm.
"""

import numpy as np
from numba import njit


@njit
def _allocate(active, kernel, invest, zeta):
    # Nearest active vertex from either direction. Distance 20 denotes infinity.
    total = 0.0
    for start in range(0, 100, 20):
        d = 20
        for i in range(start, start + 20):
            d = 0 if active[i] else min(d + 1, 20)
            invest[i] = kernel[d]
        d = 20
        for i in range(start + 19, start - 1, -1):
            d = 0 if active[i] else min(d + 1, 20)
            invest[i] = max(invest[i], kernel[d])
            total += invest[i]
    if total == 0:
        invest.fill(1.0)
    else:
        for i in range(100):
            invest[i] = (1 - zeta) + 100 * zeta * invest[i] / total


@njit
def _run(lr, cut, zeta):
    n, horizon = lr.shape
    if n % 100 or horizon != 720 or not (0 < cut < np.inf):
        raise ValueError("Expected (100 * parks, 720) and positive finite cut")
    first = np.full(n, 721, dtype=np.int16)
    kernel = np.zeros(21)
    for d in range(1, 20):  # no bonus on active vertices or unreachable ones
        kernel[d] = np.exp(-d / 1.5)
    for start in range(0, n, 100):
        state = np.zeros(100)
        active = np.zeros(100, dtype=np.bool_)
        invest = np.ones(100)
        for t in range(720):
            changed = False
            for i in range(100):
                inc = lr[start + i, t]
                if not (0 <= inc < np.inf):
                    raise ValueError("Expected nonnegative finite LR")
                # Match run_detector(log=FALSE). Negative state encodes -log(R)
                # only after overflow; even huge paths may later deactivate.
                inc = max(inc, np.finfo(np.float64).eps)
                prev = state[i]
                if prev < 0:
                    log_r = -prev + np.log(inc)  # invest negligible above exp(700)
                    r = -log_r if log_r > 700 else np.exp(log_r)
                else:
                    r = (prev + invest[i]) * inc
                    if np.isinf(r):
                        r = -(np.log(prev + invest[i]) + np.log(inc))
                state[i] = r
                now = r >= cut if r >= 0 else -r >= np.log(cut)
                if now != active[i]:
                    changed = True
                    active[i] = now
                    if now and first[start + i] == 721:
                        first[start + i] = t + 1
            if changed and zeta != 0:
                _allocate(active, kernel, invest, zeta)
    return first


@njit
def graph(lr, cut):
    """C float64 LR (100 * parks, 720) -> int16 first times (721 if absent)."""
    return _run(lr, cut, 0.8)
