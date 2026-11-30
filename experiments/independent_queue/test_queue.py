"""Scientific invariants and operational regression checks, outside active tests/."""

import json
from unittest import mock

import engine
import numpy as np
import pytest
import run_queue
import summary


def test_equal_integrated_loss_and_causal_onset():
    for amount, delta in (("010", 0.1), ("025", 0.25)):
        for shape, count in (("dense", 540), ("sparse27", 27), ("sparse5", 5), ("burst5", 5)):
            x = engine.loss_injection(f"{shape}_{amount}", np.random.default_rng(13))
            assert np.count_nonzero(x) == count
            assert not x[: engine.TAU].any()
            assert x.sum() == pytest.approx(delta * (engine.H - engine.TAU))


def test_whole_training_independent_per_cohort_and_no_seed_collision():
    tasks = engine.tasks()
    seeds = [(t["cid"], t["chunk"]) for t in tasks]
    assert len(set(seeds)) == len(seeds) == 14440
    for cfg in engine.bases():
        for cohort in (0, 1):
            selected = [
                t
                for t in tasks
                if t["cfg"]["base"] == cfg["base"] and t["cfg"]["cohort"] == cohort and t["cfg"]["stage"] == "train"
            ]
            assert sum(t["reps"] for t in selected) == 40000
        assert engine.threshold_path(dict(cfg, cohort=0)) != engine.threshold_path(dict(cfg, cohort=1))


def test_order_statistic_threshold_and_ties():
    maxima = np.arange(1000, dtype=float).reshape(1000, 1, 1, 1)
    thresholds = engine.thresholds_from_max(maxima, np.array([[0.05, 0.005, 0.025, 0.0025]]))
    assert np.all((maxima[..., None] >= thresholds).sum(axis=0) == [49, 4, 24, 1])
    tied = np.ones_like(maxima)
    assert np.all(engine.thresholds_from_max(tied, np.array([[0.05]])) > 1)


def test_score_path_crossings_and_prefix_causality():
    rng = np.random.default_rng(24)
    n = 2000
    x = np.r_[rng.normal(size=n), rng.normal(size=720)]
    threshold = np.full((8, 4), 3.0)
    maximum, hits = engine.score_path(x, n, threshold, np.arange(8))
    assert np.array_equal(maximum[:, None] >= threshold, hits < 720)
    later = x.copy()
    later[n + 300 :] += 20
    _, changed_hits = engine.score_path(later, n, threshold, np.arange(8))
    early = hits < 300
    assert np.array_equal(hits[early], changed_hits[early])
    assert hits[4].min() >= 167 and hits[5].min() >= 671


def test_reference_transform_does_not_use_future():
    rng = np.random.default_rng(29)
    n = 100
    panel = rng.normal(size=(10, 200))
    later = panel.copy()
    later[:, n:] += rng.normal(size=(10, 100)) * 20
    assert np.allclose(engine.panel_transform(panel, n)[:, :, :n], engine.panel_transform(later, n)[:, :, :n])
    x, w = rng.normal(size=(2, 200))
    loss = 3 + x + w + rng.normal(size=200)
    observed = x.copy()
    observed[n:] += 100
    f = x + w
    first = engine.context_transform(loss, x, w, f, n)
    second = engine.context_transform(loss, observed, w, f, n)
    assert np.allclose(first[:, :, :n], second[:, :, :n])


def test_generator_truth_nonnegative_and_context_null_separation():
    for base in engine.bases():
        for _, scene, _ in engine.scenes(base):
            data, truth, tau, extra, baseline = engine.generate(dict(base, scene=scene), np.random.default_rng(31))
            assert data.shape == (len(engine.variants(base)), engine.channels(base), base["n"] + 720)
            assert np.isfinite(data).all()
            assert np.all(data[0, : base["k"]] >= 0)
            assert np.array_equal(truth, extra.sum(axis=1) > 0)
            assert tau == (engine.TAU if truth.any() else engine.H)
            assert not extra[:, : engine.TAU].any()
            if base["group"] == "O" and scene == "covariate_shift":
                assert not truth.any()
                if base["link"] == "linear":
                    assert baseline == pytest.approx(0.36)
            if base["group"] == "O" and scene == "measurement_error":
                assert not truth.any() and baseline == 0


def test_panel_global_not_credited_to_models_and_budget():
    cfg = dict(next(c for c in engine.bases() if c["group"] == "N"), scene="mass100")
    k = cfg["k"]
    r = 4
    p = engine.probabilities(cfg)
    assert p[0, 1] * k + p[-1, 1] == pytest.approx(0.05)
    hits = np.full((r, 3, k + 1, 3, 2), 720, np.int16)
    hits[:, :, k, :, :] = 200
    data = {
        "hits": hits,
        "loss_before_alarm": np.zeros_like(hits, float),
        "changed": np.ones((r, k), bool),
        "tau": np.full(r, 180),
        "extra_loss": np.ones((r, k)),
        "baseline_delta": np.zeros(r),
    }
    rows = summary.metrics(cfg, data, "test")
    dual = [row for row in rows if row["method"].endswith("/dual")]
    assert all(row["found_fraction"] == 0 and row["global_found_rate"] == 1 and row["mean_V"] == 0 for row in dual)
    data["changed"][:] = False
    data["tau"][:] = 720
    rows = summary.metrics(dict(cfg, scene="null"), data, "test")
    assert all(row["mean_V"] == 1 for row in rows if row["method"].endswith("/dual"))


def test_composite_budget_and_earliest_crossing():
    cfg = dict(next(c for c in engine.bases() if c["group"] == "M"), scene="dense_025")
    hits = np.full((3, 1, 1, 8, 4), 720, np.int16)
    hits[:, 0, 0, 2, 2:] = 400
    hits[:, 0, 0, 7, 2:] = 250
    loss = np.asarray(hits, float)
    composite = [
        row
        for row in summary.decisions(cfg, {"hits": hits, "loss_before_alarm": loss})
        if row[0] == "raw/clip3_plus_tail"
    ]
    assert all(np.all(row[2] == 250) for row in composite)
    assert engine.probabilities(cfg)[0, 2] * 2 == 0.05


def test_atomic_json_retries_permission_only(tmp_path):
    path = tmp_path / "status.json"
    real_replace = run_queue.os.replace
    with mock.patch.object(run_queue.os, "replace", side_effect=[PermissionError("busy"), None]) as replace:
        run_queue.atomic_json(path, {"ok": True})
        assert replace.call_count == 2
    tmp = next(tmp_path.glob("*.tmp"))
    real_replace(tmp, path)
    assert json.loads(path.read_text()) == {"ok": True}
    with (
        mock.patch.object(run_queue.os, "replace", side_effect=OSError("disk error")),
        pytest.raises(OSError, match="disk error"),
    ):
        run_queue.atomic_json(path, {"ok": False})


def test_end_to_end_finite_thresholds_and_repeatability(tmp_path, monkeypatch):
    cache = tmp_path / "thresholds.npz"
    for group in ("M", "N", "O"):
        task = next(
            t
            for t in engine.tasks()
            if t["group"] == group and t["cfg"]["stage"] == "eval" and t["cfg"]["scene"] != "null"
        )
        task = dict(task, reps=2)
        cfg = task["cfg"]
        shape = (
            len(engine.variants(cfg)),
            engine.channels(cfg),
            len(engine.detector_indices(cfg)),
            engine.probabilities(cfg).shape[1],
        )
        np.savez(cache, thresholds=np.zeros(shape))
        monkeypatch.setattr(engine, "threshold_path", lambda *args: cache)
        first = engine.run_task(task)
        second = engine.run_task(task)
        assert all(np.array_equal(first[key], second[key]) for key in first)
        assert np.array_equal(first["maxima"][..., None] >= np.zeros(shape), first["hits"] < 720)
        output = tmp_path / f"{group}.npz"
        np.savez(output, **first, task=engine.canonical(task), manifest="test")
        run_queue.valid_result(output, task, "test")
