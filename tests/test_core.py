import numpy as np

from fleetcal.calib import ar_fit, ar_whiten, calibrate, pvalues_from_max, thresholds
from fleetcal.detectors import DETECTORS, first_cross, path_max
from fleetcal.fleet import RULES
from fleetcal.sim import ar1


def naive_scores(z, spec):
    if spec.name.startswith("cusum"):
        s, out = 0.0, []
        for v in z:
            s = max(0.0, s + v - spec.param)
            out.append(s)
        return np.array(out), np.arange(len(z))
    if spec.name.startswith("ewma"):
        e, out = 0.0, []
        for v in z:
            e = (1 - spec.param) * e + spec.param * v
            out.append(e)
        return np.array(out), np.arange(len(z))
    L = int(spec.param)
    if spec.name.startswith("winmean"):
        ts = np.arange(L - 1, len(z), L)
    else:
        ts = np.arange(L - 1, len(z))
    return np.array([z[t - L + 1 : t + 1].mean() for t in ts]), ts


def test_scores_match_naive():
    z = np.random.default_rng(1).standard_normal(500) + 0.3
    got = path_max(z)
    thr = got * 0.8
    cross = first_cross(z, thr)
    for d, spec in enumerate(DETECTORS):
        scores, ts = naive_scores(z, spec)
        assert np.isclose(got[d], scores.max())
        assert cross[d] == ts[np.argmax(scores >= thr[d])]


def test_fleet_rules():
    p = np.array([0.001, 0.01, 0.02, 0.5])
    assert RULES["bonferroni"](p, 0.05).tolist() == [True, True, False, False]
    assert RULES["holm"](p, 0.05).tolist() == [True, True, True, False]
    assert RULES["bh"](p, 0.05).tolist() == [True, True, True, False]


def test_iid_bootstrap_level_on_iid_data():
    rng = np.random.default_rng(7)
    ps = []
    for i in range(150):
        x = ar1(rng, 1, 1000 + 240, 0.0)[0]
        boot = calibrate(x[:1000], "iid", 240, 400, seed=i)
        z = (x[1000:] - x[:1000].mean()) / x[:1000].std()
        ps.append(pvalues_from_max(boot, path_max(z))[0])
    rate = np.mean(np.array(ps) <= 0.1)
    assert 0.03 < rate < 0.2


def test_thresholds_agree_with_pvalues():
    boot = np.random.default_rng(3).standard_normal((999, 2))
    thr = thresholds(boot, [0.05])[0]
    obs = thr + 1e-9
    assert np.all(pvalues_from_max(boot, obs) <= 0.05)


def test_ar_fit_and_whiten():
    rng = np.random.default_rng(5)
    x = ar1(rng, 1, 3000, 0.7)[0]
    coefs, _ = ar_fit(x)
    assert abs(coefs[0] - 0.7) < 0.08
    w = ar_whiten(x[2000:], coefs, x[:2000], x[:2000].mean())
    assert abs(np.corrcoef(w[1:], w[:-1])[0, 1]) < 0.1


def test_all_schemes_run():
    x = ar1(np.random.default_rng(2), 1, 600, 0.6)[0]
    for scheme in ("iid", "mbb", "sb", "sieve", "smbb"):
        out = calibrate(x, scheme, 100, 50, seed=1)
        assert out.shape == (50, len(DETECTORS)) and np.isfinite(out).all()
