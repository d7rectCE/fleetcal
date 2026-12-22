"""E165. Готовый флаг и бинарная ошибка на входе, p по траектории на выходе."""

import math
from collections import deque

import numpy as np
from numba import njit
from prospective import post_evidence

RULES = ("raw", "mean", "instant", "pending", "free", "post", "iid")


@njit
def ph_flags(bits):
    """Быстрое воспроизведение River 0.26.1 PageHinkley для заданной настройки."""
    out = np.zeros(len(bits), np.uint8)
    mean = acc = low = 0.0
    n = 0
    for i, bit in enumerate(bits):
        n += 1
        mean += (1.0 / n) * (bit - mean)
        acc = 0.9999 * acc + (bit - mean) - 0.01
        low = min(low, acc)
        if n >= 30 and acc - low > 8:
            out[i] = 1
            mean = acc = low = 0.0
            n = 0
    return out


@njit(inline="always")
def _step(counts, active, s, x, y, markov):
    # active[k] = вклад уже стартовавших ветвей k, делённый на вероятность
    # всего префикса до текущего момента по предсказателю KT.
    state = x if markov else 0
    row = counts[state]
    inv_pred = (row[0] + row[1] + 1.0) / (row[y] + 0.5)
    row[y] += 1
    share = 256.0 / ((255.0 + s) * (256.0 + s) * 3.0)
    ratio = 256.0 / (256.0 + s)
    for k in range(3):
        a = 0.25 + 0.20 * k
        q = a + 0.25 * (1.0 - a) * state
        active[k] = min(1e100, (active[k] + share) * inv_pred * (q if y else 1.0 - q))
        ratio += active[k]
    return ratio


def _xlog(x):
    return x * math.log(x) if x else 0.0


def _kt_row(n0, n1):
    """log(KT/MLE) для одной строки переходов, включая пустую."""
    n = n0 + n1
    return (
        math.lgamma(n0 + 0.5)
        + math.lgamma(n1 + 0.5)
        - math.log(math.pi)
        - math.lgamma(n + 1)
        - _xlog(n0)
        - _xlog(n1)
        + _xlog(n)
    )


class FlagMonitor:
    """Непрерывная надстройка для одной версии. Нужен нуль M1 из README.

    update возвращает текущее p при разрешённом выпуске, иначе 1.
    Для общего теста использовать текущие .evidence, до обращения в p.
    Параметр max_age=0 разрешает только немедленное решение на самом флаге.
    """

    def __init__(self, max_age=127):
        if not isinstance(max_age, int) or max_age < 0:
            raise ValueError("max_age must be a nonnegative integer")
        self.max_age = max_age
        self.counts = np.zeros((2, 2), np.int64)
        self.active = np.zeros(3)
        self.recent = deque(maxlen=64)
        self.n = self.total = 0
        self.previous = None
        self.last = None
        self.evidence = 0.0
        self.running_p = 1.0

    def update(self, bit, flag):
        if bit not in (0, 1) or flag not in (0, 1):
            raise ValueError("binary loss and flag required")
        y = int(bit)
        self.recent.append(y)
        self.total += y
        self.n += 1
        if flag:
            self.last = self.n
        self.evidence = 0.0
        if self.previous is not None:
            ratio = _step(self.counts, self.active, self.n - 1, self.previous, y, True)
            if (
                self.last is not None
                and self.n - self.last <= self.max_age
                and self.n > 64
                and sum(self.recent) * self.n > 64 * self.total
            ):
                log_scale = sum(_kt_row(int(a), int(b)) for a, b in self.counts)
                self.evidence = ratio * math.exp(min(0.0, log_scale))
        self.previous = y
        p = 1.0 / max(1.0, self.evidence)
        self.running_p = min(self.running_p, p)
        return p


def park_p(monitors):
    """Один глобальный p. Требует M1 при условии на полное прошлое парка."""
    if not monitors or len({m.n for m in monitors}) != 1:
        raise ValueError("expected a nonempty synchronous panel")
    return 1.0 / max(1.0, math.fsum(m.evidence for m in monitors) / len(monitors))


@njit
def tables(n):
    left = np.empty(n + 1)
    right = np.empty(n + 1)
    for j in range(n + 1):
        xl = j * math.log(j) if j else 0.0
        left[j] = math.lgamma(j + 0.5) - math.lgamma(0.5) - xl
        right[j] = xl - math.lgamma(j + 1.0)
    return left, right


@njit(inline="always")
def _scale(counts, left, right):
    value = 0.0
    for i in range(2):
        a = counts[i, 0]
        b = counts[i, 1]
        value += left[a] + left[b] + right[a + b]
    return math.exp(min(0.0, value))


@njit
def evaluate(bits, flags, left, right):
    out = np.zeros((7, len(bits)))
    counts = np.zeros((2, 2), np.int64)
    pooled = np.zeros((2, 2), np.int64)
    active = np.zeros(3)
    iid = np.zeros(3)
    last = -1000
    total = recent = 0
    for t in range(len(bits)):
        y = int(bits[t])
        if flags[t]:
            last = t
            out[0, t] = 1
        total += y
        recent += y
        if t >= 64:
            recent -= int(bits[t - 64])
        if t >= 63 and recent >= 20:
            out[1, t] = 1
        if t == 0:
            continue
        x = int(bits[t - 1])
        ratio = _step(counts, active, t, x, y, True)
        simple = _step(pooled, iid, t, x, y, False)
        if t >= 64 and recent * (t + 1) > 64 * total:
            e = ratio * _scale(counts, left, right)
            out[4, t] = e
            if t - last < 128:
                out[3, t] = e
                out[6, t] = simple * _scale(pooled, left, right)
                if flags[t]:
                    out[2, t] = e
    out[5] = post_evidence(bits, flags)
    return out


def paths(bits, flags):
    """Строки по RULES. Первые две бинарные, прочие содержат текущие E."""
    x = np.asarray(bits)
    f = np.asarray(flags)
    if x.ndim != 1 or x.shape != f.shape or not np.isin(x, [0, 1]).all() or not np.isin(f, [0, 1]).all():
        raise ValueError("losses and flags must be matching binary vectors")
    return evaluate(x.astype(np.uint8), f.astype(np.uint8), *tables(len(x)))
