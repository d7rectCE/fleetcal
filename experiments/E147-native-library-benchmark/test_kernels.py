"""Unit tests for E147's deterministic native numerical kernel."""

from __future__ import annotations

import numpy as np
import pytest
from kernels import LAWS, fit_ar, generate, native_scores, simulate_model, transform
from scipy.stats import wasserstein_distance


def test_generate_is_deterministic_prefix_stable_and_float64() -> None:
    for law in LAWS:
        first = generate(law, count=3, horizon=12, seed=918)
        second = generate(law, count=3, horizon=12, seed=918)
        extended = generate(law, count=5, horizon=12, seed=918)
        assert first.dtype == np.float64
        assert first.shape == (3, 12)
        assert np.array_equal(first, second)
        assert np.array_equal(first, extended[:3])


def test_model_generator_is_deterministic_and_meaned() -> None:
    first = simulate_model(4, 20, 12, phi=0.4, mean=3.0, innovation_sd=0.0)
    second = simulate_model(4, 20, 12, phi=0.4, mean=3.0, innovation_sd=0.0)
    assert np.array_equal(first, second)
    assert np.array_equal(first, np.full((4, 20), 3.0))


def test_fit_ar_centres_innovations_and_clips_phi() -> None:
    reference = np.array([4.0, -4.0] * 20)
    fitted = fit_ar(reference)
    assert fitted["mean"] == 0.0
    assert fitted["phi"] == -0.95
    assert fitted["innovation_sd"] > 0.0


def test_native_wasserstein_and_mae_match_scipy_oracle() -> None:
    reference = np.array([-3.0, -1.0, 2.0, 5.0])
    paths = np.array([[1.0, -2.0, 4.0, -5.0], [2.0, -3.0, 1.0, -4.0]])
    scores = native_scores(reference, paths, window=2)
    denominator = max(np.std(np.abs(reference), ddof=0), 0.001)
    for row in range(paths.shape[0]):
        for chunk in range(2):
            values = paths[row, 2 * chunk : 2 * chunk + 2]
            assert scores[row, chunk, 0] == pytest.approx(
                wasserstein_distance(np.abs(reference), np.abs(values)) / denominator,
                abs=1e-12,
            )
            assert scores[row, chunk, 1] == pytest.approx(np.mean(np.abs(values)), abs=1e-12)


def test_native_scores_handles_ties_constants_and_missing_chunks() -> None:
    reference = np.array([-2.0, 2.0, -2.0, 2.0])
    paths = np.array([[2.0, -2.0, 2.0, -2.0, np.nan, np.nan, 2.0, np.nan, np.nan, np.nan]])
    scores = native_scores(reference, paths, window=5)
    assert scores[0, 0, 0] == pytest.approx(0.0, abs=1e-12)
    assert scores[0, 0, 1] == pytest.approx(2.0, abs=1e-12)
    assert np.isnan(scores[0, 1]).all()


def test_transforms_are_paired_copies_and_deterministic() -> None:
    paths = np.ones((2, 12), dtype=np.float64)
    for mode in ("bias", "ramp", "scale", "rare", "recurrent"):
        changed = transform(paths, mode, seed=99)
        assert np.array_equal(changed[:, :6], paths[:, :6])
        assert np.array_equal(paths, np.ones((2, 12)))
        assert np.array_equal(changed, transform(paths, mode, seed=99))
    assert np.array_equal(transform(paths, "bias", 1)[:, 6:], np.full((2, 6), 2.0))
    assert np.array_equal(transform(paths, "scale", 1)[:, 6:], np.full((2, 6), 1.5))


@pytest.mark.parametrize(
    ("reference", "paths", "window"),
    [
        ([1.0], [[1.0, 2.0]], 1),
        ([1.0, np.nan], [[1.0, 2.0]], 1),
        ([1.0, 2.0], [[1.0, np.inf]], 1),
        ([1.0, 2.0], [[1.0, 2.0, 3.0]], 2),
    ],
)
def test_native_score_rejects_invalid_input(reference: object, paths: object, window: int) -> None:
    with pytest.raises(ValueError):
        native_scores(reference, paths, window)
