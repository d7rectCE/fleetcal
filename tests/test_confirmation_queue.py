"""E01P invariants and negative controls; only small bootstrap tests, never full evaluation."""

import copy
import json
import os
import sys
from pathlib import Path

QUEUE = Path(__file__).resolve().parents[1] / "experiments" / "confirmation_queue"
for variable in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "NUMBA_NUM_THREADS",
):
    os.environ[variable] = "1"
_cache_path = str(QUEUE / "preflight" / "nc")
os.environ["NUMBA_CACHE_DIR"] = ("\\\\?\\" + _cache_path) if os.name == "nt" else _cache_path
sys.path.insert(0, str(QUEUE))

import confirmation_engine as ce
import confirmation_runner as cr
import confirmation_summary as cs
import numpy as np
import pytest
from mechanism_engine import boot as frozen_boot
from mechanism_engine import fit_model as frozen_fit
from scipy.stats import binom

from fleetcal.calib import calibrate, pvalues_from_max, thresholds
from fleetcal.detectors import first_cross, path_max
from fleetcal.sim import ar1


def small_task(dgp="ar1_t3", scale=1.0):
    task = next(t for t in ce.tasks() if t["cfg"]["dgp"] == dgp and t["cfg"]["scale"] == scale)
    return dict(task, cfg=dict(task["cfg"], b=16), reps=2, purpose="unit_test")


def test_budget_and_seed_collisions():
    plan = ce.tasks()
    assert ce.validate_seed_plan(plan) == {
        "tasks": 2400,
        "seed_configurations": 12,
        "repeats": 24000,
        "unique_bootstrap_seeds": 24000,
    }
    for dgp in ("ar1_t3", "arma11_t3"):
        assert sum(t["reps"] for t in plan if t["cfg"]["dgp"] == dgp and t["cfg"]["kind"] == "null") == 10000
    with pytest.raises(ValueError, match="collision"):
        ce.validate_seed_plan([plan[0], plan[0]])


def test_purpose_and_cohort_disjointness():
    task = small_task()
    a = ce.seed_material(task, 0)
    for other in (
        dict(task, purpose="pilot"),
        dict(task, purpose="evaluation"),
        dict(task, cohort=1),
        dict(task, chunk=123),
    ):
        assert not np.array_equal(a, ce.seed_material(other, 0))
    assert not np.array_equal(a, ce.seed_material(task, 1))


def test_ar1_control_matches_frozen_generator():
    cfg = small_task()["cfg"]
    expected = ar1(np.random.default_rng(137), 1, cfg["n"] + cfg["h"], 0.6, "t3", burn=300)[0]
    assert np.array_equal(ce.generate_signed(cfg, np.random.default_rng(137)), expected)


def test_arma_recurrence_and_population_normalization():
    eps = np.random.default_rng(321).normal(size=300)
    x = np.zeros(len(eps))
    for i in range(len(eps)):
        x[i] = (0.6 * x[i - 1] if i else 0) + eps[i] + (0.4 * eps[i - 1] if i else 0)
    var = (1 + 0.4**2 + 2 * 0.6 * 0.4) / (1 - 0.6**2)
    assert np.allclose(ce.arma_from_innovations(eps), x / np.sqrt(var), atol=1e-14, rtol=0)
    impulse = np.zeros(1000)
    impulse[0] = 1
    assert np.isclose(np.sum(ce.arma_from_innovations(impulse) ** 2), 1)


def test_arma_continuity_across_ref_monitor():
    cfg = small_task("arma11_t3")["cfg"]
    rng = np.random.default_rng(74)
    eps = rng.standard_t(3, cfg["n"] + cfg["h"] + cfg["burn"]) / np.sqrt(3)
    full = ce.arma_from_innovations(eps)[cfg["burn"] :]
    assert np.array_equal(ce.generate_signed(cfg, np.random.default_rng(74)), full)
    reset_monitor = ce.arma_from_innovations(eps[cfg["burn"] + cfg["n"] :])
    assert not np.array_equal(full[cfg["n"] : cfg["n"] + 10], reset_monitor[:10])


def test_monitor_never_changes_ref_or_normalization():
    cfg = small_task(scale=1.5)["cfg"]
    signed = np.random.default_rng(5).normal(size=cfg["n"] + cfg["h"])
    a = ce.observed_pair(signed, cfg)
    changed = signed.copy()
    changed[cfg["n"] + 72 :] += 20
    b = ce.observed_pair(changed, cfg)
    assert np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1])
    assert np.array_equal(a[2][:72], b[2][:72])
    expected = np.abs(signed[cfg["n"] :].copy())
    expected[72:] *= 1.5
    assert np.array_equal(a[2], (expected - a[1].mean()) / a[1].std())


def test_two_fits_match_frozen_f_implementations():
    cfg = small_task()["cfg"]
    ref = ar1(np.random.default_rng(31), 1, cfg["n"], 0.6, "t3")[0]
    direct, _ = ce.calibrator(np.abs(ref), cfg, 41, latent=False)
    expected = calibrate(np.abs(ref), "sieve_t", cfg["h"], cfg["b"], 41, specs=ce.SPECS)
    assert np.array_equal(direct, expected)
    latent, _ = ce.calibrator(ref, cfg, 41, latent=True)
    coefs, df, scale, *_ = frozen_fit(ref)
    assert np.array_equal(latent, frozen_boot(coefs, df, scale, ref.mean(), cfg["n"], cfg["b"], 41, absolute=True))


@pytest.mark.parametrize("b", [19, 39, 4000])
def test_margin_threshold_ties_grid_and_endpoints(b):
    # Deliberate ties, including threshold equality: no interpolation/random tie breaking.
    boot = np.column_stack((np.arange(b) // 3, np.arange(b) // 4)).astype(float)
    for q in ce.LEVELS:
        cut = thresholds(boot, [q / 2])[0]
        for obs in (np.array([0.0, 0.0]), boot[-1], cut, np.nextafter(cut, -np.inf)):
            if not np.isfinite(obs).all():
                continue  # Infinite cutoff means unreachable for the finite observed score contract.
            p = np.minimum(1, 2 * pvalues_from_max(boot, obs))
            assert np.array_equal(p <= q, obs >= cut)
    assert thresholds(boot, [0.00001])[0, 0] == np.inf


def test_margin_reuses_latent_and_first_alarm_equivalence():
    rng = np.random.default_rng(623)
    boot = path_max(rng.normal(size=(399, 720)), ce.SPECS)
    for shift in (0, 0.5, 2):
        z = rng.normal(size=720) + shift
        p, _, _, hits, _, _ = ce.score_arms(z, boot, boot)
        assert np.array_equal(p[2], np.minimum(1, 2 * p[1]))
        assert np.all(hits[2] >= hits[1])
        assert np.array_equal(hits < 720, p[:, None] <= np.array(ce.LEVELS)[None, :, None])


def test_early_first_alarm_is_not_later_discovery():
    tau = np.full(4, 72)
    alarm, early, detected = cs.event_masks(np.array([71, 72, 719, 720]), tau, 720)
    assert alarm.tolist() == [True, True, True, False]
    assert early.tolist() == [True, False, False, False]
    assert detected.tolist() == [False, True, True, False]
    z = np.ones(720)
    z[72:] = 20
    assert first_cross(z, np.array([1, 1]), ce.SPECS)[0] < 72


def test_exact_cp_bounds_and_frozen_decisions():
    lo, hi = cs.cp_bounds(0, 10000)
    assert lo == 0 and np.isclose(hi, 1 - 0.025 ** (1 / 10000))
    lo, hi = cs.cp_bounds(1000, 1000)
    assert hi == 1 and np.isclose(lo, 0.025 ** (1 / 1000))
    _, hi = cs.cp_bounds(20, 10000)
    assert np.isclose(binom.cdf(20, 10000, hi), 0.025)
    assert cs.decision("null", 10, 10000) == "accepted"
    assert cs.decision("null", 50, 10000) == "inconclusive"
    assert cs.decision("null", 100, 10000) == "contradicted"
    assert cs.decision("power", 600, 1000) == "accepted"
    assert cs.decision("power", 500, 1000) == "inconclusive"
    assert cs.decision("power", 400, 1000) == "contradicted"
    assert cs.wilson(0, 4000)[0] == 0
    assert cs.wilson(4000, 4000)[1] == 1


@pytest.fixture(scope="module")
def payload():
    task = small_task()
    a = ce.run_task(task)
    b = ce.run_task(task)
    for key in a:
        if key not in ("repeat_seconds", "scheme_seconds"):
            assert np.array_equal(a[key], b[key]), key
    a.update(
        task=np.array(ce.canonical(task)), manifest=np.array("test"), elapsed=np.array(a["repeat_seconds"].sum() + 1)
    )
    return task, a


def test_payload_and_restart(payload, tmp_path):
    task, data = payload
    cr.validate_payload(data, task, "test")
    path = tmp_path / "complete.npz"
    np.savez_compressed(path, **data)
    cr.valid_result(path, task, "test")
    with pytest.raises(ValueError, match="Metadata"):
        cr.valid_result(path, task, "other")


@pytest.mark.parametrize("change", ["p", "hits", "threshold", "seed", "nan", "label", "tau"])
def test_payload_rejects_corruption(payload, change):
    task, original = payload
    data = copy.deepcopy(original)
    if change == "p":
        data["p"][0, 2, 0] = 0
    elif change == "hits":
        data["hits"][0, 0, 0, 0] = -1
    elif change == "threshold":
        data["thresholds"][0, 0, 1, 0] = 0
    elif change == "seed":
        data["bootstrap_seed"][0] += 1
    elif change == "nan":
        data["fit_diagnostics"][0, 0, 0] = np.nan
    elif change == "label":
        data["variants"] = data["variants"][::-1]
    else:
        data["tau"][0] = 71
    with pytest.raises(ValueError):
        cr.validate_payload(data, task, "test")


def test_incomplete_summary_rejected(tmp_path):
    with pytest.raises(ValueError, match="Incomplete"):
        cs.export({"tasks": [small_task()]}, tmp_path / "report", path_for=lambda t: tmp_path / "missing.npz")
    assert not (tmp_path / "report").exists()


def test_primary_uses_discoveries_and_pooled_cohorts():
    cfg = small_task(scale=1.5)["cfg"]
    hits = np.full((4, 3, 2, 2), 720, dtype=np.int16)
    hits[0], hits[1], hits[2] = 71, 72, 719
    arrays = {"hits": hits, "tau": np.full(4, 72)}
    rows, _ = cs.summarize_arrays(cfg, arrays, "pooled")
    primary = [r for r in rows if r["primary"]]
    assert len(primary) == 1 and primary[0]["count"] == 2
    assert primary[0]["alarm_count"] == 3 and primary[0]["early_count"] == 1
    assert primary[0]["no_alarm_count"] == 1 and primary[0]["not_detected_count"] == 2
    rows, _ = cs.summarize_arrays(cfg, arrays, 0)
    assert not any(r["primary"] for r in rows)


def test_no_full_launch_without_later_approval(tmp_path):
    with pytest.raises(ValueError, match="later coordinator"):
        cr.authorize(None, {}, 3)
    with pytest.raises(ValueError, match="Workers"):
        cr.authorize(None, {}, 4)


@pytest.fixture
def launch_gate_files(tmp_path, monkeypatch):
    monkeypatch.setattr(cr, "HERE", tmp_path)
    monkeypatch.setattr(cr, "compute_hashes", lambda: {"x": "hash"})
    pinned = {"test": "not_a_full_manifest"}
    approval = tmp_path / "approval.json"
    approval.write_text(
        json.dumps(
            {"authorized": True, "coordinator_message": "unit-test-only", "manifest": cr.manifest_digest(pinned)}
        )
    )
    (tmp_path / "preflight").mkdir()
    pilot = {"compute_hashes": {"x": "hash"}, "completed": True, "budget_pass": False, "predicted_wall_hours_upper": 9}
    (tmp_path / "preflight" / "pilot.json").write_text(json.dumps(pilot))
    return approval, pinned, tmp_path / "preflight" / "pilot.json"


@pytest.mark.parametrize("workers", [1, 2, 3])
@pytest.mark.parametrize("hours", [9, 24])
@pytest.mark.parametrize("historical_flag", [False, None])
def test_duration_forecast_is_not_launch_gate(launch_gate_files, workers, hours, historical_flag):
    approval, pinned, pilot_path = launch_gate_files
    pilot = json.loads(pilot_path.read_text())
    pilot["predicted_wall_hours_upper"] = hours
    if historical_flag is None:
        del pilot["budget_pass"]
    else:
        pilot["budget_pass"] = historical_flag
    pilot_path.write_text(json.dumps(pilot))
    cr.authorize(approval, pinned, workers)


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [("completed", False, "Pilot incomplete"), ("compute_hashes", {"x": "changed"}, "Pilot sources changed")],
)
def test_pilot_provenance_remains_launch_gate(launch_gate_files, field, value, message):
    approval, pinned, pilot_path = launch_gate_files
    pilot = json.loads(pilot_path.read_text())
    pilot[field] = value
    pilot_path.write_text(json.dumps(pilot))
    with pytest.raises(ValueError, match=message):
        cr.authorize(approval, pinned, 3)


def test_stale_approval_remains_launch_gate(launch_gate_files):
    approval, pinned, _ = launch_gate_files
    with pytest.raises(ValueError, match="Approval manifest mismatch"):
        cr.authorize(approval, {**pinned, "changed": True}, 3)
