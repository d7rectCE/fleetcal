"""Fixed edge cases, no draws from pilot or main streams."""

from fractions import Fraction as F

import numpy as np
import pytest
import stream_core as s
from stream_audit import check_api
from stream_stats import TAIL, changed, cp, raw

from fleetcal._markov_exact import row_max


def test_draws_at_boundaries():
    for law in range(6):
        for start in [1, 145, 529] if law in (3, 4) else [145 if law == 2 else 0]:
            for edge in (1, 2, 719, 720, 863, 864, 1247, 1248, 1439):
                for a in range(2):
                    for b in range(2):
                        fixed = np.full((2, 1440), 399, np.int64)
                        if edge > 1:
                            fixed[:, edge - 2] = 0 if b else 399
                        fixed[:, edge - 1] = 0 if a else 399
                        base = (30, 280) if law in (1, 4) else (24, 264)
                        if start and edge - 719 >= start:
                            base = (75, 325) if law == 4 else (72, 312)
                        cut = base[a] + ((4 * b - 2) if law == 5 and edge >= 2 else 0)
                        fixed[:, edge] = [cut - 1, cut]
                        assert s._draw(fixed, law, np.array([start] * 2))[:, edge].tolist() == [1, 0]
    fixed[:, 0] = [59, 60]
    assert s._draw(fixed, 0, np.zeros(2, np.int64))[:, 0].tolist() == [1, 0]


@pytest.mark.parametrize("delta", [0, 1])
def test_row_ratios(delta):
    a, e = s.ratios(delta)
    pairs = [(0, 0), (0, 1439), (1439, 0), (1, 1438), (1438, 1), (718, 721), (1, 100), (99, 1), (500, 30)]
    for i, p in enumerate(s.P):
        for z, u in pairs:
            exact = F(*row_max(z, u, F(delta, 100))) / ((1 - p) ** z * p**u)
            computed = F(float(a[i, z, u])) * F(2) ** int(e[i, z, u])
            assert abs(computed / exact - 1) < F(1, 10**11)


def synthetic():
    return np.array(
        [
            [0] * 1440,
            [1] * 1440,
            [0, 1] * 720,
            [0, 0, 0, 1] * 216 + [1, 0] * 288,
            ([0] * 17 + [1] * 3) * 43 + [0] * 4 + ([0] * 6 + [1] * 4) * 19 + [0, 1] + [0] * 384,
        ],
        np.uint8,
    )


def test_controlled_paths_and_fallback(monkeypatch):
    x = synthetic()
    off, ticks = s.e.histories(x)
    basic, probe, _details = s.continuous(x, "continuous", len(x))
    robust, values, _ = s.continuous(x, "continuous_01", len(x))
    assert np.all(~robust | basic) and np.all(values >= probe - 1e-10)
    planned, _, info = s.planned(x)
    assert info["exact_paths"] >= 2 and not planned[:3].any() and planned[4, 335]
    assert not planned[:, :335].any() and not planned[:, 336:].any()
    for mode, hits, probes in [
        ("continuous", basic, probe),
        ("continuous_01", robust, values),
        ("planned", planned, None),
    ]:
        check_api(x, off, ticks, mode, hits, probes, s._decide(off, ticks, hits, mode == "planned"), len(x), False)

    # Force exact recomputation of selected rows without changing algorithm constants.
    def near(*_):
        return ~basic.copy(), np.ones(len(x), bool), probe.copy(), len(x), 0.0

    monkeypatch.setattr(s, "_continuous", near)
    rerun, _, stats = s.continuous(x, "continuous", len(x))
    assert np.array_equal(basic, rerun) and stats["exact_paths"] == len(x)


def test_earlier_ungated_crossing_is_not_spent_by_other_gates():
    # Raw detector 0 fires simultaneously with detector 1 and again later.
    offsets = np.array([0, 2, 3, 4, 4, 5], np.uint32)
    ticks = np.array([145, 336, 145, 144, 337], np.uint16)
    hits = np.zeros((1, 720), bool)
    hits[0, [0, 144, 335]] = True
    assert s._decide(offsets, ticks, hits, False).tolist() == [[1, 145, 145, 145, 0, 0, 0]]
    first, available, after = raw(offsets, ticks, np.array([145]))
    assert first.tolist() == [[0, 144, 145, 145, 144, 0, 337]]
    assert available.tolist() == [[True, True, True, True, False, False, False]]
    assert after[0, 6]
    hits[0, [0, 144]] = False
    assert s._decide(offsets, ticks, hits, True).tolist() == [[336, 336, 336, 336, 0, 0, 0]]
    assert s._decide(offsets, ticks, hits, False).tolist() == [[336, 336, 336, 0, 0, 0, 0]]


def test_all_miss_categories_and_inclusive_first_and_last_ticks():
    f = np.array([1, 192, 1, 0, 0, 0, 193, 720], np.uint16)
    start = np.array([1, 1, 2, 1, 1, 1, 1, 529])
    flag = np.array([1, 1, 0, 0, 1, 1, 1, 1], bool)
    crossing = np.array([1, 1, 0, 0, 0, 1, 0, 1], bool)
    values = changed(f, start, flag, crossing)
    assert values["success"] == 3 and values["through_end"] == 4
    assert values["mean_delay"] == pytest.approx(385 / 3)
    assert values["penalized"] == (385 + 5 * 193) / 8
    assert values["misses"] == {"early": 1, "no_flag": 1, "no_cross_with_flag": 2, "misaligned": 1}
    assert TAIL == 0.05 / 308 and cp(0, 40000)[1] == pytest.approx(1 - TAIL ** (1 / 40000))


def test_equal_threshold_is_included_and_no_repeats():
    # Exercise exact equality, including true API semantics when multiple raw flags fire.
    monitor = s.MarkovMonitor(
        {"a": [0] * 10 + [1, 0]},
        horizon=4,
        mode="planned",
        p=s.P,
        q=s.Q,
        c=1,
        T=4,
        alpha=F(1, 22),
        sources=["ph", "cusum"],
        require_flag=True,
    )
    rows = [monitor.update("a", t, str(t), int(t % 2), ["ph", "cusum"]) for t in range(1, 5)]
    assert rows[-1].p_fixed == rows[-1].threshold and [r.alert for r in rows] == [False] * 3 + [True]
    monitor.close()
