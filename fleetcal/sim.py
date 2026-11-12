"""Синтетические потоки ошибки: AR(1), тяжёлые хвосты, сезонность, общий фактор, точки изменения.

Ошибка задаётся в единицах её стационарного стандартного отклонения, сдвиги тоже.
"""

import numpy as np
from scipy.signal import lfilter


def innovations(rng: np.random.Generator, shape, noise: str) -> np.ndarray:
    if noise == "gauss":
        return rng.standard_normal(shape)
    if noise == "t3":
        return rng.standard_t(3, shape) / np.sqrt(3.0)
    raise ValueError(noise)


def ar1(rng: np.random.Generator, m: int, length: int, phi: float, noise: str = "gauss", burn: int = 300) -> np.ndarray:
    """m независимых AR(1)-рядов длины length с единичной стационарной дисперсией."""
    eps = innovations(rng, (m, length + burn), noise) * np.sqrt(1.0 - phi**2)
    return lfilter([1.0], [1.0, -phi], eps, axis=1)[:, burn:]


def ar1_switch(rng, length: int, phi0: float, phi1: float, tau: int, burn: int = 300) -> np.ndarray:
    """Один ряд, у которого с момента tau меняется автокорреляция при той же дисперсии."""
    eps = rng.standard_normal(length + burn)
    x = np.empty(length + burn)
    prev = 0.0
    for t in range(length + burn):
        phi = phi0 if t < tau + burn else phi1
        prev = phi * prev + np.sqrt(1.0 - phi**2) * eps[t]
        x[t] = prev
    return x[burn:]


def seasonal(length: int, amplitude: float, period: int = 24, start: int = 0) -> np.ndarray:
    """Синусоида с дисперсией amplitude**2."""
    t = np.arange(start, start + length)
    return amplitude * np.sqrt(2.0) * np.sin(2 * np.pi * t / period)


def fleet(rng, k: int, length: int, phi: float, rho: float, phi_factor: float = 0.9) -> np.ndarray:
    """Парк из k рядов с общим фактором: x = sqrt(rho) f + sqrt(1 - rho) e."""
    f = ar1(rng, 1, length, phi_factor)
    e = ar1(rng, k, length, phi)
    return np.sqrt(rho) * f + np.sqrt(1.0 - rho) * e


def misspecified(rng: np.random.Generator, length: int, kind: str, phi: float = 0.6, burn: int = 300) -> np.ndarray:
    """Ошибка, для которой модель AR(p) с t-инновациями неверна; результат стандартизован по всему ряду.

    abs     – модуль AR(1): неотрицательная скошенная ошибка, как у абсолютной ошибки прогноза;
    arma    – ARMA(1,1) с theta = 0,4: бесконечный AR-порядок;
    slow    – AR(1) плюс медленная компонента AR(0,99): почти длинная память;
    garch   – AR(1) с инновациями GARCH(1,1): кластеры волатильности;
    outlier – AR(1) плюс 1 % выбросов величиной 6 sd.
    """
    n = length + burn
    if kind == "abs":
        x = np.abs(ar1(rng, 1, n, phi)[0])
    elif kind == "arma":
        eps = rng.standard_normal(n)
        x = lfilter([1.0, 0.4], [1.0, -phi], eps)
    elif kind == "slow":
        x = ar1(rng, 1, n, phi)[0] + 0.5 * ar1(rng, 1, n, 0.99, burn=3000)[0]
    elif kind == "garch":
        z = rng.standard_normal(n)
        e = np.empty(n)
        s2, prev = 1.0, 0.0
        for t in range(n):
            s2 = 0.05 + 0.1 * prev**2 + 0.85 * s2
            prev = np.sqrt(s2) * z[t]
            e[t] = prev
        x = lfilter([1.0], [1.0, -phi], e * np.sqrt(1 - phi**2))
    elif kind == "outlier":
        x = ar1(rng, 1, n, phi)[0]
        mask = rng.random(n) < 0.01
        x[mask] += 6.0 * rng.choice([-1.0, 1.0], mask.sum())
    else:
        raise ValueError(kind)
    x = x[burn:]
    return (x - x.mean()) / x.std()
