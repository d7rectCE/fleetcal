"""Independent small reference implementations and queue invariants."""

import json
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import mechanism_engine as m

from fleetcal.detectors import path_max, spec_arrays


def test_fixed_grid():
    tasks = m.tasks()
    assert len(tasks) == 9000
    assert len({(t["group"], t["cid"], t["chunk"]) for t in tasks}) == len(tasks)
    assert {g: sum(t["reps"] for t in tasks if t["group"] == g) for g in "EFGH"} == {
        "E": 20000,
        "F": 24000,
        "G": 5000,
        "H": 20000,
    }
    assert len([t for t in tasks if t["chunk"] == 0]) == 18


def test_root_stabilization_scales_all_roots():
    coefficients = np.array([1.3, -0.1])
    fixed, radius, repair = m.stable(coefficients)
    roots = np.roots(np.r_[1, -fixed])
    assert repair == 1 and radius > 1
    assert np.isclose(max(abs(roots)), 0.999)
    fixed, radius, repair = m.stable([0.6])
    assert repair == 0 and np.array_equal(fixed, [0.6])


def test_absolute_bootstrap_matches_independent_scalar_generation():
    seed, n, h, b, burn = 811, 40, 200, 7, 10
    kinds, params = spec_arrays(m.SPECS)
    got = m._model_boot(np.array([0.6]), 0.0, 0.8, 2.5, n, h, b, seed, True, 0.25, burn, kinds, params)
    rng = np.random.RandomState(seed)
    expected = []
    for _ in range(b):
        values, previous = [], 0.0
        for _ in range(burn + n + h):
            previous = 0.6 * previous + 0.8 * rng.normal()
            values.append(abs(previous + 2.5))
        values = np.asarray(values[burn:])
        ref, mon = values[:n], values[n:]
        expected.append(path_max((mon - ref.mean()) / ref.std() + 0.25, m.SPECS))
    assert np.allclose(got, expected, rtol=1e-10, atol=1e-10)


def test_double_bootstrap_matches_python_nested_reference():
    seed, n, h, inner, outer, delta = 431, 60, 200, 7, 9, 0.5
    kinds, params = spec_arrays(m.SPECS)
    got = m.double_one(n, h, inner, outer, delta, seed, kinds, params)
    rng = np.random.RandomState(seed)

    def sample(phi):
        previous = rng.normal()
        result = []
        for _ in range(n + h):
            previous = phi * previous + np.sqrt(1 - phi * phi) * rng.normal()
            result.append(previous)
        return np.asarray(result)

    def fit(ref):
        x = ref - ref.mean()
        return float(np.clip(np.dot(x[1:], x[:-1]) / np.dot(x[:-1], x[:-1]), -0.995, 0.995))

    def score(x, shift=0):
        ref, mon = x[:n], x[n:]
        return path_max((mon + shift - ref.mean()) / ref.std(), m.SPECS)

    def inner_p(phi, obs):
        simulated = np.array([score(sample(phi)) for _ in range(inner)])
        return (1 + (simulated >= obs).sum(axis=0)) / (inner + 1)

    observed = sample(0.6)
    phi = fit(observed[:n])
    base = inner_p(phi, score(observed, delta))
    p_star = []
    for _ in range(outer):
        x = sample(phi)
        p_star.append(inner_p(fit(x[:n]), score(x)))
    p_star = np.array(p_star)
    adjusted = (1 + (p_star <= base).sum(axis=0)) / (outer + 1)
    assert np.array_equal(got[0], base)
    assert np.array_equal(got[1], adjusted)
    assert np.array_equal(got[2], (p_star == base).sum(axis=0))


@pytest.mark.parametrize("group", list("EFGH"))
def test_each_group_deterministic_and_valid(group):
    t = next(t for t in m.tasks() if t["group"] == group)
    task = dict(t, reps=1, cfg=dict(t["cfg"], b=16, **({"outer": 7} if group == "G" else {})))
    a, b = m.run_task(task), m.run_task(task)
    assert np.array_equal(a["p"], b["p"])
    assert np.isfinite(a["p"]).all()
    assert np.all((a["p"] > 0) & (a["p"] <= 1))
    assert not np.array_equal(m.rng_for(task).normal(size=20), m.rng_for(dict(task, chunk=999)).normal(size=20))
    if group == "H":
        assert np.all(a["p"][:, 1] >= a["p"][:, 0])
        assert np.all(a["p"][:, 3] >= a["p"][:, 2])


def test_summary_writes_all_groups_and_rejects_missing(tmp_path, monkeypatch):
    import hashlib

    import mechanism_summary as summary
    import run_queue

    tasks = [dict(next(t for t in m.tasks() if t["group"] == g), reps=2) for g in "EFGH"]
    pinned = {"tasks": tasks}
    digest = hashlib.sha256(m.canonical(pinned).encode()).hexdigest()
    here = tmp_path / "mechanism_queue"
    here.mkdir()
    (here / "manifest.json").write_text(json.dumps(pinned), encoding="utf-8")
    monkeypatch.setattr(summary, "HERE", here)
    monkeypatch.setattr(run_queue, "manifest", lambda: pinned)

    def result_path(t):
        return tmp_path / m.FOLDERS[t["group"]] / "results" / f"{t['cid']}.npz"

    monkeypatch.setattr(run_queue, "result_path", result_path)
    for t in tasks:
        arms = {"E": 4, "F": 3, "G": 2, "H": 4}[t["group"]]
        p = np.ones((2, arms, 2))
        result_path(t).parent.mkdir(parents=True)
        np.savez(
            result_path(t),
            p=p,
            variants=np.array([str(i) for i in range(arms)]),
            det_names=np.array([s.name for s in m.SPECS]),
            task=m.canonical(t),
            manifest=digest,
        )
    summary.main()
    for folder in m.FOLDERS.values():
        assert (tmp_path / folder / "report" / "REPORT.md").exists()
        assert (tmp_path / folder / "report" / "rates.png").stat().st_size > 1000
    result_path(tasks[-1]).unlink()
    with pytest.raises(ValueError, match="Incomplete"):
        summary.main()
