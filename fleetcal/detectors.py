"""Детекторы как непрерывные скоры на стандартизованных отклонениях ошибки от референсной выборки.

Вход: z_t = (x_t - mu_ref) / sd_ref. Статистика траектории: максимум скора за период.
CUSUM, EWMA и тесты средней сравнивают ошибку с фиксированной референсной выборкой, поэтому к ним
применим допуск. PH_RUN – Page-Hinkley как в river: отклонение от running mean самого периода,
постоянный сдвиг он не видит; min_instances = 30, alpha = 1.
"""

from dataclasses import dataclass

import numba as nb
import numpy as np

CUSUM, EWMA, WINMEAN, SLIDEMEAN, PH_RUN = 0, 1, 2, 3, 4
KIND_NAMES = {CUSUM: "cusum", EWMA: "ewma", WINMEAN: "winmean", SLIDEMEAN: "slidemean", PH_RUN: "ph_run"}
PH_MIN_INSTANCES = 30


@dataclass(frozen=True)
class DetectorSpec:
    kind: int
    param: float

    @property
    def name(self) -> str:
        p = int(self.param) if self.kind in (WINMEAN, SLIDEMEAN) else self.param
        return f"{KIND_NAMES[self.kind]}_{p}"


# CUSUM с разной поправкой k, EWMA с разной памятью, тест средней в непересекающихся и скользящих окнах.
DETECTORS = (
    DetectorSpec(CUSUM, 0.25),
    DetectorSpec(CUSUM, 0.5),
    DetectorSpec(CUSUM, 1.0),
    DetectorSpec(EWMA, 0.05),
    DetectorSpec(EWMA, 0.2),
    DetectorSpec(WINMEAN, 24),
    DetectorSpec(WINMEAN, 168),
    DetectorSpec(SLIDEMEAN, 24),
    DetectorSpec(SLIDEMEAN, 168),
)


def spec_arrays(specs) -> tuple[np.ndarray, np.ndarray]:
    return np.array([s.kind for s in specs], np.int64), np.array([s.param for s in specs], np.float64)


@nb.njit(cache=True)
def _path_max_row(z, kinds, params, out):
    """Максимум каждого скора на одном пути z; результат пишется в out[d]."""
    h = z.shape[0]
    nd = kinds.shape[0]
    pref = np.empty(h + 1)
    pref[0] = 0.0
    for t in range(h):
        pref[t + 1] = pref[t] + z[t]
    for d in range(nd):
        kind = kinds[d]
        p = params[d]
        best = -1e300
        if kind == 0:
            s = 0.0
            for t in range(h):
                s = s + z[t] - p
                s = max(s, 0.0)
                best = max(best, s)
        elif kind == 1:
            e = 0.0
            for t in range(h):
                e = (1.0 - p) * e + p * z[t]
                best = max(best, e)
        elif kind == 2:
            L = int(p)
            for t in range(L - 1, h, L):
                m = (pref[t + 1] - pref[t + 1 - L]) / L
                best = max(best, m)
        elif kind == 4:
            mean = 0.0
            m = 0.0
            mn = 1e300
            for t in range(h):
                mean += (z[t] - mean) / (t + 1)
                m = m + z[t] - mean - p
                mn = min(mn, m)
                if t + 1 >= 30:
                    best = max(best, m - mn)
        else:
            L = int(p)
            for t in range(L - 1, h):
                m = (pref[t + 1] - pref[t + 1 - L]) / L
                best = max(best, m)
        out[d] = best


@nb.njit(cache=True)
def _first_cross_row(z, kinds, params, thr, out):
    """Первый момент, когда скор d достигает порога thr[d]; h, если не достиг."""
    h = z.shape[0]
    nd = kinds.shape[0]
    pref = np.empty(h + 1)
    pref[0] = 0.0
    for t in range(h):
        pref[t + 1] = pref[t] + z[t]
    for d in range(nd):
        kind = kinds[d]
        p = params[d]
        c = thr[d]
        hit = h
        if kind == 0:
            s = 0.0
            for t in range(h):
                s = s + z[t] - p
                s = max(s, 0.0)
                if s >= c:
                    hit = t
                    break
        elif kind == 1:
            e = 0.0
            for t in range(h):
                e = (1.0 - p) * e + p * z[t]
                if e >= c:
                    hit = t
                    break
        elif kind == 2:
            L = int(p)
            for t in range(L - 1, h, L):
                if (pref[t + 1] - pref[t + 1 - L]) / L >= c:
                    hit = t
                    break
        elif kind == 4:
            mean = 0.0
            m = 0.0
            mn = 1e300
            for t in range(h):
                mean += (z[t] - mean) / (t + 1)
                m = m + z[t] - mean - p
                mn = min(mn, m)
                if t + 1 >= 30 and m - mn >= c:
                    hit = t
                    break
        else:
            L = int(p)
            for t in range(L - 1, h):
                if (pref[t + 1] - pref[t + 1 - L]) / L >= c:
                    hit = t
                    break
        out[d] = hit


def path_max(z: np.ndarray, specs=DETECTORS) -> np.ndarray:
    """z: (H,) или (m, H). Возвращает максимумы скоров (D,) или (m, D)."""
    kinds, params = spec_arrays(specs)
    z2 = np.atleast_2d(np.asarray(z, np.float64))
    out = np.empty((z2.shape[0], len(specs)))
    for i in range(z2.shape[0]):
        _path_max_row(z2[i], kinds, params, out[i])
    return out[0] if np.ndim(z) == 1 else out


def first_cross(z: np.ndarray, thresholds: np.ndarray, specs=DETECTORS) -> np.ndarray:
    """Момент первой тревоги для каждого детектора при заданных порогах (H, если тревоги нет)."""
    kinds, params = spec_arrays(specs)
    out = np.empty(len(specs), np.int64)
    _first_cross_row(np.asarray(z, np.float64), kinds, params, np.asarray(thresholds, np.float64), out)
    return out
