"""Independent small cases for E230. No raw streams or fitted laws."""

from math import exp, inf, log

import numpy as np
import pytest
from risk import (
    EPS,
    GRID,
    Draw,
    Q,
    analytic,
    bad_fraction,
    draw,
    evaluate,
    factors,
    integral,
    modes,
    point_p,
)
from run import design
from scipy.integrate import quad
from scipy.stats import gamma
from witnesses import certificates, guard_quantile_check, panels


@pytest.mark.parametrize("a", [0.07, 0.3, 0.51, 0.73, 1, 3])
@pytest.mark.parametrize("r", [1 / 30, 1, 30])
def test_integrate_conditioning_on_sum_and_uniform_proportion(a, r):
    # For two exponentials, X1/(X1+X2) is independent of the sum and uniform.
    # Given the proportion u>=1/2, threshold = sum * max(u,a).
    expected = 2 * quad(lambda u: (1 + r * max(a, u)) ** -2, 0.5, 1, points=[a])[0]
    assert integral(2, a, r) == pytest.approx(expected, abs=1e-12)
    assert integral(1, a, r) == pytest.approx(1 / (1 + r * max(1, a)), abs=1e-12)
    for pi in [0.01, 0.55, 1]:
        x = log(pi * 2000)
        expected = 2 * quad(lambda u, x=x: gamma.cdf(x / max(a, u), 2), 0.5, 1, points=[a])[0]
        assert bad_fraction(2, a, pi) == pytest.approx(expected, abs=1e-12)
    assert bad_fraction(2, a, 0.0001) == 0


@pytest.mark.parametrize("model", GRID["models"])
def test_empty_and_absent_periods(model):
    rng = np.random.default_rng(42)
    sample = draw(rng, 100, 12, 0.0, model)
    assert sample.unpack(1) == [-inf] * 12
    sample.query[5] = 1000000.0
    for mode in modes(model):
        hit, risk, _ = evaluate(sample, sample.stats(mode == "bins"), model, 0.3, mode, False)
        assert not hit.any() and not risk.any()
    full = draw(rng, 100, 12, 1, model)
    full.query[:] = -inf
    assert (full.counts * full.g == 12).all()
    assert np.isfinite(full.raw).all() and (full.raw > 0).all()
    for mode in modes(model):
        assert not evaluate(full, full.stats(mode == "bins"), model, 1, mode, False)[0].any()


@pytest.mark.parametrize("model", ["geometric", "quantized"])
def test_lattice_cutoff_includes_exact_equality(model):
    # k=1, B=12, T=13. Tail=2/13 * 13/(13+3987) exactly q.
    score = 1 if model == "geometric" else EPS
    old = 12 + score
    x = 3987 + score
    sample = Draw(12, 1, np.ones(2, dtype=int), np.array([old, old]), np.array([x - 1, x]))
    hit, _, edge = evaluate(sample, sample.stats(True), model, 1, "bins", False)
    assert hit.tolist() == [False, True] and edge.tolist() == [3987, 3987]
    bank = [old] + [-inf] * 11
    assert point_p(bank, x, True, False)[1] == Q
    assert point_p(bank, x - 1, True, False)[1] > Q


@pytest.mark.parametrize("guard", [False, True])
def test_posterior_by_products_of_densities(guard):
    vals = np.array([0.3, 0.5, 5.0, 3.0, 20.0, 4.0, 5.0, 2.0, 2.0, 0.4, 0.6, 0.8])
    sample = Draw(12, 1, np.array([12]), vals, np.array([100.0]))
    likelihoods = np.array([np.prod(np.exp(-vals)), np.prod(np.exp(-vals / 30) / 30)])
    for model in ["shared_all", "bank_switch", "iid_mix"]:
        _, risk, edge = evaluate(sample, sample.stats(False), model, 0.55, "point", guard)
        weights = np.array([0.98, 0.02])
        if model == "shared_all":
            weights *= likelihoods
        expected = np.average(np.exp(-edge[0] / np.array([1, 30])), weights=weights)
        assert risk[0] == pytest.approx(0.55 * expected, rel=1e-12, abs=1e-100)


@pytest.mark.parametrize("guard", [False, True])
def test_cluster_integral_against_single_cluster(guard):
    pi = 0.3
    a = factors(6, guard)[6] * 6
    row = analytic(6, pi, "clusters6", guard)
    assert row["marginal"] == pytest.approx(pi**2 / (1 + max(a, 1)))
    assert row["bad_banks"] == pytest.approx(pi * (1 - exp(-log(pi * 2000) / max(a, 1))))


def test_ragged_statistics_and_ties():
    sample = Draw(12, 6, np.array([0, 1, 0, 2, 0]), np.array([1.5, 2.1, 1.0]), np.full(5, 5))
    k, t, peak = sample.stats(True)
    assert k.tolist() == [0, 6, 0, 12, 0]
    assert t.tolist() == [0, 12, 0, 24, 0]
    assert peak.tolist() == [0, 2, 0, 3, 0]
    assert sample.unpack(3) == [2.1] * 6 + [1.0] * 6
    rank, p = point_p(sample.unpack(3), 2.1, False, False)
    assert rank == p and float(rank) == 7 / 13


def test_certificates_and_design():
    assert guard_quantile_check()["k_checked"] == 120
    assert design(GRID["n"])["rows"] == 720
    assert certificates()["clusters6"]["both_marginal_lower"] > Q
    assert panels()["max_EV_iid"] < 0.05
    assert any(float(row["EV_19_copies_independent_query"]) > 0.05 for row in panels()["rows"])


@pytest.mark.parametrize("b", GRID["B"])
@pytest.mark.parametrize("pi", GRID["pi"])
def test_shape_bound_and_shared_scale_invariance(b, pi):
    for guard in (False, True):
        base = analytic(b, pi, "exp", guard)
        assert 0 < base["marginal"] <= float(Q) + 1e-15
        assert base["marginal"] == analytic(b, pi, "shared_all", guard)["marginal"]
        if guard:
            assert base["bad_banks"] <= GRID["delta"] + 1e-12
