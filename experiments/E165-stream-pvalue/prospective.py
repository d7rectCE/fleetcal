"""E165. Проверка только на наблюдениях, поступивших после флага.

Флаг в момент s может зависеть от всей доступной к s информации F_s, включая
бинарную потерю Y_s. Первое подтверждающее наблюдение имеет номер s+1.
Для t > s требуется P(Y_t=1 | F_{t-1}) <= 0.075 + 0.25 Y_{t-1}, где фильтрация
включает все потоки и прошлые решения. Маргинального ограничения недостаточно.
Альтернатива 0.45 + 0.25 * 0.55 Y_{t-1} выше допуска в обоих состояниях,
поэтому условное среднее каждого отношения правдоподобия при нуле не больше 1.
"""

import math

import numba
import numpy as np


@numba.njit(inline="always")
def _factor(previous, bit):
    p0 = 0.075 + 0.25 * previous
    p1 = 0.45 + 0.25 * 0.55 * previous
    return p1 / p0 if bit else (1.0 - p1) / (1.0 - p0)


@numba.njit
def post_evidence(bits, flags) -> np.ndarray:
    """Вернуть текущую сумму свидетельств по всем ранее поставленным флагам.

    Входы — синхронные одномерные массивы uint8 из нулей и единиц. Каждый
    флаг j=1,2,... получает вес 1/(j(j+1)). На следующем такте у всех
    открытых ветвей один множитель, достаточно хранить их сумму и счётчик.
    Сумма после умножения ограничивается сверху 1e100. Новый флаг на том же
    такте не влияет на выход. Повторный флаг не закрывает предыдущие проверки.

    При общем нуле добавление неиспользованного резерва весов образует
    неотрицательный супермартингал с начальным значением 1. Выход не включает
    резерв, а значит не превосходит его вместе с открытыми ветвями.
    Для p по всему ряду используют 1/max(1, max_{u<=t} выход[u]).
    """
    if bits.ndim != 1 or flags.ndim != 1 or len(bits) != len(flags):
        raise ValueError("Expected two one-dimensional arrays of equal length")

    out = np.empty(len(bits), dtype=np.float64)
    evidence = 0.0
    count = 0
    for t in range(len(bits)):
        if (bits[t] != 0 and bits[t] != 1) or (flags[t] != 0 and flags[t] != 1):
            raise ValueError("Losses and flags must be binary")
        if t and count:
            evidence = min(1e100, evidence * _factor(bits[t - 1], bits[t]))
        out[t] = evidence
        if flags[t]:
            count += 1
            evidence += 1.0 / (count * (count + 1.0))
    return out


class PostFlagP:
    """Условное p для одного флага без поправки за выбор среди многих флагов.

    Создайте PostFlagP(Y_s) в момент флага. Передавайте в update по одному
    Y_{s+1}, Y_{s+2}, ... в порядке поступления. По неравенству Вилля обратный
    максимум произведения с начальным значением 1 даёт p, действительное
    при произвольной остановке условно на F_s. Нельзя выбрать флаг задним
    числом, просмотрев последующие потери. Нижняя граница вывода 1e-100.
    """

    def __init__(self, bit_at_flag: int):
        if bit_at_flag not in (0, 1):
            raise ValueError("Expected binary loss at the flag")
        self.previous = int(bit_at_flag)
        self.log_evidence = 0.0
        self.p = 1.0

    def update(self, bit: int) -> float:
        """Добавить одну новую потерю и вернуть p с момента флага."""
        if bit not in (0, 1):
            raise ValueError("Expected binary loss")
        self.log_evidence += math.log(_factor(self.previous, int(bit)))
        self.previous = int(bit)
        if self.log_evidence > 0.0:
            self.p = min(self.p, max(1e-100, math.exp(-self.log_evidence)))
        return self.p


def self_test():
    bits = np.array([0, 1, 1, 0, 1], dtype=np.uint8)
    flags = np.array([1, 1, 0, 1, 1], dtype=np.uint8)
    # Множители для 0→1, 1→1, 1→0 равны 6, 47/26, 11/18.
    second = (3 + 1 / 6) * 47 / 26
    third = second * 11 / 18
    expected = [0, 3, second, third, (third + 1 / 12) * 6]
    np.testing.assert_allclose(post_evidence(bits, flags), expected, rtol=1e-14)
    np.testing.assert_array_equal(post_evidence(bits, np.zeros_like(flags)), np.zeros(len(bits)))
    single = PostFlagP(bits[0])
    p2 = 26 / (6 * 47)
    np.testing.assert_allclose(
        [single.p] + [single.update(y) for y in bits[1:]], [1, 1 / 6, p2, p2, p2 * 18 / (11 * 6)], rtol=1e-14
    )


if __name__ == "__main__":
    self_test()
