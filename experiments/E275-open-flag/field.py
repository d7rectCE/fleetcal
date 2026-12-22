"""Frozen four-hypothesis NYISO transfer and a short-reference diagnostic."""

from fractions import Fraction
from statistics import median

import numpy as np
from archive import ZONES, load
from scipy import signal, special, stats

from fleetcal.open_mae import OpenFleet

NAMES = (*ZONES, "common")


def features(x, scales):
    loss = np.abs(x) / scales
    return np.concatenate([loss, np.median(loss, axis=-1, keepdims=True)], axis=-1)


def ar_fit(x):
    # Same centered OLS/AIC and t fit as E02, with separate lag blocks.
    mu = x.mean()
    w = np.lib.stride_tricks.sliding_window_view(x - mu, 11, axis=1).reshape(-1, 11)
    y = w[:, -1]
    fits = []
    for p in range(11):
        design = w[:, 9::-1][:, :p]
        coef = np.linalg.lstsq(design, y, rcond=None)[0] if p else np.array([])
        residual = y - design @ coef
        fits.append((len(y) * np.log(np.mean(residual**2)) + 2 * p, coef, residual))
    _, coef, u = min(fits, key=lambda v: v[0])
    if np.any(np.abs(np.roots(np.r_[1.0, -coef])) >= 1):
        raise ValueError("unstable AR fit")
    u = u - u.mean()
    df, _, scale = stats.t.fit(u, floc=0.0)
    return {
        "mean": float(mu),
        "ar": coef.tolist(),
        "df": float(np.clip(df, 2.1, 200)),
        "scale": float(scale),
    }, stats.rankdata(u) - 1


def sieve(fits, ranks, scales, seed):
    # Resample aligned residual ranks; randomize inside each marginal rank cell.
    rng = np.random.default_rng(seed)
    n = len(ranks)
    banks = []
    for start in range(0, 3999, 200):
        shape = (min(200, 3999 - start), 920)
        ids = rng.integers(0, n, size=shape)
        paths = []
        for j, model in enumerate(fits):
            u = (ranks[ids, j] + rng.random(shape)) / n
            innovations = special.stdtrit(model["df"], np.clip(u, 1e-15, 1 - 1e-15)) * model["scale"]
            y = signal.lfilter([1.0], np.r_[1.0, -np.array(model["ar"])], innovations, axis=1)
            paths.append(y[:, 200:] + model["mean"])
        banks.append(features(np.stack(paths, axis=-1), scales).mean(axis=1))
    result = np.vstack(banks)
    assert result.shape == (3999, 4) and np.isfinite(result).all()
    return result


def cusum(z, center, sd):
    s = np.zeros(4)
    flags = np.zeros_like(z, dtype=bool)
    for t, row in enumerate(z):
        s = np.maximum(0, s + (row - center) / sd - 0.25)
        flags[t] = s > 5
        s[flags[t]] = 0
    return flags


def plan(scales, bank):
    return {
        "horizon": 720,
        "minimum": 1,
        "budget": "1/20",
        "tolerance": 0,
        "scales": dict(zip(ZONES, scales.tolist())),
        "banks": {k: {"reference": list(bank[:, j])} for j, k in enumerate(NAMES)},
    }


def exact_means(x, scales):
    sums = [Fraction()] * 4
    scale = [Fraction(str(v)) for v in scales]
    for row in x:
        z = [Fraction(str(abs(v))) / s for v, s in zip(row, scale)]
        for j, v in enumerate([*z, median(z)]):
            sums[j] += v
    return [str(v / len(x)) for v in sums]


def evaluate(data, keys, plans, scales, center, sd):
    rows = []
    for key in keys:
        for scenario in ("actual", "local", "shared"):
            x = data[key].copy()
            if scenario == "local":
                x[360:, 0] *= 2
            if scenario == "shared":
                x[360:] *= 2
            z = features(x, scales)
            f = cusum(z, center, sd)
            for label, params in plans.items():
                m = OpenFleet(**params)
                current = dict.fromkeys(NAMES, None)
                for t, (loss, flag) in enumerate(zip(abs(x), f), 1):
                    out = m.update(dict(zip(ZONES, loss.tolist())), flags=dict(zip(NAMES, flag.tolist())))
                    for k, r in out.items():
                        if r["confirmed"] and r["flag"] and not current[k]:
                            current[k] = t
                for j, k in enumerate(NAMES):
                    r = out[k]
                    assert bool(r["issued_at"]) == bool(r["first_evidence"] and r["first_flag"])
                    rows.append(
                        {
                            "month": key,
                            "scenario": scenario,
                            "bank": label,
                            "name": k,
                            "mean_loss": float(z[:, j].mean()),
                            "mae_MW": float(abs(x[:, j]).mean()) if j < 3 else None,
                            "flags": int(f[:, j].sum()),
                            "current": current[k],
                            "p": r["p_period"],
                            "first_flag": r["first_flag"],
                            "first_evidence": r["first_evidence"],
                            "issued": r["issued_at"],
                        }
                    )
    return rows


def summarize(rows, keys, label):
    look = {(r["month"], r["scenario"], r["name"]): r for r in rows if r["bank"] == label}
    obs = [r for r in look.values() if r["scenario"] == "actual"]
    out = {
        "windows": len(keys),
        "raw": sum(bool(r["first_flag"]) for r in obs),
        "current": sum(bool(r["current"]) for r in obs),
        "open": sum(bool(r["issued"]) for r in obs),
        "raw_flags": sum(r["flags"] for r in obs),
    }
    for mode, target in [("local", ZONES[0]), ("shared", "common")]:
        lag = []
        collateral = 0
        changes = {k: 0 for k in NAMES}
        for key in keys:
            for k in NAMES:
                before = look[key, "actual", k]["issued"]
                after = look[key, mode, k]["issued"]
                if before is None and after and after > 360:
                    changes[k] += 1
                    if k == target:
                        lag.append(after - 361)
                    if mode == "local" and k in ZONES[1:]:
                        collateral += 1
        out[mode] = {"target": target, "new": changes, "lag_h": lag, "unaffected": collateral}
    out["pass_transfer"] = (
        len(keys) >= 8
        and all(2 * len(out[k]["lag_h"]) > len(keys) for k in ("local", "shared"))
        and out["local"]["unaffected"] == 0
    )
    return out


def field():
    data, excluded, hashes = load()
    train = [k for k in data if k[:4] == "2014"][:3]
    refs = [k for k in data if "2015" <= k[:4] <= "2024"]
    test = [k for k in data if k[:4] == "2025"]
    assert len(train) == 3 and len(refs) >= 3 and test and max(train) < min(refs) and max(refs) < min(test)
    x = np.vstack([data[k] for k in train])
    scales = abs(x).mean(axis=0)
    z = features(x, scales)
    center, sd = z.mean(axis=0), z.std(axis=0)
    real = np.asarray([exact_means(data[k], scales) for k in refs])
    plans = {"rank": plan(scales, real)}
    short = np.stack([data[k] for k in refs[-3:]])
    fits, ri = zip(*(ar_fit(short[:, :, j]) for j in range(3)))
    ranks = np.stack(ri, axis=1)
    diag = {}
    for seed in [27501, 27502]:
        print("AR calibration", seed, flush=True)
        b = sieve(fits, ranks, scales, seed)
        label = f"ar{seed}"
        plans[label] = plan(scales, b)
        threshold = np.sort(b, axis=0)[-50]
        audit = []
        for key, means in zip(refs[:-3], real[:-3]):
            flags = cusum(features(data[key], scales), center, sd).any(axis=0)
            for j, k in enumerate(NAMES):
                if flags[j] and Fraction(means[j]) > Fraction(str(threshold[j])):
                    audit.append([key, k])
        diag[label] = {
            "threshold": threshold.tolist(),
            "history_R": len(audit),
            "windows": len(refs) - 3,
            "history_rate": len(audit) / (len(refs) - 3),
            "history_issues": audit,
        }
    rows = evaluate(data, test, plans, scales, center, sd)
    summaries = {label: summarize(rows, test, label) for label in plans}

    def changes(mode):
        return [(r["month"], r["scenario"], r["name"], r["issued"]) for r in rows if r["bank"] == mode and r["issued"]]

    agree = (
        changes("ar27501") == changes("ar27502")
        and diag["ar27501"]["history_issues"] == diag["ar27502"]["history_issues"]
    )
    return (
        {
            "source_sha256": hashes,
            "excluded": excluded,
            "train": train,
            "refs": refs,
            "test": test,
            "scales": scales.tolist(),
            "center": center.tolist(),
            "sd": sd.tolist(),
            "fits": fits,
            "short": refs[-3:],
            "ar": diag,
            "ar_agree": agree,
            "ar_screen": agree and all(v["history_rate"] <= 0.05 for v in diag.values()),
            "summaries": summaries,
            "paths": rows,
        },
        plans["rank"],
        data[test[0]],
    )
