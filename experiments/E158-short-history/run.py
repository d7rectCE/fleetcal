"""Short banks: exact synthetic tail risks, and a separate chronological SCADA application."""

import itertools
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import gammaln, ndtr
from scipy.stats import beta, genextreme, genpareto

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "monitoring_tools"
sys.path.insert(0, str(TOOLS))
import blocks

ARCHIVE = HERE.parent / "E03-scada-residuals" / "results"
FILES = sorted([*ARCHIVE.glob("Kelmarsh_*.csv.gz"), *ARCHIVE.glob("Penmanshiel_*.csv.gz")])
LAWS = ("iid", "shared", "hetero", "heavy", "transfer")
ARMS = ("local", "pool", "gum", "hier", "gev", "pot", "sim")
M = (49, 199)
K = 100
Q = 0.05 / K
N = 2_000_000
SIM = 9999
REPS = 1000
STEP = 25
GR = math.pi / math.sqrt(6)
XI = np.arange(-3000, 4001, dtype=float) / 10000


def shape_function(x):
    y = np.where(np.abs(x) < 1.0e-9, 1.0, x)
    ratio = 2 * np.expm1(np.log(3) * y) / np.expm1(np.log(2) * y) - 3
    return np.where(np.abs(x) < 1.0e-9, 2 * np.log(3) / np.log(2) - 3, ratio)


TAU = shape_function(XI)


def gev_inverse_log(log_u, xi):
    f = np.where(np.abs(xi) < 1.0e-9, 1.0, xi)
    return np.where(np.abs(xi) < 1.0e-9, -np.log(-log_u), np.expm1(-f * np.log(-log_u)) / f)


def gev_survival(x, mu, scale, xi):
    z = (x - mu) / scale
    b = np.where(np.abs(xi) < 1.0e-9, 1.0, xi)
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        v = np.where(
            np.abs(xi) < 1.0e-9,
            np.exp(-z),
            np.where(1 + b * z > 0, np.exp(-np.log1p(b * z) / b), np.where(b > 0, np.inf, 0.0)),
        )
    p = -np.expm1(-v)
    assert np.isfinite(p).all()
    return p


def lmom(x):
    # Input is sorted along the last axis.
    m = x.shape[-1]
    i = np.arange(m, dtype=float)
    b0 = x.mean(axis=-1)
    b1 = (x * (i / (m - 1))).mean(axis=-1)
    b2 = (x * (i * (i - 1) / ((m - 1) * (m - 2)))).mean(axis=-1)
    return b0, 2 * b1 - b0, 6 * b2 - 6 * b1 + b0


def gev_pwm(x, q):
    m, s, g = lmom(x)
    assert np.all(s > 0)
    xi = np.interp(g / s, TAU, XI)
    b = np.where(abs(xi) < 1.0e-8, 1.0, xi)
    term = gammaln(1.0 - xi)
    scale = np.where(abs(xi) < 1.0e-8, s / np.log(2), s * b / np.exp(term) / np.expm1(np.log(2) * b))
    loc = m - scale * np.where(abs(xi) < 1.0e-8, np.euler_gamma, np.expm1(term) / b)
    return loc + scale * gev_inverse_log(np.log1p(-q), xi), xi


def pot_pwm(x, q):
    m = x.shape[-1]
    k = math.ceil(0.2 * m)
    u = x[..., -k - 1]
    y = x[..., -k:] - u[..., None]
    assert np.all(y > 0), "POT needs exactly k strict excesses"
    a, b, _ = lmom(y)
    assert np.all(b > 0)
    xi = np.clip(2 - a / b, -0.3, 0.4)
    scale = a * (1.0 - xi)
    f = np.where(abs(xi) < 1.0e-8, 1.0, xi)
    t = -np.log(q * m / k)
    return u + scale * np.where(abs(xi) < 1.0e-8, t, np.expm1(t * f) / f), xi


def rank(x, q):
    j = int(round(q * (x.shape[-1] + 1), 11))
    if not j:
        return np.full(x.shape[:-1], np.inf)
    return np.partition(x, -j, axis=-1)[..., -j]


def thresholds(x, q):
    # x is [bank replicate, address, time] in chronological order.
    n, k, m = x.shape
    ordered = np.sort(x, axis=-1)
    avg = x.mean(axis=-1)
    var = x.var(axis=-1, ddof=1)
    center = avg.mean(axis=1, keepdims=True)
    s2 = var.mean(axis=1, keepdims=True)
    tau2 = np.maximum(0.0, avg.var(axis=1, ddof=1, keepdims=True) - s2 / m)
    w = tau2 / (tau2 + s2 / m)
    g = (gev_inverse_log(np.log1p(-q), 0.0) - np.euler_gamma) / GR
    pooled = np.broadcast_to(rank(x.reshape(n, k * m), q)[:, None], avg.shape)
    gev, fit1 = gev_pwm(ordered, q)
    pot, fit2 = pot_pwm(ordered, q)
    y = np.stack(
        [rank(x, q), pooled, avg + g * np.sqrt(var), center + w * (avg - center) + g * np.sqrt(s2), gev, pot], axis=1
    )
    assert np.isfinite(y[:, 1:]).all()
    return y, np.stack([fit1, fit2], axis=1), w[:, 0]


def model(law):
    loc = np.zeros(K)
    scale = np.ones(K)
    xi = np.zeros(K)
    if law == 2:
        loc[:10] = 1.5
        scale[:10] = 1.4
    if law == 3:
        xi[:] = 0.2
    if law == 4:
        xi[:10] = 0.2
    return loc, scale, xi


def seed(law, c, r, b, smoke=False):
    return np.random.default_rng([20261212158, law, c, r, b] + ([99] if smoke else []))


def simulate(law, c, b, n=STEP, small=False):
    bank = seed(law, c, 0, b, small)
    mu, s, xi = model(law)
    rho = (0.0, 0.6, 0.0, 0.3)[law]
    z = np.sqrt(rho) * bank.standard_normal((n, 1, max(M))) + np.sqrt(1.0 - rho) * bank.standard_normal((n, K, max(M)))
    u = np.clip(ndtr(z), np.finfo(float).tiny, np.nextafter(1.0, 0.0))
    x = mu[:, None] + s[:, None] * gev_inverse_log(np.log(u), xi[:, None])
    # Negative log of the upper uniform order statistics by successive record ratios.
    values = seed(law, c, 1, b, small).exponential(size=(n, K, 5)) / (SIM - np.arange(5))
    top = -np.log(values.cumsum(axis=-1))
    cuts = []
    shapes = []
    weights = []
    for m in M:
        sub = x[:, :, :m]
        est, shape, w = thresholds(sub, Q)
        j = math.floor(Q * (SIM + m + 1))
        assert j == 5
        sim = np.partition(np.concatenate([sub, top], axis=-1), -j, axis=-1)[:, :, -j]
        cuts.append(np.concatenate([est, sim[:, None, :]], axis=1))
        shapes.append(shape)
        weights.append(w)
    result = {"cuts": np.stack(cuts, axis=1), "shape": np.stack(shapes, axis=1), "weight": np.stack(weights, axis=1)}
    if b == 0:
        result["first"] = x[0]
        result["top"] = top[0]
    return result


def audit(law, c):
    return {"u": np.sort(seed(law, c, 2, 0).random(N))}


def hourly(path):
    frame = pd.read_csv(
        path, usecols=["utc_hour", "target_year", "healthy_soft", "prediction_healthy_soft_ridge_spline", "power_pu"]
    )
    dt = pd.DatetimeIndex(pd.to_datetime(frame.utc_hour, utc=True))
    assert np.all((dt[1:] - dt[:-1]) == pd.Timedelta(hours=1))
    assert np.all(dt.year == frame.target_year) and dt[0].hour == 0
    err = frame.power_pu.to_numpy() - frame.prediction_healthy_soft_ridge_spline.to_numpy()
    flag = frame.healthy_soft.to_numpy()
    assert flag.dtype == np.bool_
    clean = np.where(flag & np.isfinite(err), err, np.nan)
    years = [clean[dt.year == yr] for yr in [2020, 2021, 2022]]
    result = {}
    result["months"] = np.array([np.isfinite(e[: 12 * 720].reshape(12, 720)).all(axis=1).sum() for e in years])
    daily = [e.reshape(-1, 24) for e in years]
    ok = [np.isfinite(d).all(1) for d in daily]
    cnt = [int(o.sum()) for o in ok]
    assert min(cnt) >= 49
    x = [np.log(np.abs(d).mean(axis=1) + 1.0e-9) for d in daily]
    center = x[0][ok[0]].mean()
    scale = x[0][ok[0]].std(ddof=1)
    assert scale > 0
    result.update(
        counts=cnt,
        center=center,
        scale=scale,
        bank=(x[1][ok[1]][:49] - center) / scale,
        live=(x[2] - center) / scale,
        altered=(np.log(np.abs(daily[2] + 0.05).mean(axis=1) + 1.0e-9) - center) / scale,
    )
    a = years[0] - np.nanmean(years[0])
    mask = np.isfinite(a[1:]) & np.isfinite(a[:-1])
    lag = a[:-1][mask]
    current = a[1:][mask]
    phi = float(np.clip(lag @ current / (lag @ lag), -0.98, 0.98))
    sigma = float(np.sqrt(np.mean((current - phi * lag) ** 2)))
    assert sigma > 0 and mask.sum() > 500
    result["fit"] = [np.nanmean(years[0]), phi, sigma, mask.sum()]
    return result


def ar_scores(a, params, center, scale):
    mean, phi, sigma, _ = params
    val = np.zeros(len(a))
    total = np.zeros(len(a))
    for j in range(280):
        val = phi * val + sigma * a[:, j]
        if j >= 256:
            total += abs(mean + val)
    return (np.log(total / 24 + 1.0e-9) - center) / scale


def industrial(c):
    assert len(FILES) == 20
    obs = [hourly(path) for path in FILES]
    data = {key: np.array([row[key] for row in obs]) for key in obs[0]}
    q = 0.05 / len(obs)
    cuts, shapes, w = thresholds(data["bank"][None], q)
    rules = list(cuts[0])
    for typ in [0, 1]:
        threshold = []
        for i, row in enumerate(obs):
            rng = seed(4, c, i, typ)
            e = rng.standard_normal((SIM, 280)) if typ == 0 else rng.standard_t(5, (SIM, 280)) / np.sqrt(5 / 3)
            extra = ar_scores(e, row["fit"], row["center"], row["scale"])
            threshold.append(float(rank(np.r_[extra, row["bank"]], q)))
        rules.append(threshold)
    data.update(cuts=np.stack(rules), shape=shapes[0], w=w)
    return data


def name(law, c, b):
    return f"l{law}-c{c}-b{b + 1:02d}.npz"


def jobs():
    a = [(name(l, c, b), (l, c, b)) for l, c, b in itertools.product(range(4), range(2), range(-1, REPS // STEP))]
    return a + [(name(4, c, 0), (4, c, 0)) for c in range(2)]


def compute(law, c, b):
    if law == 4:
        return industrial(c)
    if b < 0:
        return audit(law, c)
    return simulate(law, c, b)


def external(fetch):
    out = {}
    for c in range(2):
        data = fetch(name(4, c, 0))
        ok = np.isfinite(data["live"])
        assert np.array_equal(ok, np.isfinite(data["altered"]))
        assert np.array_equal(ok.sum(axis=1), data["counts"][:, 2])
        full = ok.all(axis=0)
        rows = {}
        for choice, threshold in zip((*ARMS[:-1], "sim-N", "sim-T"), data["cuts"], strict=True):
            flags = (data["live"] > threshold[:, None]) & ok
            changed = (data["altered"] > threshold[:, None]) & ok
            fresh = changed & ~flags
            rows[choice] = {
                "total": int(flags.sum()),
                "all": int(ok.sum()),
                "rate": float(flags.sum() / ok.sum()),
                "changed": int(changed.sum()),
                "fresh": int(fresh.sum()),
                "days_complete": int(full.sum()),
                "V_complete": int(flags[:, full].sum()),
                "mean_complete": float(flags[:, full].sum() / full.sum()) if full.any() else None,
                "assets": {
                    p.name.split(".")[0]: [
                        int(ok[i].sum()),
                        int(flags[i].sum()),
                        int(changed[i].sum()),
                        int(fresh[i].sum()),
                    ]
                    for i, p in enumerate(FILES)
                },
            }
        out[str(c)] = {
            "rows": rows,
            "counts": data["counts"].tolist(),
            "months": data["months"].tolist(),
            "overlap": np.bincount(ok.sum(0), minlength=21).tolist(),
        }
    return out


def audit_first(row, u, law):
    # Independent check of the CDF by SciPy's generalized-extreme-value convention.
    mu, s, xi = model(law)
    actual = gev_survival(row, mu, s, xi)
    theoretical = genextreme.cdf(row, -xi, loc=mu, scale=s)
    np.testing.assert_allclose(1 - theoretical, actual, atol=2.0e-14)
    observed = N - np.searchsorted(u, theoretical, side="right")
    tail = 0.05 / (2 * 5 * 2 * 2 * 7 * 100)
    low = np.where(observed > 0, beta.ppf(tail, observed, N - observed + 1), 0.0)
    high = np.where(observed < N, beta.isf(tail, observed + 1, N - observed), 1.0)
    return {
        "count": observed.tolist(),
        "risk": actual.tolist(),
        "lower": low.tolist(),
        "upper": high.tolist(),
        "uncovered": int(((actual > high) | (actual < low)).sum()),
    }


def stats(r, power):
    total = r.sum(axis=-1)
    fail = int(np.sum(total > 0.05))
    bad = int(np.sum(r.max(axis=-1) > Q))
    return {
        "mean": float(total.mean()),
        "q05_med_q95": np.quantile(total, [0.05, 0.5, 0.95]).tolist(),
        "byseed": total.reshape(2, -1).mean(1).tolist(),
        "first10": float(r[:, :10].mean()),
        "rest": float(r[:, 10:].mean()),
        "fail": fail,
        "local": bad,
        "prob_ci": blocks.cp(fail, 2 * REPS, 0.05 / 280),
        "local_ci": blocks.cp(bad, 2 * REPS, 0.05 / 280),
        "hit": float(power[:, :10].mean()),
    }


def summarize(fetch):
    out = {"synthetic": {}, "audit": {}, "clipping": {}}
    for l, key in enumerate(LAWS):
        base = l if l < 4 else 0
        mu, s, xi = model(l)
        parts = []
        for c in range(2):
            u = fetch(name(base, c, -1))["u"]
            assert len(u) == N
            for b in range(REPS // STEP):
                z = fetch(name(base, c, b))
                if b == 0:
                    out["audit"][f"{key}-{c}"] = audit_first(z["cuts"][0], u, l)
                parts.append(z)
        cuts = np.concatenate([z["cuts"] for z in parts])
        fit = np.concatenate([z["shape"] for z in parts])
        weight = np.concatenate([z["weight"] for z in parts])
        assert cuts.shape == (2 * REPS, 2, 7, K)
        risk = gev_survival(cuts, mu, s, xi)
        power = gev_survival(cuts - 2.0, mu, s, xi)
        for i, m in enumerate(M):
            out["clipping"][f"{key}-{m}"] = {
                "clip": np.mean((fit[:, i] == -0.3) | (fit[:, i] == 0.4), axis=(0, 2)).tolist(),
                "weight": float(weight[:, i].mean()),
            }
            out["synthetic"][f"{key}-{m}"] = {arm: stats(risk[:, i, j], power[:, i, j]) for j, arm in enumerate(ARMS)}
        if l == 2:
            arr = (risk[:, :, 1, :].max(axis=2) > Q).reshape(2, REPS, 2).sum(axis=1)
            out["primary"] = [
                {"c": c, "m": m, "count": int(arr[c, i]), "lower": blocks.cp(int(arr[c, i]), REPS, 0.05 / 4)[0]}
                for c in range(2)
                for i, m in enumerate(M)
            ]
    out["real"] = external(fetch)
    out["verdict"] = "reject-transfer" if all(x["lower"] > 0.95 for x in out["primary"]) else "open"
    return out


def smoke():
    assert len(FILES) == 20 and len(jobs()) == 330 and len(LAWS) == 5
    assert np.all(np.diff(TAU) > 0)
    for law in [0, 2, 3]:
        test = simulate(law, 0, 0, 5, True)
        x = test["first"]
        for idx, m in enumerate(M):
            sub = x[:, :m]
            c = test["cuts"][0, idx]
            assert np.isinf(c[0]).all()
            assert np.all(c[1] == np.sort(sub.ravel())[-int(Q * (m * K + 1))])
            for i in [0, 10, 99]:
                y = np.r_[sub[i], test["top"][i]]
                assert c[-1, i] == np.sort(y)[-5]
        for xi in [0.0, 0.2, -0.25]:
            u = np.array([0.01, 0.5, 0.9, 0.9995])
            v = gev_inverse_log(np.log(u), xi)
            np.testing.assert_allclose(v, genextreme.ppf(u, -xi), rtol=1.0e-10)
            np.testing.assert_allclose(gev_survival(v, 0.0, 1.0, xi), 1.0 - u, atol=1.0e-12)
    # Asymptotic consistency on deterministic quantile grids, both sign conventions.
    t = (np.arange(100000) + 0.5) / 100000
    for xi in [-0.15, 0.0, 0.2]:
        y = genextreme.ppf(t, -xi)[None, :]
        val, shape = gev_pwm(y, 0.0025)
        assert abs(float(shape[0]) - xi) < 0.001
        np.testing.assert_allclose(val, genextreme.isf(0.0025, -xi), rtol=0.005)
        g = genpareto.ppf(t, xi)[None, :]
        quant, sh = pot_pwm(g, 0.0025)
        assert abs(float(sh[0]) - xi) < 0.001
        np.testing.assert_allclose(quant, genpareto.isf(0.0025, xi), rtol=0.005)
    for i in (0, 6, 19):
        obs = hourly(FILES[i])
        assert len(obs["bank"]) == 49 and len(obs["live"]) == 365
    vals = ar_scores(np.zeros((3, 280)), [0.1, 0.5, 0.3, 2000], 0.0, 1.0)
    np.testing.assert_allclose(vals, np.log(0.1 + 1.0e-9))
    assert rank(np.arange(20.0), 0.05) == 19
    assert np.isinf(rank(np.arange(20.0), 0.0005))


if __name__ == "__main__":
    blocks.run(HERE, smoke, jobs(), compute, summarize, tuple(FILES), workers=7, group=28)
