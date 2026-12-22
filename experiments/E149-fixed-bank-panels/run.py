"""E149: frozen-bank calibration checked on independent, correlated 720-hour panels."""

import hashlib
import json
import platform
import sys
import time
from functools import lru_cache
from pathlib import Path

import numba
import numpy as np
import scipy
from scipy.stats import beta, binom

from fleetcal.period import conditional_rank_bounds, strict_threshold

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
SEED = 20261212149
LAWS = ("gaussian", "heavy", "garch")
K, M, N, PAIRS, BATCH = 10, 3999, 60000, 3000, 32
Q, DELTA, ETA = 0.005, 0.05 / 120, 0.05 / 180
H, W, BURN = 720, 24, 512
PROTECTED = ("bates", "wilks", "ordinary")
POLICIES = (*PROTECTED, "native", "closing")
SCENARIOS = ("bias", "burst")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources():
    files = [HERE / "README.md", HERE / "run.py", HERE.parents[1] / "fleetcal" / "period.py"]
    return {f.name: digest(f) for f in files}


def save(name, value):
    with (OUT / name).open("w", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, indent=2, sort_keys=True, allow_nan=False)
        f.write("\n")


@numba.njit(cache=False)
def process(private, common, garch):
    for i in range(private.shape[0]):
        for k in range(private.shape[1]):
            e = 0.0
            v = 1.0
            for t in range(private.shape[2]):
                z = np.sqrt(0.7) * private[i, k, t] + np.sqrt(0.3) * common[i, t]
                if garch:
                    v = 0.05 + 0.10 * e * e + 0.85 * v
                    e = np.sqrt(v) * z
                else:
                    e = 0.7 * e + np.sqrt(0.51) * z
                private[i, k, t] = e
    return private[:, :, BURN:]


def paths(rng, n, law, steps):
    def draw(shape):
        if law == "heavy":
            return rng.standard_t(3, size=shape) / np.sqrt(3.0)
        return rng.standard_normal(shape)

    return process(draw((n, K, steps + BURN)), draw((n, steps + BURN)), law == "garch")


def mae(e):
    if e.shape[-1] != H or not np.isfinite(e).all():
        raise ValueError("Incomplete trajectory")
    return np.abs(e).reshape(*e.shape[:-1], H // W, W).mean(axis=-1)


def generate(law, cohort, m, n, pairs, smoke=False):
    key = [SEED, LAWS.index(law), cohort]

    def rng(role):
        return np.random.default_rng(np.random.SeedSequence([*key, role] + ([99] if smoke else [])))

    fit = np.abs(paths(rng(0), 1, law, 2048)[0])
    chunks = np.column_stack((fit[:, :2040].reshape(K, 85, W).mean(axis=2), fit[:, 2040:].mean(axis=1)))
    data = {"fit": chunks}
    for role, size, name in [(1, m, "bank"), (2, n, "audit")]:
        generator = rng(role)
        maximum = np.empty((size, K))
        mean = np.empty_like(maximum)
        alt = np.empty((2, pairs, 2, H // W)) if role == 2 else None
        for start in range(0, size, BATCH):
            end = min(size, start + BATCH)
            e = paths(generator, end - start, law, H)
            values = mae(e)
            maximum[start:end] = values.max(axis=2)
            mean[start:end] = values.mean(axis=2)
            if role == 2 and start < pairs:
                stop = min(end, pairs)
                for j, case in enumerate(SCENARIOS):
                    changed = e[: stop - start, :2].copy()
                    if case == "bias":
                        changed[:, :, 360:] += 1
                    else:
                        changed[:, :, 360:384] *= 2
                    alt[j, start:stop] = mae(changed)
                    assert np.array_equal(alt[j, start:stop, :, :15], values[: stop - start, :2, :15])
        data[name + "_max"] = maximum
        data[name + "_mean"] = mean
        if role == 2:
            data["alternative"] = alt
    return data


def ranks(m):
    bounds = np.asarray(conditional_rank_bounds(m, DELTA))
    wilks = int(np.count_nonzero(binom.cdf(np.arange(m), m, Q) <= DELTA))
    result = {"ordinary": int(Q * (m + 1)), "wilks": wilks, "bates": int((bounds <= Q).sum())}
    return result, bounds


def release(x, sorted_maxima, upper):
    m = len(sorted_maxima)
    slots, bounds = ranks_cached(m)
    r = m - np.searchsorted(sorted_maxima, x, side="left")
    native = x > upper
    flags = {
        "ordinary": native & ((r + 1) / (m + 1) <= Q),
        "bates": native & (bounds[r] <= Q),
        "wilks": native & (r < slots["wilks"]),
        "native": native,
    }
    for key, j in slots.items():
        cutoff = sorted_maxima[-j] if j else np.inf
        if key == "ordinary":
            assert cutoff == strict_threshold(sorted_maxima, Q)
        assert np.array_equal(flags[key], native & (x > cutoff))
    return flags


ranks_cached = lru_cache(None)(ranks)


def one_sided(x, n, eta):
    lo = np.where(x > 0, beta.ppf(eta, x, n - x + 1), 0.0)
    hi = np.where(x < n, beta.ppf(1 - eta, x + 1, n - x), 1.0)
    return lo, hi


def analyse(data, smoke=False):
    fit = data["fit"]
    u = fit.mean(axis=1) + 3 * fit.std(axis=1)
    bank = data["bank_max"]
    m, n, pairs = len(bank), len(data["audit_max"]), data["alternative"].shape[1]
    if not smoke:
        assert (m, n, pairs) == (M, N, PAIRS)
    assert all(np.isfinite(val).all() for val in data.values())
    assert fit.shape == (K, 86) and data["alternative"].shape == (2, pairs, 2, 30)
    maxima = np.sort(np.where(bank > u, bank, -np.inf), axis=0)
    mean_bank = np.sort(data["bank_mean"], axis=0)
    null = {key: np.zeros((n, K), dtype=bool) for key in POLICIES}
    alternative = {key: np.zeros((2, pairs, 2, 30), dtype=bool) for key in POLICIES}
    j = ranks_cached(m)[0]["ordinary"]
    for k in range(K):
        base = release(data["audit_max"][:, k], maxima[:, k], u[k])
        for key, yes in base.items():
            null[key][:, k] = yes
        null["closing"][:, k] = data["audit_mean"][:, k] > mean_bank[-j, k] if j else False
        if k < 2:
            x = data["alternative"][:, :, k, :]
            for key, yes in release(x, maxima[:, k], u[k]).items():
                alternative[key][:, :, k] = yes
            if j:
                alternative["closing"][:, :, k, -1] = x.mean(axis=-1) > mean_bank[-j, k]
    report = {"empty": np.isneginf(maxima).sum(axis=0).tolist(), "policies": {}}
    for key, mask in null.items():
        v = mask.sum(axis=1)
        x = mask.sum(axis=0)
        low, high = one_sided(x, n, ETA if key in PROTECTED else 0.05)
        row = {
            "false": x.tolist(),
            "mean_V": float(v.mean()),
            "any": float((v > 0).mean()),
            "counts_V": np.bincount(v, minlength=K + 1).tolist(),
            "lower": low.tolist(),
            "upper": high.tolist(),
            "sum_upper": float(high.sum()),
            "max_upper": float(high.max()),
            "above": int((low > Q).sum()),
            "within": int((high <= Q).sum()),
            "mixed": {},
        }
        for i, scenario in enumerate(SCENARIOS):
            hits = alternative[key][i]
            first = np.where(hits.any(axis=-1), (hits.argmax(axis=-1) + 1) * W, H + 1)
            if key != "closing":
                assert np.all(hits <= alternative["native"][i])
            # Only the two changed paths are transformed. Healthy columns are untouched by construction.
            mixed = mask[:pairs].copy()
            mixed[:, :2] = first <= H
            np.testing.assert_array_equal(mixed[:, 2:], mask[:pairs, 2:])
            row["mixed"][scenario] = {
                "healthy_total": int(mixed[:, 2:].sum()),
                "first_counts": np.bincount(np.where(first <= H, first // W, 0).ravel(), minlength=31).tolist(),
                "early": int((first <= 360).sum()),
                "by528": int(((first > 360) & (first <= 528)).sum()),
                "post": int(((first > 360) & (first <= H)).sum()),
                "miss": int((first > H).sum()),
            }
        row["has_release"] = bool(x.sum() or alternative[key].any())
        report["policies"][key] = row
    return report


def check():
    assert ranks_cached(M)[0] == {"ordinary": 20, "wilks": 7, "bates": 4}
    assert one_sided(np.array([241, 242]), N, ETA)[1][0] <= Q < one_sided(np.array([241, 242]), N, ETA)[1][1]
    for b in [np.full(M, -np.inf), np.ones(M), np.arange(M, dtype=float)]:
        release(np.array([-1.0, 0.0, 1.0, 2.0, 3998.0, 3999.0]), b, 0.0)
    for garch in [False, True]:
        raw = np.ones((1, K, BURN + 2))
        end = process(raw, np.zeros((1, BURN + 2)), garch)
        assert end.shape == (1, K, 2) and np.isfinite(end).all()
        assert np.allclose(raw[0, :, 0], np.sqrt(0.7) * np.sqrt(0.9 if garch else 0.51))
    for law in LAWS:
        a = generate(law, 0, 45, 24, 12, True)
        b = generate(law, 0, 45, 24, 12, True)
        assert all(np.array_equal(a[k], b[k]) for k in a)
        analyse(a, True)
    try:
        mae(np.full((1, H), np.nan))
    except ValueError:
        pass
    else:
        raise AssertionError("missing samples")
    print("Three smoke laws, seeds, ties, thresholds, missingness and CP boundaries OK")


def run(verify):
    status = OUT / "status.json"
    if verify:
        receipt = json.loads(status.read_text(encoding="utf-8"))
        assert receipt["state"] == "complete" and receipt["sources"] == sources()
        assert all(digest(OUT / name) == v for name, v in receipt["artifacts"].items())
    else:
        OUT.mkdir(exist_ok=False)
        receipt = {
            "sources": sources(),
            "state": "running",
            "artifacts": {},
            "versions": [platform.python_version(), np.__version__, scipy.__version__, numba.__version__],
        }
        save("status.json", receipt)
    start = time.perf_counter()
    report = {"ranks": ranks_cached(M)[0], "cells": {}}
    for law in LAWS:
        for c in (0, 1):
            name = f"{law}-{c}"
            file = OUT / (name + ".npz")
            if verify:
                with np.load(file, allow_pickle=False) as z:
                    data = {k: z[k] for k in z.files}
            else:
                data = generate(law, c, M, N, PAIRS)
                np.savez_compressed(file, **data)
                receipt["artifacts"][file.name] = digest(file)
            report["cells"][name] = analyse(data)
            print(name, round(time.perf_counter() - start, 1), "s", flush=True)
    for rule in PROTECTED:
        rows = [cell["policies"][rule] for cell in report["cells"].values()]
        report[rule] = {
            "within": sum(r["within"] for r in rows),
            "above": sum(r["above"] for r in rows),
            "pass": all(r["has_release"] and r["within"] == K for r in rows),
        }
    if verify:
        assert report == json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
    else:
        assert receipt["sources"] == sources()
        save("summary.json", report)
        receipt["artifacts"]["summary.json"] = digest(OUT / "summary.json")
        receipt.update(state="complete", seconds=time.perf_counter() - start)
        save("status.json", receipt)
    print({k: report[k] for k in PROTECTED})


if __name__ == "__main__":
    if not __debug__ or sys.argv[1:] not in (["--smoke"], ["--run"], ["--verify"]):
        raise SystemExit("use --smoke, --run or --verify, assertions enabled")
    if sys.argv[1] == "--smoke":
        check()
    else:
        run(sys.argv[1] == "--verify")
