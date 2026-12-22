"""Chronological replay on wind generation. No estimation of a field false alarm rate."""

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from fleetcal.online import DualBudgetMonitor

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "monitoring_tools"))
import blocks

OLD = HERE.parent / "E03-scada-residuals/results"
FILES = sorted(OLD.glob("*.csv.gz"))
POL = ("persistence", "frozen", "each", "cal3", "record", "q90", "dual")
COVER = (50, 80, 90, 95, 100)
H = 720
J = 12


def design(wind, last):
    u = np.clip(wind / 15, 0, 2)
    return np.column_stack(
        (np.ones(len(last)), last, u, u * u, u**3, *[np.maximum(u - b, 0.0) for b in (0.25, 0.5, 0.75, 1.0)])
    )


def fit(x, y):
    assert len(x) == len(y) and len(y) >= 720
    return np.linalg.solve(x.T @ x + np.diag([0.0] + [1.0] * (x.shape[1] - 1)), x.T @ y)


def predict(x, w):
    return np.clip(x @ w, 0.0, 1.0)


def panel(x, y, ok, strict, starts, training):
    valid = ok & training
    coef = fit(x[valid], y[valid])
    first = starts[-J]
    assert np.flatnonzero(valid)[-1] < starts[0] and starts[23] + H <= first
    counts = np.empty((36, 2), np.int64)
    score = np.full(36, -1.0)
    for j, k in enumerate(starts):
        idx = np.arange(k, k + H)
        counts[j] = [ok[idx].sum(), strict[idx].sum()]
        use = idx[ok[idx]]
        if len(use) >= 648:
            score[j] = np.mean(np.abs(predict(x[use], coef) - y[use]))
    bank = score[:24][score[:24] >= 0]
    m = len(bank)
    record = np.max(bank) if m else np.inf
    q90 = np.sort(bank)[math.ceil(0.9 * m) - 1] if m else np.inf
    weights = np.broadcast_to(coef, (len(POL), len(coef))).copy()
    new = weights.copy()
    rows = np.zeros((J, len(POL), 6))
    ledger = np.zeros((J, len(POL), len(coef)))
    for t, k in enumerate(starts[-J:]):
        val = score[t + 24]
        has = m > 0 and val >= 0
        rank = (1 + np.count_nonzero(bank >= val)) / (1 + m) if has else 1.0
        assert rank > 0.05 / 20
        idx = np.arange(k, k + H)
        obs = idx[ok[idx]]
        act = (False, False, True, (t + 1) % 3 == 0, has and val > record, has and val > q90, False)
        train = np.arange(k + H - 2160, k + H)
        train = train[ok[train]]
        assert len(train) == 0 or train.max() < k + H
        for a in range(len(POL)):
            f = predict(x[obs], new[a])
            warm = obs < k + 24
            f[warm] = predict(x[obs[warm]], weights[a])
            if a == 0:
                f = x[obs, 1]
            err = np.abs(f - y[obs])
            weights[a] = new[a]
            ledger[t, a] = new[a]
            do = bool(act[a] and t < J - 1 and len(train) >= 720)
            rows[t, a] = [len(obs), err.sum(), rank, int(act[a]), len(train), int(do)]
            if do:
                new[a] = fit(x[train], y[train])
    assert np.array_equal(rows[:, 1], rows[:, -1])
    assert np.all(rows[:, :, 0] == counts[-J:, 0, None])
    assert np.all(rows[0, 1:, 1] == rows[0, 1, 1])
    return {"counts": counts, "score": score, "trace": rows, "coef": ledger}


def compute(i):
    frame = pd.read_csv(FILES[i])
    time = pd.to_datetime(frame.utc_hour, utc=True)
    assert time.is_monotonic_increasing and time.is_unique
    assert (time.diff().dropna() == pd.Timedelta(hours=1)).all()
    years = time.dt.year.to_numpy()
    np.testing.assert_array_equal(years, frame.target_year)
    x = design(frame.lag_wind.to_numpy(), frame.lag_power_pu.to_numpy())
    y = frame.power_pu.to_numpy()
    ok = frame.telemetry.to_numpy()
    strict = frame.healthy_strict.to_numpy()
    assert ok.dtype == strict.dtype == bool and not (strict & ~ok).any()
    assert np.isfinite(x[ok]).all() and np.isfinite(y[ok]).all()
    for a, b in (("wind", "lag_wind"), ("power_pu", "lag_power_pu")):
        np.testing.assert_allclose(frame[b][ok], frame[a].shift(1)[ok], atol=1e-7)
    starts = np.concatenate([np.flatnonzero(years == z)[0] + H * np.arange(J) for z in range(2020, 2023)])
    return panel(x, y, ok, strict, starts, years == 2019)


def label(i):
    return FILES[i].name.split(".")[0]


def summarize(fetch):
    names = [label(i) for i in range(len(FILES))]
    data = [fetch(f"{k}.npz") for k in names]
    assert len(data) == 20
    counts = np.array([d["counts"] for d in data])
    rows = np.array([d["trace"] for d in data])
    scores = np.array([d["score"] for d in data])
    assert rows.shape == (20, 12, 7, 6)
    monitor = DualBudgetMonitor(names, 12)
    sites = np.array([s.split("_")[0] for s in names])
    for t in range(J):
        batch = monitor.close(t + 1, dict(zip(names, rows[:, t, 6, 2], strict=True)))
        assert all(not x.alert for x in batch)
    coverage = []
    for cov in COVER:
        for j, mask in enumerate(["telemetry", "strict"]):
            covered = counts[:, :, j] * 100 >= H * cov
            for role, s in [("bank", covered[:, :24]), ("test", covered[:, 24:])]:
                coverage.append(
                    {
                        "mask": mask,
                        "percent": cov,
                        "role": role,
                        "n": int(s.sum()),
                        "joint": int(s.all(axis=0).sum()),
                        "min": int(s.sum(axis=1).min()),
                        "max": int(s.sum(axis=1).max()),
                    }
                )
    groups = []
    assets = []
    for site in ("Kelmarsh", "Penmanshiel", "both"):
        sel = sites == site if site != "both" else np.ones(20, bool)
        r = rows[sel]
        assert len(r) in (6, 14, 20)
        ma = r[:, :, :, 1].sum(axis=1) / r[:, :, :, 0].sum(axis=1)
        after = r[:, 1:, :, 1].sum(axis=1) / r[:, 1:, :, 0].sum(axis=1)
        assert np.isfinite(ma).all() and np.isfinite(after).all()
        for a, policy in enumerate(POL):
            gain = 1 - ma[:, a].mean() / ma[:, 1].mean()
            omit = 1 - (ma[:, a].sum() - ma[:, a]) / (ma[:, 1].sum() - ma[:, 1])
            groups.append(
                {
                    "site": site,
                    "policy": policy,
                    "mae": float(ma[:, a].mean()),
                    "hours": int(r[:, :, a, 0].sum()),
                    "gain": float(gain),
                    "mae_after": float(after[:, a].mean()),
                    "win": int((ma[:, a] < ma[:, 1]).sum()),
                    "lo": float(omit.min()),
                    "hi": float(omit.max()),
                    "request": int(r[:, :, a, 3].sum()),
                    "last": int(r[:, -1, a, 3].sum()),
                    "fits": int(r[:, :, a, 5].sum()),
                }
            )
            if site == "both":
                for i, k in enumerate(names):
                    assets.append(
                        {
                            "address": k,
                            "policy": policy,
                            "mae": float(ma[i, a]),
                            "bank": int((scores[i, :24] >= 0).sum()),
                            "periods": int((scores[i, 24:] >= 0).sum()),
                            "fits": int(r[i, :, a, 5].sum()),
                            "hours": int(r[i, :, a, 0].sum()),
                        }
                    )
    result = [g for g in groups if g["policy"] == "q90" and g["site"] != "both"]
    verdict = (
        "open"
        if min(x["fits"] for x in result) == 0
        else ("pass" if min(x["gain"] for x in result) >= 0.02 else "fail")
    )
    return {"pandas": pd.__version__, "records": groups, "assets": assets, "coverage": coverage, "verdict": verdict}


def smoke():
    for frac in [1.0, 0.92, 0.74]:
        rng = np.random.default_rng(162)
        n = 37 * 720
        x = design(rng.random(n) * 20, rng.random(n))
        y = rng.random(n)
        ok = rng.random(n) < frac
        ok[:720] = True
        train = np.arange(n) < 720
        starts = np.arange(1, 37) * 720
        old = panel(x, y, ok, ok, starts, train)
        y[-720:] += 1
        new = panel(x, y, ok, ok, starts, train)
        np.testing.assert_array_equal(new["trace"][:-1], old["trace"][:-1])
        np.testing.assert_array_equal(new["coef"], old["coef"])
        assert new["trace"][-1, 1, 1] != old["trace"][-1, 1, 1]


if __name__ == "__main__":
    assert len(FILES) == 20
    blocks.run(
        HERE,
        smoke,
        [(f"{label(i)}.npz", (i,)) for i in range(20)],
        compute,
        summarize,
        (blocks.BASE / "fleetcal/online.py", *FILES),
        workers=3,
        group=5,
    )
