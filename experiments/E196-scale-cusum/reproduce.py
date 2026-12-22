"""Paired simulations and archived SCADA replay, E196."""

import argparse
import hashlib
import json
import math
import platform
import sys
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from paths import (
    ALT,
    ARCH,
    BASIS,
    BATCH,
    CASES,
    CODE,
    DESIGN,
    E04,
    E05,
    HERE,
    METHODS,
    SEEDS,
    SIZES,
    D,
    H,
    N,
    Q,
    changes,
    crossings,
    mask_bank,
    maxima,
    prepare,
    sample,
    scores,
    settings,
)
from scipy.stats import beta, binom

from fleetcal.detectors import CUSUM, DetectorSpec, path_max
from fleetcal.scale_cusum import ScaleBank, ScaleCUSUM, _components, _contribution

RES = HERE / "results"
SHAPES = tuple(c["name"] for c in CASES)
VERIFY = False


def check(ok, msg):
    if not ok:
        raise AssertionError(msg)


def sha(path):
    b = path.read_bytes()
    if path.suffix in (".md", ".csv", ".py", ".json"):
        b = b.replace(b"\r\n", b"\n")
    if path.name == "README.md":
        b = b.split("\n## Результат".encode())[0].rstrip()
    return hashlib.sha256(b).hexdigest()


def encode(v):
    return (json.dumps(v, ensure_ascii=False, sort_keys=True, allow_nan=False) + "\n").encode()


def save(file, content):
    if not VERIFY:
        file.write_bytes(content)
    check(file.read_bytes().replace(b"\r\n", b"\n") == content, str(file))


def ci(k, n, count):
    tail = 0.05 / (2 * count)
    return [
        float(beta.ppf(tail, k, n - k + 1)) if k else 0.0,
        float(beta.ppf(1 - tail, k + 1, n - k)) if k < n else 1.0,
    ]


def smoke():
    sys.path.insert(0, str(HERE.parent / "E04C-fitted-portfolio"))
    from portfolio import observed_paths

    bank = ScaleBank(np.arange(200000, dtype=float), horizon=H)
    for k, j in zip((100, 10, 5), (60, 600, 1200), strict=True):
        check(bank.threshold(Fraction(1, 20 * k)) == 200000 - j, "cut")
    for g in range(3):
        params = settings(g)
        z, keep = sample(196013, g, 0, 0, mask_bank(g), 4)
        mx = maxima(z, keep, params)
        check(np.isfinite(mx).all(), "finite")
        x = np.where(keep[0], z[0], np.nan)
        ref = x[:N]
        info = prepare(ref, params, True)
        path = scores(info, x[N:], params, False)
        check(np.array_equal(mx[0, :7], np.max(path, axis=1)), "maxima")
        det = ScaleCUSUM.fit(ref, phi=params[0], alpha=params[1], beta=params[2])
        public = det.path(x[N:])
        np.testing.assert_equal(path[0], np.where(np.isnan(public), -np.inf, public))
        c = _components(x[N:], det.center, *params[:3])
        inputs = np.array([_contribution(e, a, d, det.variance, 1.5) for e, a, d in c if np.isfinite(e)])
        np.testing.assert_allclose(path_max(inputs, [DetectorSpec(CUSUM, 0.0)])[0], mx[0, 0], atol=1e-12)
        old = observed_paths(info[2], x[N:])[:, 0]
        np.testing.assert_allclose(old, np.where(np.isfinite(x[N:]), path[4], old), rtol=0, atol=1e-10)
        np.testing.assert_allclose(old.max(), mx[0, 4], rtol=0, atol=1e-10)
        prefix = x[N:].copy()
        prefix[300:] = 17
        np.testing.assert_equal(scores(info, prefix, params, False)[:, :300], path[:, :300])
        limits = np.tile(np.sort(mx, axis=0)[1][:, None], (1, 9))
        r = changes(z, keep, params, limits)
        for i, (tau, scale) in enumerate(ALT):
            y = x[N:].copy()
            y[int(tau) :] = params[3] + scale * (y[int(tau) :] - params[3])
            values = scores(info, y, params, False)
            for k, raw in enumerate(values):
                for slot in (0, 6, 7, 9, 10):
                    hit = raw >= limits[k, 0] if slot in (6, 9) else raw > limits[k, 0]
                    if slot >= 9:
                        hit[: int(tau)] = False
                    check(r[0, i, k, slot] == (hit.argmax() if hit.any() else H), "first crossing")
    print("E196 smoke OK", flush=True)


def cutoffs(train, g):
    # Local, conservative union of laws (each with its own preprocessing),
    # population overlap bounds, illustrative uncalibrated operating point.
    cut = np.full((D, 9), np.inf)
    for j in range(3):
        rank = math.floor(0.6 * Q[j] * (SIZES[0] + 1))
        cut[:, j] = train[g][-rank]
        cut[:, j + 3] = np.maximum(train[0][-rank], train[1][-rank])
    tail = 0.01 / (2 * 28)
    lo = int(binom.ppf(tail, SIZES[0], Q[0]))
    hi = int(binom.isf(tail, SIZES[0], Q[0])) + 1
    check(
        0 < lo < hi and binom.cdf(lo - 1, SIZES[0], Q[0]) <= tail and binom.sf(hi - 1, SIZES[0], Q[0]) <= tail,
        "order bracket",
    )
    cut[:7, 6] = train[g][-hi, :7]
    cut[:7, 7] = train[g][-lo, :7]
    cut[3, 8] = 5.0
    return cut, (hi, lo)


def calculate(seed, g, role, limits=None):
    n = SIZES[role]
    bank = mask_bank(g)
    params = settings(g)

    def call(i):
        z, keep = sample(seed, g, role, i, bank)
        return changes(z, keep, params, limits) if role == 2 else maxima(z, keep, params)

    with ThreadPoolExecutor(max_workers=9) as pool:
        out = np.concatenate(list(pool.map(call, range(n // BATCH))))
    check(len(out) == n and np.isfinite(out).all(), "missing rows")
    return out


def modes(k):
    return [0, 1, 2] + ([3, 4, 5] if k < 7 else []) + ([8] if k == 3 else [])


def risk(mx, cut):
    result = []
    for k, name in enumerate(METHODS):
        for j in modes(k):
            count = int((mx[:, k] > cut[k, j]).sum())
            result.append(
                {
                    "method": name,
                    "slot": j,
                    "cut": float(cut[k, j]),
                    "n": len(mx),
                    "count": count,
                    "ci": ci(count, len(mx), 256),
                }
            )
    return result


def summarize_hits(t, tau, deadline):
    timely = (t >= tau) & (t < tau + deadline)
    n = len(t)
    count = int(timely.sum())
    delays = t[timely] - tau + 1
    return {
        "hit": count,
        "early": int((t < tau).sum()),
        "n": n,
        "ci": ci(count, n, 8192),
        "deadline": deadline,
        "penalty": float((delays.sum() + (n - count) * deadline) / n),
        "median": float(np.median(delays)) if count else None,
    }


def power(out):
    data = []
    for i, (a, scale) in enumerate(ALT):
        tau = int(a)
        for k, name in enumerate(METHODS):
            for j in modes(k):
                for d in sorted({168, 360, 648, H - tau}):
                    if d > H - tau:
                        continue
                    data.append(
                        {
                            "method": name,
                            "tau": tau,
                            "s": float(scale),
                            "slot": j,
                            **summarize_hits(out[:, i, k, j], tau, d),
                        }
                    )
    return data


def matched(out):
    data = []
    n = len(out)
    tail = 0.02 / (2 * 28 * len(ALT))
    err = math.sqrt(math.log(1 / tail) / (2 * n))
    for i, (a, scale) in enumerate(ALT):
        tau = int(a)
        rem = H - tau
        for k, name in enumerate(METHODS[:7]):
            v = out[:, i, k, :]
            sure = (v[:, 6] >= tau) & (v[:, 10] < H)
            possible = (v[:, 7] >= tau) & (v[:, 9] < H)
            check(np.all(~sure | possible), "success order")
            lower = np.where(possible, v[:, 9] - tau + 1, rem)
            upper = np.where(sure, v[:, 10] - tau + 1, rem)
            check(np.all(lower <= upper), "delay order")
            t, u = int(sure.sum()), int(possible.sum())
            data.append(
                {
                    "method": name,
                    "tau": tau,
                    "s": scale,
                    "sure": t,
                    "possible": u,
                    "n": n,
                    "power": [
                        float(beta.ppf(tail, t, n - t + 1)) if t else 0.0,
                        float(beta.ppf(1 - tail, u + 1, n - u)) if u < n else 1.0,
                    ],
                    "delay": [
                        max(1.0, float(lower.mean() - rem * err)),
                        min(float(rem), float(upper.mean() + rem * err)),
                    ],
                }
            )
    return data


def scada(seed, cuts):
    original = json.loads((E05 / "scada-holdout.json").read_bytes())
    logs = []
    legacy = {}
    limit = original["threshold"]
    base = pd.read_csv(E05 / "scada-holdout.csv")
    lookup = {(r.turbine, r.period, r.mode): r.first for r in base.itertuples()}
    for filename, digest in original["files"].items():
        src = ARCH / filename
        check(sha(src) == digest, "SCADA source")
        label = filename.split(".")[0]
        g = int(label.startswith("Penmanshiel"))
        df = pd.read_csv(src, usecols=["target_year", "healthy_soft", "r_healthy_soft"])
        x = df.r_healthy_soft.where(df.healthy_soft)
        ref = x[df.target_year == 2020].to_numpy()[:N]
        future = x[df.target_year == 2022].to_numpy()
        check(len(ref) == N and len(future) == 8760, "timeline")
        params = settings(g)
        info = prepare(ref, params, True)
        med = np.nanmedian(ref)
        for period in range(12):
            orig = future[period * H : period * H + H]
            for i, (a, scale) in enumerate([(0, 1.0), *ALT]):
                tau = int(a)
                y = orig.copy()
                if i:
                    y[tau:] = med + scale * (y[tau:] - med)
                path = scores(info, y, params, False)
                times = np.array([crossings(row, cuts[g][k], tau) for k, row in enumerate(path)])
                first = path[4] > limit
                key = (label, period, "scale" if i else "historical")
                tick = int(first.argmax() if first.any() else H)
                if i == 0 or (tau == 72 and scale == 1.5):
                    check(lookup[key] == tick, "E05G")
                    legacy[key] = tick
                logs.append(
                    {
                        "seed": seed,
                        "label": label,
                        "period": period,
                        "tau": tau,
                        "s": float(scale),
                        "obs": int(np.isfinite(orig).sum()),
                        "ref": int(np.isfinite(ref).sum()),
                        "times": times[:, [0, 1, 3, 4, 8]].tolist(),
                        "legacy": tick,
                    }
                )
    check(legacy == lookup, "all old times")
    stats = []
    for farm in ("Kelmarsh", "Penmanshiel"):
        rows = [r for r in logs if r["label"].startswith(farm)]
        old = rows[::7]
        for k, name in enumerate(METHODS[:7]):
            for slot, j in enumerate((0, 1, 3, 4, 8)):
                if j == 8 and k != 3:
                    continue
                t0 = np.array([q["times"][k][slot] for q in old])
                for i, (a, scale) in enumerate(ALT):
                    t = np.array([q["times"][k][slot] for q in rows[1 + i :: 7]])
                    tau = int(a)
                    for d in sorted({168, 360, 648, H - tau}):
                        if d > H - tau:
                            continue
                        found = (t >= tau) & (t < tau + d)
                        stats.append(
                            {
                                "farm": farm,
                                "method": name,
                                "slot": j,
                                "tau": tau,
                                "s": scale,
                                "deadline": d,
                                "R": int((t0 < H).sum()),
                                "n": len(t),
                                "found": int(found.sum()),
                                "new": int((found & (t0 == H)).sum()),
                                "new_by_deadline": int((found & ~((t0 >= tau) & (t0 < tau + d))).sum()),
                                "early": int((t < tau).sum()),
                            }
                        )
    return logs, stats


def figure(data):
    fig = Figure(figsize=(10.2, 5.4), layout="constrained")
    ax = fig.subplots()
    methods = ("raw", "rank", "whiten", "fit", "fixed", "fit_full", "fixed_full")
    idx = np.arange(len(methods))
    for g, color in enumerate(("#136B6E", "#AC4F2C")):
        values = []
        for r in data["runs"]:
            if r["g"] == g:
                values.append(
                    [
                        next(
                            t["hit"] / t["n"]
                            for t in r["power"]
                            if t["tau"] == 72
                            and t["s"] == 1.5
                            and t["slot"] == 0
                            and t["deadline"] == 648
                            and t["method"] == m
                        )
                        for m in methods
                    ]
                )
        pos = idx + (0.18 if g else -0.18)
        ax.bar(pos, np.mean(values, axis=0) * 100, width=0.34, color=color, label=SHAPES[g])
        ax.scatter(np.tile(pos, len(values)), np.array(values).ravel() * 100, s=10, color="#143346")
    ax.axhline(80, ls="--", color="#666784", label="Цель 80%")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set(
        ylabel="Первый верный сигнал, %",
        ylim=(0, 103),
        xticks=idx,
        xticklabels=["Модуль", "Ранг", "Обеление", "Оценка", "Известно", "Оценка\nвсе часы", "Известно\nвсе часы"],
        title="Рост масштаба ×1,5  ·  648 часов после изменения  ·  квота 0,0005",
    )
    ax.legend(loc="upper left", frameon=False)
    fig.savefig(HERE / "report/cusum.png", dpi=140)


def main():
    global VERIFY
    parser = argparse.ArgumentParser()
    opts = parser.add_mutually_exclusive_group(required=True)
    for name in ("run", "verify", "smoke", "revalidate"):
        opts.add_argument("--" + name, action="store_true")
    args = parser.parse_args()
    VERIFY = args.verify or args.revalidate
    smoke()
    if args.smoke:
        return
    status = RES / "status.json"
    files = [
        Path(__file__),
        HERE / "README.md",
        HERE / "paths.py",
        CODE / "fleetcal/scale_cusum.py",
        CODE / "fleetcal/detectors.py",
        HERE.parent / "E04C-fitted-portfolio/portfolio.py",
        DESIGN,
        BASIS,
        E05 / "scada-holdout.json",
        E05 / "scada-holdout.csv",
        *[E04 / c["mask_bank"] for c in CASES[:2]],
    ]
    manifest = {
        "sources": {p.resolve().relative_to(CODE).as_posix(): sha(p) for p in files},
        "python": platform.python_version(),
        "versions": {k: version(k) for k in ("numpy", "matplotlib", "scipy", "numba", "pandas")},
    }
    data = {"runs": [], "stress": [], "real": []}
    artifacts = []

    def checkpoint(seed, g, role, vals):
        part = RES / f"data-{seed}-{g}-{role}.npy"
        if not VERIFY:
            np.save(part, vals, allow_pickle=False)
        check(np.array_equal(np.load(part, allow_pickle=False), vals), "array replay")
        artifacts.append(part)
        print(seed, g, role, len(vals), flush=True)
        if not VERIFY:
            status.write_bytes(encode({**manifest, "state": "running", "completed": len(artifacts)}))

    if args.run:
        RES.mkdir(exist_ok=True)
        (HERE / "report").mkdir(exist_ok=True)
        if status.exists():
            check(json.loads(status.read_bytes())["sources"] == manifest["sources"], "source mix")
        status.write_bytes(encode({**manifest, "state": "running", "completed": 0}))
    for seed in SEEDS:
        train = []
        for g in range(2):
            x = calculate(seed, g, 0)
            checkpoint(seed, g, 0, x)
            train.append(np.sort(x, axis=0))
        cuts = []
        for g in range(2):
            cut, orders = cutoffs(train, g)
            cuts.append(cut)
            api = ScaleBank(train[g][:, 0], horizon=H)
            check(api.threshold(Fraction(1, 2000)) == cut[0, 0], "API threshold")
            null = calculate(seed, g, 1)
            checkpoint(seed, g, 1, null)
            alt = calculate(seed, g, 2, cut)
            checkpoint(seed, g, 2, alt)
            rec = {
                "seed": seed,
                "g": g,
                "orders": orders,
                "risk": risk(null, cut),
                "power": power(alt),
                "matched": matched(alt),
                "brackets": cut[:7, 6:8].tolist(),
            }
            data["runs"].append(rec)
            print(
                "primary",
                seed,
                g,
                [(r["method"], r["count"]) for r in rec["risk"] if r["slot"] == 0],
                [
                    (r["method"], r["hit"])
                    for r in rec["power"]
                    if r["slot"] == 0 and r["tau"] == 72 and r["s"] == 1.5 and r["deadline"] == 648
                ],
                flush=True,
            )
        noise = calculate(seed, 2, 3)
        checkpoint(seed, 2, 3, noise)
        data["stress"].append(
            {"seed": seed, "risk": [r for r in risk(noise, cuts[1]) if r["method"] == "fit" and r["slot"] in (0, 1, 2)]}
        )
        logs, stats = scada(seed, cuts)
        log = RES / f"archive-{seed}.json"
        save(log, encode(logs))
        artifacts.append(log)
        data["real"].append({"seed": seed, "stats": stats})
    check(sum(len(r["risk"]) for r in data["runs"] + data["stress"]) <= 256, "null family")
    check(sum(len(r["power"]) for r in data["runs"]) <= 8192, "power family")
    summary = RES / "summary.json"
    save(summary, encode(data))
    if args.run:
        figure(data)
    manifest.update(
        state="complete", artifacts={p.name: sha(p) for p in [*artifacts, summary, HERE / "report/cusum.png"]}
    )
    if args.revalidate:
        # A validation-only code change may be recorded only after exact
        # replay of every array, JSON record and artifact checksum.
        original = json.loads(status.read_bytes())
        check(original["state"] == "complete" and original["artifacts"] == manifest["artifacts"], "changed output")
        for key in ("versions", "python"):
            check(original[key] == manifest[key], "changed environment")
        allowed = {"fleetcal/scale_cusum.py", "experiments/E196-scale-cusum/reproduce.py"}
        check(original["sources"].keys() == manifest["sources"].keys(), "changed source list")
        for key, digest in original["sources"].items():
            check(key in allowed or manifest["sources"][key] == digest, "changed input")
        previous = RES / "status-before-validation.json"
        if not previous.exists():
            previous.write_bytes(status.read_bytes())
        status.write_bytes(encode(manifest))
    save(status, encode(manifest))
    print("E196 verified" if VERIFY else "E196 complete")


if __name__ == "__main__":
    main()
