"""Scientific and restart invariants for the Stage 1 follow-up experiments."""

import sys
from pathlib import Path

import numpy as np
import pytest

QUEUE = Path(__file__).resolve().parents[1] / "experiments" / "stage1_queue"
sys.path.insert(0, str(QUEUE))
import engine
from run_queue import valid_result

from fleetcal.calib import calibrate, pvalues_from_max, thresholds
from fleetcal.detectors import first_cross, path_max, spec_arrays


def test_manifest_unique_and_repeats():
    tasks = engine.tasks()
    assert len(tasks) == 3400
    assert len({(t["group"], t["cid"], t["chunk"]) for t in tasks}) == len(tasks)
    assert {g: sum(t["reps"] for t in tasks if t["group"] == g) for g in "BCD"} == {"B": 90000, "C": 4200, "D": 5000}


def test_t_bootstrap_reproducible_and_seed_sensitive():
    ref = np.random.default_rng(53).standard_t(3, 2000)
    a = calibrate(ref, "sieve_t", 720, 32, 143, specs=engine.SPECS)
    b = calibrate(ref, "sieve_t", 720, 32, 143, specs=engine.SPECS)
    c = calibrate(ref, "sieve_t", 720, 32, 144, specs=engine.SPECS)
    assert np.array_equal(a, b)
    assert not np.array_equal(a, c)
    assert np.isfinite(a).all()


def test_pvalues_and_first_alarm_agree_at_used_levels():
    rng = np.random.default_rng(13)
    boot = path_max(rng.normal(size=(10000, 720)), engine.SPECS)
    for shift in (0, 0.1, 0.5):
        z = rng.normal(size=720) + shift
        p = pvalues_from_max(boot, path_max(z, engine.SPECS))
        for q, thr in zip(engine.LEVELS, thresholds(boot, engine.LEVELS), strict=True):
            assert np.array_equal(first_cross(z, thr, engine.SPECS) < 720, p <= q)


def test_population_transform_does_not_depend_on_monitor():
    rng = np.random.default_rng(3)
    z = rng.normal(size=2720)
    changed = z.copy()
    changed[2000:] += 10
    assert np.array_equal(engine.population_abs(z)[:2000], engine.population_abs(changed)[:2000])
    samples = engine.population_abs(rng.normal(size=100000))
    assert abs(samples.mean()) < 0.02
    assert abs(samples.std() - 1) < 0.02


def test_oracle_exchangeability_independent_observation_implementation():
    kinds, params = spec_arrays(engine.FLEET_SPECS)
    boot = engine.oracle_slow(2000, 2000, 720, 54, kinds, params)
    rng = np.random.default_rng(75)
    observed = []
    for _ in range(250):
        x = engine.slow_observation(rng)
        observed.append(path_max(engine.standardize(x[:2000], x[2000:]), engine.FLEET_SPECS))
    p = np.array([pvalues_from_max(boot, x) for x in observed])
    # Broad predeclared sanity check of independent implementations, not level acceptance.
    assert np.all((p.mean(axis=0) > 0.40) & (p.mean(axis=0) < 0.60))


def test_restart_rejects_wrong_metadata(tmp_path):
    task = engine.tasks()[0]
    file = tmp_path / "part.npz"
    np.savez(file, task=engine.canonical(task), manifest="a", p=np.ones((task["reps"], 5)))
    valid_result(file, task, "a")
    with pytest.raises(ValueError, match="Metadata"):
        valid_result(file, task, "b")


def test_smoke_reproduces_with_same_seed_and_new_seed_changes():
    task = dict(engine.tasks()[0], reps=1)
    task["cfg"] = dict(task["cfg"], b=16)
    a = engine.run_task(task)
    b = engine.run_task(task)
    assert np.array_equal(a["p"], b["p"])
    # Different chunk generates a distinct independent stream even for same config.
    assert not np.array_equal(
        engine.rng_for(task).normal(size=20), engine.rng_for(dict(task, chunk=99)).normal(size=20)
    )


def test_adwin_e01_integration_matches_direct_river(monkeypatch):
    import importlib.util

    from river.drift import ADWIN

    path = QUEUE.parent / "E01-feasibility" / "exps.py"
    spec = importlib.util.spec_from_file_location("stage1_e01_audit", path)
    old = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    rng = np.random.default_rng(933)
    x = rng.normal(size=old.N_REF + old.H)
    # Changes during warmup and monitor exercise the boundary and repeated alarms.
    x[old.N_REF // 2 :] += 3
    x[old.N_REF + 100 :] += 5
    x[old.N_REF + 400 :] -= 7
    monkeypatch.setattr(old, "ar1", lambda *a, **kw: x[None, :])
    monkeypatch.setattr(old, "oracle_thresholds", lambda: np.full((len(old.K_LEVELS), len(old.DETECTORS)), 1e9))
    result = old.run_e1({"phi": 0.6, "noise": "gauss", "kswin_streams": 0}, 1, rng)
    ref = x[: old.N_REF]
    detector = ADWIN()
    expected = 0
    for i, value in enumerate((x - ref.mean()) / ref.std()):
        detector.update(value)
        expected += int(i >= old.N_REF and detector.drift_detected)
    assert expected >= 1
    assert result["river_counts"][0, 0] == expected


def test_summary_all_axes_and_incomplete_rejection(tmp_path, monkeypatch):
    import csv
    import hashlib
    import json

    import run_queue
    import summarize

    tasks = []
    for group, kind in (("B", "power"), ("C", "paired"), ("D", "slow")):
        t = next(t for t in engine.tasks() if t["group"] == group and t["cfg"]["kind"] == kind)
        tasks.append(dict(t, reps=2))
    pinned = {"tasks": tasks}
    digest = hashlib.sha256(engine.canonical(pinned).encode()).hexdigest()
    dest = tmp_path / "queue"
    dest.mkdir()
    (dest / "manifest.json").write_text(json.dumps(pinned), encoding="utf-8")
    monkeypatch.setattr(summarize, "HERE", dest)
    monkeypatch.setattr(run_queue, "manifest", lambda: pinned)

    def path(t):
        return tmp_path / engine.FOLDERS[t["group"]] / "results" / f"{t['cid']}.npz"

    monkeypatch.setattr(run_queue, "result_path", path)
    for t in tasks:
        shape = {"B": (2, 5), "C": (2, 2, 2, 100, 2), "D": (2, 2, 2)}[t["group"]]
        p = np.full(shape, 0.9)
        p[0] = 0.0001
        extra = {}
        if t["group"] == "B":
            extra = {"hits": np.array([np.full((3, 5), 50), np.full((3, 5), 720)]), "tau": np.array([100, 100])}
        names = engine.SPECS if t["group"] == "B" else engine.FLEET_SPECS
        path(t).parent.mkdir(parents=True)
        np.savez(
            path(t),
            p=p,
            task=engine.canonical(t),
            manifest=digest,
            det_names=np.array([s.name for s in names]),
            **extra,
        )
    summarize.main()
    with (tmp_path / engine.FOLDERS["C"] / "report" / "summary.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    assert float(rows[0]["mean_V"]) == 50.0
    assert rows[0]["nonzero_parks"] == "1"
    assert float(rows[-1]["mean_V"]) == 0.0
    path(tasks[-1]).unlink()
    with pytest.raises(ValueError, match="Incomplete"):
        summarize.main()
