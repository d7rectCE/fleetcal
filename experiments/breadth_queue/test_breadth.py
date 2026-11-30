"""Scientific invariants for the new queue, isolated from pinned old tests."""

import breadth_engine as e
import numpy as np


def test_scores_and_crossings():
    z = np.random.default_rng(8).normal(size=e.H)
    maximum, _ = e.measure(z, np.full((12, 2), np.inf))
    for d, length in ((4, 24), (5, 168), (6, 672)):
        expected = np.convolve(z, np.ones(length) / length, mode="valid")
        assert np.isclose(maximum[d], expected.max())
    thresholds = np.column_stack([maximum - 1e-8, maximum + 1e-8])
    _, hits = e.measure(z, thresholds)
    assert np.all(hits[:, 0] < e.H)
    assert np.all(hits[:, 1] == e.H)


def test_threshold_discrete_ties():
    boot = np.array([[0.0, 1.0], [1.0, 1.0], [2.0, 1.0], [3.0, 1.0]])
    threshold = e.threshold_from_max(boot, [0.2, 0.4])
    for obs in (np.array([2.0, 1.0]), np.array([4.0, 2.0])):
        p = (1 + (boot >= obs).sum(axis=0)) / 5
        assert np.array_equal(obs[:, None] >= threshold, p[:, None] <= [0.2, 0.4])


def test_season_fit_does_not_use_monitoring():
    rng = np.random.default_rng(3)
    n = 2000
    t = np.arange(n + e.H)
    driver = e.seasonal_driver(t, "multi")
    context = driver + 0.15 * rng.normal(size=len(t))
    x = 6 + np.abs(rng.normal(size=len(t))) + 0.6 * context
    a = e.transform_single(x, context, driver, t, n)
    x[n:] += 2.0
    b = e.transform_single(x, context, driver, t, n)
    assert np.allclose(a[..., :n], b[..., :n])
    assert np.allclose(b[..., n:] - a[..., n:], 2.0)
    assert np.allclose(a[2], a[3])  # monthly and annual cycles intentionally not fit on 2000 h


def test_seeds_stages_and_cohorts_are_disjoint():
    tasks = e.tasks()
    assert len({(t["cid"], t["chunk"]) for t in tasks}) == len(tasks)
    for cfg in e.bases():
        ids = {
            stage: {t["cid"] for t in tasks if t["cfg"]["base"] == cfg["base"] and t["cfg"]["stage"] == stage}
            for stage in ("train", "eval")
        }
        assert not ids["train"] & ids["eval"]


def test_null_and_mass_truth():
    cfg = {"group": "K", "noise": "ar03", "n": 2000, "k": 10, "rho": 0.6, "hetero": True, "scene": "mass60"}
    paths, changed, tau = e.generate(cfg, np.random.default_rng(3))
    assert paths.shape == (4, 10, 2720)
    assert changed.sum() == 6 and tau == 180
    assert np.isfinite(paths).all()


def test_calendar_is_not_fixed_thirty_days():
    t = np.arange(24 * 90)
    assert not np.allclose(e.seasonal_driver(t, "calendar"), e.seasonal_driver(t, "month"))


def test_model_boot_reproducible():
    a = e.model_maxima(np.array([0.3]), 0.0, 1.0, 200, 9, 33)
    b = e.model_maxima(np.array([0.3]), 0.0, 1.0, 200, 9, 33)
    assert np.array_equal(a, b) and np.isfinite(a).all()
