"""Правила решения по парку на p-значениях моделей за период."""

import numpy as np


def bonferroni(p: np.ndarray, alpha: float) -> np.ndarray:
    return p <= alpha / len(p)


def holm(p: np.ndarray, alpha: float) -> np.ndarray:
    k = len(p)
    order = np.argsort(p)
    reject = np.zeros(k, bool)
    for i, j in enumerate(order):
        if p[j] > alpha / (k - i):
            break
        reject[j] = True
    return reject


def bh(p: np.ndarray, alpha: float, dependent: bool = False) -> np.ndarray:
    """Бенджамини–Хохберг; dependent=True даёт поправку Бенджамини–Йекутиели."""
    k = len(p)
    q = alpha / np.sum(1.0 / np.arange(1, k + 1)) if dependent else alpha
    order = np.argsort(p)
    passed = np.nonzero(p[order] <= q * np.arange(1, k + 1) / k)[0]
    reject = np.zeros(k, bool)
    if passed.size:
        reject[order[: passed[-1] + 1]] = True
    return reject


RULES = {
    "bonferroni": bonferroni,
    "holm": holm,
    "bh": bh,
    "by": lambda p, a: bh(p, a, dependent=True),
}
