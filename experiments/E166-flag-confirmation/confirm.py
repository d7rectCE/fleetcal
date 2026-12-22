"""E166. Подтверждение на наблюдениях строго после причинного флага.

Для j-го флага в момент s проверяется текущий интервал s+1,...,t. Нуль
состоит в том, что сумма условных средних потери по полной истории парка
не превосходит 0.15 (t-s) + 0.30. Отношение произведений f(Y)/f(μ)
есть мартингал, доминирующий над E именно в моменты выполнения этого нуля.
Нельзя переносить минимум p на другой момент или перезапускать бюджет.

Времена и номера флагов начинаются с 1. Внутренний максимум ведётся в
логарифмах. Ограничение L сверху 1e100 применяется только при выдаче,
поэтому не меняет победителя при последующем падении статистики.
"""

import math
import sys
from dataclasses import dataclass

import numba
import numpy as np

B, C, R = 0.15, 0.30, 0.40
LAMBDA = (R - B) / (B * (1.0 - B))
LOG_ZERO = math.log1p(-LAMBDA * B)
LOG_ONE = math.log1p(LAMBDA * (1.0 - B))
CAP = 1e100
LOG_CAP = math.log(CAP)


@numba.extending.register_jitable(inline="always")
def _advance(log_score, number, start, count, previous_flag, t, loss):
    # Добавляем только флаг t−1. У всех кандидатов один и тот же множитель на t.
    if previous_flag:
        count += 1
        candidate = -LAMBDA * C - math.log(count * (count + 1.0))
        if candidate > log_score:
            log_score, number, start = candidate, count, t - 1
    increment = LOG_ONE if loss == 1 else LOG_ZERO if loss == 0 else math.log1p(LAMBDA * (loss - B))
    log_score += increment
    score = CAP if log_score >= LOG_CAP else math.exp(log_score)
    return log_score, number, start, count, score


@numba.njit
def trace(bits, flags) -> tuple[np.ndarray, np.ndarray]:
    """Вернуть L и время победившего флага на каждом такте, без сбросов.

    Входы — синхронные одномерные бинарные массивы uint8. Если нет флагов
    строго в прошлом, оба значения равны нулю. При равенстве сохраняется
    более ранний кандидат. Стоимость одного шага и рабочая память постоянны.
    """
    if bits.ndim != 1 or flags.ndim != 1 or len(bits) != len(flags):
        raise ValueError("Expected synchronized 1D sequences")
    scores = np.empty(len(bits), dtype=np.float64)
    starts = np.empty(len(bits), dtype=np.int64)
    log_score, number, start, count = -math.inf, 0, 0, 0
    previous_flag = False
    for i in range(len(bits)):
        loss, flag = bits[i], flags[i]
        if (loss != 0 and loss != 1) or (flag != 0 and flag != 1):
            raise ValueError("Expected binary losses and flags")
        log_score, number, start, count, score = _advance(log_score, number, start, count, previous_flag, i + 1, loss)
        scores[i], starts[i] = score, start
        previous_flag = flag == 1
    return scores, starts


@dataclass(frozen=True)
class Reading:
    """Номер j, время s и p без поправки относятся к текущему победителю."""

    time: int
    score: float
    flag_number: int
    flag_time: int
    flag_p: float | None

    @property
    def p(self) -> float:
        """Адресное p с поправкой за все флаги, до деления бюджета по адресам."""
        return 1.0 / max(1.0, self.score)


class Confirmation:
    """Обработка одного адреса, для локальных решений задайте level=0.05/K.

    update(Y_t, flag_t) возвращает текущий Reading. Атрибут first хранит
    снимок первого выпуска, даже если на следующем такте утверждение меняется.
    Для участия только в общем решении парка передайте level=None.
    """

    def __init__(self, level: float | None = 0.05):
        if level is not None and not 0 < level < 1:
            raise ValueError("Expected 0 < level < 1")
        self.level = level
        self.first: Reading | None = None
        self._time = self._number = self._start = self._count = 0
        self._log_score = -math.inf
        self._previous_flag = False

    def update(self, loss: float, flag: int) -> Reading:
        if not 0 <= loss <= 1 or flag not in (0, 1):
            raise ValueError("Expected loss in [0, 1] and binary flag")
        self._time += 1
        self._log_score, self._number, self._start, self._count, score = _advance(
            self._log_score, self._number, self._start, self._count, self._previous_flag, self._time, float(loss)
        )
        self._previous_flag = bool(flag)
        flag_p = None
        if self._number:
            log_e = self._log_score + math.log(self._number * (self._number + 1.0))
            flag_p = max(sys.float_info.min, math.exp(min(0.0, -log_e)))
        reading = Reading(self._time, score, self._number, self._start, flag_p)
        if self.first is None and self.level is not None and reading.p <= self.level:
            self.first = reading
        return reading


def fleet_p(scores) -> float:
    """Общее p одного такта. Включаются все K адресов, даже с нулевым L."""
    values = np.asarray(scores, dtype=np.float64)
    if values.ndim != 1 or not values.size or not np.all((values >= 0.0) & (values <= CAP)):
        raise ValueError("Expected a nonempty vector of finite scores from trace")
    return 1.0 / max(1.0, float(values.mean()))


@dataclass(frozen=True)
class FleetReading:
    """Один общий выпуск. Вклады адресов не означают их локальной значимости."""

    time: int
    p: float
    contributions: tuple[Reading, ...]


def first_fleet(bits, flags, level: float = 0.05) -> FleetReading | None:
    """Первое общее решение по матрицам время × адрес. Локальных выпусков нет."""
    bits, flags = np.asarray(bits), np.asarray(flags)
    if bits.ndim != 2 or not bits.shape[1] or flags.shape != bits.shape or not 0 < level < 1:
        raise ValueError("Expected equal time-by-address matrices, K >= 1 and 0 < level < 1")
    states = [Confirmation(level=None) for _ in range(bits.shape[1])]
    for t, (losses, signals) in enumerate(zip(bits, flags), start=1):
        rows = tuple(state.update(y, s) for state, y, s in zip(states, losses, signals))
        p = fleet_p([row.score for row in rows])
        if p <= level:
            return FleetReading(t, p, rows)
    return None


def self_test():
    """Прямой перебор всех интервалов, включая конкурирующие флаги."""
    paths = [
        ("11110", "00001"),
        ("101111111000", "110010001001"),
        ("0000011111110000", "1000101000000100"),
        ("111111110000001", "111111111111111"),
    ]
    for values, signals in paths:
        bits, flags = [np.array(list(s), dtype=np.uint8) for s in (values, signals)]
        scores, starts = trace(bits, flags)
        state = Confirmation()
        first = None
        for t in range(1, len(bits) + 1):
            best, j, s, p = 0.0, 0, 0, None
            for number, start in enumerate(np.flatnonzero(flags[: t - 1]) + 1, start=1):
                e = math.exp(-10 / 17) * math.prod(8 / 3 if bit else 12 / 17 for bit in bits[start:t])
                weighted = e / (number * (number + 1))
                if weighted > best:
                    best, j, s, p = weighted, number, start, min(1.0, 1.0 / e)
            row = state.update(bits[t - 1], flags[t - 1])
            assert row.time == t and row.flag_number == j and row.flag_time == starts[t - 1] == s
            np.testing.assert_allclose([row.score, scores[t - 1]], best, rtol=1e-13)
            if p is None:
                assert row.flag_p is None
            else:
                assert math.isclose(row.flag_p, p, rel_tol=1e-13)
            if first is None and best >= 20:
                first = row
            assert state.first == first

    bits = np.ones((10, 2), dtype=np.uint8)
    flags = np.zeros_like(bits)
    assert first_fleet(bits, flags) is None
    flags[0, 0] = 1
    result = first_fleet(bits, flags)
    assert result is not None and result.time == 7
    assert math.isclose(result.p, 4 * math.exp(10 / 17) * (3 / 8) ** 6)
    assert result.contributions[0].flag_time == 1 and result.contributions[1].flag_time == 0


if __name__ == "__main__":
    self_test()
