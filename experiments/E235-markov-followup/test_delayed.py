"""E235 adversarial checks separate from the predeclared seed cells."""

from fractions import Fraction
from itertools import product

import delayed as d
import numpy as np
import pytest
from measures import cp, metrics, verdicts


def synthetic(ticks, masks, n=1):
    off = np.array([0] + [len(ticks)] * (n * 5), np.uint32)
    t = np.array(ticks, np.uint16)
    p = np.array(masks, np.uint8)
    events, total, first = d.releases(off, t, p)
    return {
        "bits": np.zeros((n, 180), np.uint8),
        "offsets": off,
        "tick": t,
        "passed": p,
        "releases": events,
        "total": total,
        "first": first,
    }


def test_order_ties_repeats_wait_and_deadline():
    data = synthetic([1, 50, 100, 145, 146, 240, 241, 242, 624, 625, 720], [7, 2, 1, 1, 2, 1, 1, 1, 1, 0, 0], 2)
    assert data["releases"]["k"].tolist() == [1, 3, 4, 2, 6, 7, 5, 8, 9]
    assert data["total"][0, 0] == 9 and data["first"][0, 0] == 97
    policy = metrics(data, "D")["adwin"]
    a, b = policy["deadlines"]
    assert policy["early_releases"] == 1 and policy["extra"] == 8
    assert a["successes"] == 1 and a["qualifying_releases"] == 2
    assert a["old_flag_releases"] == 2 and a["both_origins_paths"] == 1
    assert a["mean_delay"] == 97 and a["mean_penalized"] == (97 + 193) / 2
    assert a["single_review_any"] == 0 and a["eligible"]["no_flag"] == 1
    assert b["qualifying_releases"] == 6 and b["eligible"]["flags_without_any_window"] == 2
    assert b["eligible"]["paths_with_window"]["384"] == 1
    assert policy["flags_with_multiple_passing_looks"] == 1
    assert policy["full_period"]["flags_without_any_window"] == 2


def test_prechange_only_and_no_flag():
    data = synthetic([49, 144, 241, 625], [1, 1, 0, 0])
    policy = metrics(data, "D")["adwin"]
    a, b = policy["deadlines"]
    assert a["successes"] == 0 and a["eligible"]["flagged_but_no_window"] == 1
    assert a["any_origin_paths"] == a["single_review_any"] == a["old_flag_only_paths"] == 1
    assert a["mean_delay"] is None and a["mean_penalized"] == 193
    assert b["mean_penalized"] == 577 and b["closed_no_success"] == 1
    empty = metrics(synthetic([], []), "A")["zmax"]
    assert empty["counts"] == {"0": 1} and empty["mixed_EV"][1] == pytest.approx(99.9625)
    assert empty["full_period"]["missing_windows"] == 0


def test_cp_family_and_strict_bounds():
    lo, hi = cp(0, 40_000)
    assert lo == 0 and hi == pytest.approx(1 - (0.05 / 80) ** (1 / 40_000))
    assert 100 * (hi + 1 / 4000) < 0.05
    assert cp(1, 1) == pytest.approx([0.05 / 80, 1])
    cells = []
    for law in "ABDABD":
        entry = {"mixed_EV": [0, 0.05], "deadlines": [{"cp": [0.8, 0.85]}, {"cp": [0.1, 0.8]}]}
        cells.append({"law": law, "policies": dict.fromkeys(d.e.DETECTORS, entry)})
    assert verdicts(cells)["ddm"] == {
        "level": "supported",
        "primary": "confirmed",
        "secondary": "unresolved",
        "accepted": True,
    }
    cells[0]["policies"]["ph"]["mixed_EV"] = [0.051, 0.055]
    assert verdicts(cells)["ph"]["level"] == "investigate"
    assert not verdicts(cells)["ph"]["accepted"]


def test_unrounded_branch_and_inclusive_fallback(monkeypatch):
    x = np.zeros((1, 1440), np.uint8)
    off = np.array([0, 0, 2, 2, 2, 2], np.uint32)
    p = np.zeros(2, np.uint8)
    t = np.array([1, 2], np.uint16)
    monkeypatch.setattr(d, "exact_one", lambda x, t, h: Fraction(1, 8000 * t * (t + 1)) + (t - 1) * Fraction(1, 10**35))
    d.fallback(x, off, t, 96, 8000, 1, p, np.array([True, True]))
    assert p.tolist() == [1, 0]


def test_all_endpoints_and_late_missing():
    x = np.tile(np.array(([0, 1, 1, 0, 0] * 288), np.uint8), (16, 1))
    for row, (first, last, flag, end) in enumerate(product((0, 1), repeat=4)):
        x[row, [0, 719, 719 + 240, 719 + 336]] = [first, last, flag, end]
    off = np.arange(81, dtype=np.uint32) * 3
    t = np.tile(np.array([240, 624, 625], np.uint16), 80)
    masks, probes, stats = d.decisions(x, off, t, 16)
    assert stats[0]["closed"] == 160 and stats[1]["closed"] == stats[2]["closed"] == 80
    assert np.isnan(probes[:, 2::3]).all() and not masks[2::3].any()
    assert np.isnan(probes[1:, 1::3]).all() and np.isfinite(probes[0, 1::3]).all()
    for i in range(16):
        for j, h in enumerate(d.H):
            real = d.exact_one(x[i], 240, h)
            assert abs(Fraction(float(probes[j, 15 * i])) / real - 1) < 1e-10


def test_constant_runs_and_long_changes():
    x = np.array([[0] * 1440, [1] * 1440, [0, 1] * 720, [0, 0, 0, 1] * 180 + [1, 0] * 120 + [1] * 480], np.uint8)
    off = np.arange(21, dtype=np.uint32)
    t = np.full(20, 240, np.uint16)
    masks, probes, stats = d.decisions(x, off, t, 4)
    assert np.all(probes[:, :15] == 1) and not masks[:15].any()
    assert masks[15] == 7 and np.all(probes[:, 15] < 1 / 16000)
    assert all(row["groups"] == 4 for row in stats)
    for j, h in enumerate(d.H):
        assert abs(Fraction(float(probes[j, 15])) / d.exact_one(x[3], 240, h) - 1) < 1e-10


def test_draw_boundaries_including_control_transition():
    for law in range(3):
        for j in (719, 720, 863, 864, 865):
            for prev in (0, 1):
                u = np.full((2, 1440), 0 if prev else 199, dtype=np.int64)
                a, b = (15, 140) if law == 1 else (36, 156) if law == 2 and j >= 864 else (12, 132)
                u[:, j] = [(a, b)[prev] - 1, (a, b)[prev]]
                assert d.e._generate(u, law)[:, j].tolist() == [1, 0]
    u[:, 0] = [29, 30]
    assert d.e._generate(u, 0)[:, 0].tolist() == [1, 0]
