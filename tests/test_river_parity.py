"""Сверка собственного Page-Hinkley с river и связь вариантов с CUSUM."""

import numpy as np
import pytest
import river.drift as rd

from fleetcal.detectors import CUSUM, PH_RUN, DetectorSpec, path_max
from fleetcal.pagehinkley import PageHinkley


def stream(seed: int, n: int = 3000) -> np.ndarray:
    rng = np.random.default_rng(seed)
    x = rng.standard_normal(n)
    x[n // 2 :] += 0.8
    return x


@pytest.mark.parametrize("mode", ["up", "down", "both"])
@pytest.mark.parametrize("seed", range(5))
def test_page_hinkley_matches_river(mode, seed):
    params = {"min_instances": 30, "delta": 0.005, "threshold": 20.0, "alpha": 1 - 0.0001, "mode": mode}
    ours, ref = PageHinkley(**params), rd.PageHinkley(**params)
    alarms_ours, alarms_ref = [], []
    for i, v in enumerate(stream(seed) * (-1 if mode == "down" else 1)):
        if ours.update(float(v)):
            alarms_ours.append(i)
        ref.update(float(v))
        if ref.drift_detected:
            alarms_ref.append(i)
    assert alarms_ours == alarms_ref
    assert alarms_ours, "сдвиг должен быть найден"


def test_river_defaults_match():
    ours, ref = PageHinkley(), rd.PageHinkley()
    for v in stream(11):
        ours.update(float(v))
        ref.update(float(v))
        assert ours.drift_detected == ref.drift_detected


def test_fixed_reference_is_cusum():
    """С фиксированной референсной выборкой и alpha = 1 статистика Page-Hinkley равна CUSUM."""
    z = stream(3, 800)
    ph = PageHinkley(min_instances=1, delta=0.5, threshold=1e9, alpha=1.0, mode="up", reference_mean=0.0)
    stats = []
    for v in z:
        ph.update(float(v))
        stats.append(ph.statistic_up)
    s, cus = 0.0, []
    for v in z:
        s = max(0.0, s + v - 0.5)
        cus.append(s)
    # CUSUM отсчитывает минимум от нуля, Page-Hinkley – от первого значения: после первого обнуления они совпадают
    k = int(np.argmax(np.array(cus) == 0.0))
    assert np.allclose(stats[k:], cus[k:])


def test_kernel_matches_python_running_mean_variant():
    z = stream(5, 720)
    ph = PageHinkley(min_instances=30, delta=0.1, threshold=1e9, alpha=1.0, mode="up")
    best = -np.inf
    for v in z:
        ph.update(float(v))
        if ph._n >= 30:
            best = max(best, ph.statistic_up)
    got = path_max(z, (DetectorSpec(PH_RUN, 0.1),))[0]
    assert np.isclose(got, best)


def test_running_mean_variant_ignores_constant_shift():
    """Постоянный сдвиг всего периода не меняет статистику варианта river, но меняет CUSUM."""
    z = np.random.default_rng(1).standard_normal(720)
    specs = (DetectorSpec(PH_RUN, 0.1), DetectorSpec(CUSUM, 0.1))
    base, shifted = path_max(z, specs), path_max(z + 1.0, specs)
    assert np.isclose(base[0], shifted[0])
    assert shifted[1] > base[1] + 100
