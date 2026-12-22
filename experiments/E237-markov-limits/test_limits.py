"""Deterministic tests only. No use of experimental seeds."""

import math
from fractions import Fraction as F

import numpy as np
import pytest
from limit_stats import correction, decision, summarize_seed
from local_ceiling import CHANGE, COST_ARRAY, RATIOS, draw, maxima, precise
from plan_level import enumerate_levels, outward, whole_paths
from tiny_tree import rank_audit, stopping_audit


def test_inclusive_rank_exact_nulls():
    data = rank_audit()
    assert data["cases"] == 84 and data["nonconstant_tied_words"] > 0 and data["equality_words"] > 0


def test_omitted_mass_and_rounded_counts():
    exact, _ = enumerate_levels(6, 3, 3, 9, 9, full_check=True)
    partial, _ = enumerate_levels(6, 3, 3, 2, 2, full_check=True)
    for name in exact:
        lo, hi, _ = exact[name]
        a, b, miss = partial[name]
        assert a <= lo <= hi <= b and 0 < miss and b - a >= miss / 3
        assert hi <= F(1, 3)
    assert whole_paths(2**59, 1, -59, 4, 2)[0] == 1
    assert whole_paths(5, 2, 3, 100, 2) == (40, 50)
    assert outward(F(1, 3), F(2, 3), 3) == ["0.333", "0.667"]


@pytest.mark.parametrize(
    "m,h,w,same", [(2, 4, 2, False), (1, 3, 1, False), (1, 3, 3, False), (1, 3, 2, True), (1, 5, 4, False)]
)
def test_stop_dynamic_and_mixture_identity(m, h, w, same):
    case = stopping_audit(m, h, w, same)
    assert case["max_error"] < 1e-12
    assert case["path_dates"] == 2 ** (h + m) * (h - w + 1)


def test_date_and_draw_endpoints():
    for s in (1, 192, 529):
        for j in (1, 719, 720, 718 + s, 719 + s, 1439):
            for bit in (0, 1):
                u = np.full((2, 1440), 0 if bit else 399, np.int64)
                p = ((24, 264) if j - 719 < s else (72, 312))[bit]
                u[:, j] = [p - 1, p]
                assert draw(u, np.array([s, s]))[:, j].tolist() == [1, 0]
    u[:, 0] = [59, 60]
    assert draw(u, np.array([1, 1]))[:, 0].tolist() == [1, 0]


def test_numerical_stress_mixed_signs_positive_sums():
    x = np.array([[0, 1] * 720, [0] * 1440, [1] * 1440, [1, 0] * 456 + [0] * 528], np.uint8)
    dates = np.array([529, 1, 192, 193], np.int64)
    z, detail = maxima(x, dates, 720, 192, CHANGE, RATIOS, COST_ARRAY, len(x))
    assert np.isfinite(detail).all() and (detail > 0).all()
    assert np.all((0 <= z) & (z <= 1)) and (z[:, :, 0, 1] == 1.0).all()
    for i, path in enumerate(x):
        target, full = precise(path, int(dates[i]))
        assert np.max(abs(z[i] - target)) < 1e-11
        assert np.max(abs(detail[i] / full - 1)) < 1e-11


def test_constant_scores_and_date_scope():
    x = np.zeros((2, 1440), np.uint8)
    all_one = np.ones(4)
    z, detail = maxima(x, np.array([1, 529]), 720, 192, all_one, np.ones((3, 4)), COST_ARRAY, 2)
    assert np.all(z[0] == z[1])
    assert np.all(z[:, :, 0, 1] == 1.0) and not z[:, :, 1:, :].any()
    assert z[0, 0, 0, 0] == pytest.approx(192 / 529)
    for t, count in ((1, 1), (192, 192), (193, 192), (529, 192), (530, 191), (720, 1)):
        assert detail[0, t - 1, 1] == pytest.approx(count / 529)
    assert np.all(detail[:, :, 0] == 1.0)


def test_strict_primary_rule_and_family():
    assert correction(100000) == pytest.approx(math.sqrt(math.log(3840) / 200000))
    z = np.zeros((2, 3, 16, 2))
    rows = [summarize_seed(z, k) for k in (0, 1)]
    assert len(rows[0]["rows"]) == 96 and rows[0]["best"]["upper"] == 1
    rows[0]["best"]["upper"] = 0.799
    rows[1]["best"]["upper"] = 0.8
    assert decision(rows) == "open"
    rows[1]["best"]["upper"] = 0.799
    assert decision(rows) == "excluded"
