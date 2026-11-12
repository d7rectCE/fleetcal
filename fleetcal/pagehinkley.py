"""Page-Hinkley в двух вариантах: как в river (running mean) и с фиксированной референсной выборкой.

Вариант river сравнивает наблюдение со средним всех предыдущих значений потока, поэтому постоянный
сдвиг среднего его статистику не меняет: после скачка running mean догоняет новый уровень. Вариант
с фиксированной референсной выборкой сравнивает наблюдение с её средним; это CUSUM с поправкой delta,
и к нему применим допуск.
"""

import math


class PageHinkley:
    """Повторяет river.drift.PageHinkley; при reference_mean != None отклонение берётся от него."""

    def __init__(
        self,
        min_instances: int = 30,
        delta: float = 0.005,
        threshold: float = 50.0,
        alpha: float = 1 - 0.0001,
        mode: str = "both",
        reference_mean: float | None = None,
    ):
        if mode not in ("up", "down", "both"):
            raise ValueError(mode)
        self.min_instances = min_instances
        self.delta = delta
        self.threshold = threshold
        self.alpha = alpha
        self.mode = mode
        self.reference_mean = reference_mean
        self.drift_detected = False
        self._reset()

    def _reset(self):
        self._n = 0
        self._mean = 0.0
        self._sum_increase = 0.0
        self._sum_decrease = 0.0
        self._min_increase = math.inf
        self._max_decrease = -1.0
        self.statistic_up = 0.0
        self.statistic_down = 0.0

    def update(self, x: float) -> bool:
        if self.drift_detected:
            self._reset()
        self._n += 1
        self._mean += (x - self._mean) / self._n
        center = self._mean if self.reference_mean is None else self.reference_mean
        dev = x - center
        self._sum_increase = self.alpha * self._sum_increase + dev - self.delta
        self._sum_decrease = self.alpha * self._sum_decrease + dev + self.delta
        self._min_increase = min(self._min_increase, self._sum_increase)
        self._max_decrease = max(self._max_decrease, self._sum_decrease)
        self.drift_detected = False
        if self._n >= self.min_instances:
            self.statistic_up = self._sum_increase - self._min_increase
            self.statistic_down = self._max_decrease - self._sum_decrease
            up = self.statistic_up > self.threshold
            down = self.statistic_down > self.threshold
            self.drift_detected = {"up": up, "down": down, "both": up or down}[self.mode]
        return self.drift_detected
