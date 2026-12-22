"""E148 and ZeMA, paired by original path and archived role."""

import runpy
from pathlib import Path

import numpy as np
from scipy.stats import beta

from fleetcal.open_mae import OpenMAE

HERE = Path(__file__).resolve().parent
OLD = runpy.run_path(str(HERE.parent / "E274-november-mae/run.py"))
first = OLD["first"]
folder = OLD["folder"]


def median(x):
    return float(np.median(x)) if len(x) else None


def interval(h, n):
    return [float(beta.ppf(0.025, h, n - h + 1)) if h else 0.0, float(beta.ppf(0.975, h + 1, n - h)) if h < n else 1.0]


def totals(a):
    rows = {}
    for name in ("native", "current", "open", "free"):
        t = a[name]
        null = t[a["alt"] == 0]
        v = t[a["alt"] == 1]
        hits = v > 360
        count = int(hits.sum())
        false = int((null > 0).sum())
        r = 0.99 * false / len(null) + 0.01 * float((v > 0).mean())
        m = 0.01 * (1 - count / len(v))
        delay = 0.01 * float((v[hits] - 361).sum()) / len(v)
        rows[name] = {
            "false": false,
            "n_null": len(null),
            "EV": 10 * false / len(null),
            "upper": 10 * OLD["bound"](false, len(null)),
            "hits": count,
            "n_alt": len(v),
            "interval": interval(count, len(v)),
            "before": int(((v > 0) & (v <= 360)).sum()),
            "missed": int((v == 0).sum()),
            "at_close": int((v == 720).sum()),
            "median_h": median(v[hits] - 361),
            "review": r,
            "miss": m,
            "hours": delay,
            "cost": r + 36 * m + 0.1 * delay,
        }
    for name in ("open", "free", "current"):
        b = rows["native"]
        v = rows[name]
        # With the delay price proportional to the miss price.
        diff = v["miss"] - b["miss"] + (v["hours"] - b["hours"]) / 360
        v["break_even_vs_native"] = (b["review"] - v["review"]) / diff if diff > 0 else None
    d = a[a["alt"] == 1]
    add = (d["open"] > 360) & (d["current"] == 0)
    fresh = (d["after"] > 0) & (d["after"] <= d["open"])
    matched = (d["open"] > 360) & (d["current"] > 360)
    gains = d["current"][matched] - d["open"][matched]
    rows["paired"] = {
        "added": int(add.sum()),
        "added_before_close_new": int((add & fresh & (d["open"] < 720)).sum()),
        "added_close_new": int((add & fresh & (d["open"] == 720)).sum()),
        "added_only_old": int((add & ~fresh).sum()),
        "added_before_close_old": int((add & ~fresh & (d["open"] < 720)).sum()),
        "all_only_old": int(((d["open"] > 360) & ~fresh).sum()),
        "no_flag": int((d["native"] == 0).sum()),
        "evidence_but_no_flag": int(((d["free"] > 0) & (d["native"] == 0)).sum()),
        "no_evidence": int((d["free"] == 0).sum()),
        "common": len(gains),
        "earlier": int((gains > 0).sum()),
        "median_gain": median(gains),
    }
    return rows


def replay():
    paths = []
    aux = []
    for seed in range(2):
        with np.load(folder(148) / f"results/cohort-{seed}.npz") as z:
            for alt, prefix in enumerate(("", "alt_")):
                x = z[prefix + "query_mae"]
                f = x > z[prefix + "upper"][:, None]
                ref = z[prefix + "bank_mae_mean_max"]
                assert np.isfinite(x).all() and (x >= 0).all() and x.shape[1] == 30
                for delta in [0, 0.25] if alt else [0]:
                    evidence = x.cumsum(axis=1) > 30 * (ref + delta)[:, None]
                    opened = np.maximum.accumulate(f, axis=1) & evidence
                    current = f & evidence
                    assert not (np.maximum.accumulate(current, axis=1) & ~opened).any()
                    assert not (opened & ~evidence).any()
                    assert np.array_equal(opened[:, -1], f.any(axis=1) & (x.mean(axis=1) > ref + delta))
                    if delta:
                        aux.append(
                            {
                                "cohort": seed,
                                "current": int(current.any(axis=1).sum()),
                                "open": int(opened.any(axis=1).sum()),
                                "free": int(evidence.any(axis=1).sum()),
                            }
                        )
                        continue
                    v = np.zeros(
                        len(x),
                        dtype=[
                            (k, "<i4")
                            for k in ("cohort", "alt", "index", "native", "current", "open", "free", "after", "close")
                        ],
                    )
                    v["cohort"] = seed
                    v["alt"] = alt
                    v["index"] = np.arange(len(x))
                    v["close"] = 720
                    for k, mask in [
                        ("native", f),
                        ("current", current),
                        ("free", evidence),
                        ("open", opened),
                        ("after", f & (np.arange(30) >= 15) & bool(alt)),
                    ]:
                        v[k] = 24 * first(mask)
                    assert np.array_equal(
                        v["open"], np.where((v["native"] > 0) & (v["free"] > 0), np.maximum(v["native"], v["free"]), 0)
                    )
                    paths.append(v)
    a = np.concatenate(paths)
    return {"total": totals(a), "cohorts": [totals(a[a["cohort"] == j]) for j in range(2)], "delta025": aux}, a


def zema():
    src = OLD["load"](69)
    _, rows, v = src["load"]()
    out = []
    with np.load(folder(69) / "results/paths.npz") as saved:
        np.testing.assert_array_equal(rows, saved["source_rows"])
        for seed in [76901, 76902]:
            fit, idx = saved[f"fit_{seed}"], saved[f"targets_{seed}"]
            y = np.abs(v - saved[f"forecasts_{seed}"][:, None, None, None, :])
            for m in range(2):
                train = y[m, 0, 0, fit]
                bank = y[m, 0, 0, idx].mean(axis=-1)
                for rep in [0, 1]:
                    for lev, cooling in enumerate([100, 3, 20]):
                        x = y[m, rep, lev, idx]
                        f = np.array([OLD["detectors"](r, train.mean(), train.std()) for r in x])
                        evidence = []
                        for j, path in enumerate(x):
                            rule = OpenMAE(
                                {"ref": np.delete(bank, j)}, horizon=60, minimum=10, quota="1/40", tolerance=1
                            )
                            log = [rule.update(t, flag=bool(b)) for t, b in zip(path, f[j, 3])]
                            evidence.append([s["first_evidence"] is not None for s in log])
                            assert sum(s["alert"] for s in log) == int(
                                f[j, 3].any() and path.mean() > np.delete(bank, j).max() + 1
                            )
                        for i, key in enumerate(["PH", "ADWIN", "DDM", "CUSUM"]):
                            raw = f[:, i]
                            current = first(raw & evidence)
                            opened = first(np.maximum.accumulate(raw, axis=1) & evidence)
                            out.append(
                                {
                                    "seed": seed,
                                    "sensor": m + 1,
                                    "repeat": rep,
                                    "cooling": cooling,
                                    "source": key,
                                    "native": int(raw.any(axis=1).sum()),
                                    "current": int((current > 0).sum()),
                                    "opened": int((opened > 0).sum()),
                                    "median_s": median(opened[opened > 0]),
                                    "ticks": opened.tolist(),
                                }
                            )
    return out
