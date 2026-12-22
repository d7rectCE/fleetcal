"""Forward replay on later years with fixed, trailing and wind-adjusted references."""

import argparse
import hashlib
import json
import platform
import sys
from importlib.metadata import version
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from scipy.stats import hypergeom

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
E26 = HERE.parent / "E26-wind-forward-transfer"
E03 = HERE.parent / "E03-scada-residuals"
E88 = HERE.parent / "E88-scada-loss-daily/results/paths.npz"
OLD = HERE.parent / "E196-scale-cusum"
RES = HERE / "results"
sys.path[:0] = [str(CODE), str(OLD), str(E26)]
sys.dont_write_bytecode = True
from paths import ALT, METHODS, SEEDS, H, N, prepare, scores, settings
from source import hourly_index, load_forward_year, load_frozen_forecast, load_manifest, predict_ridge_spline

METHOD = ("fit", "rank", "fit_mean", "raw", "whiten")
ARM = ("fixed2020", "recent", "wind")
FARMS = ("Kelmarsh", "Penmanshiel")
YEARS = (2023, 2024)
SLOT = ("q0005", "q005", "plain5")
CONFIG = [(0, 1.0)] + [(int(a), s) for a, s in ALT]
EDGES = (4.0, 7.0, 10.0, 13.0)


def check(test, msg):
    if not test:
        raise AssertionError(msg)


def sha(path):
    b = path.read_bytes()
    if path.suffix in (".md", ".json", ".py"):
        b = b.replace(b"\r\n", b"\n")
    if path.name == "README.md":
        b = b.split("\n## Результат".encode())[0].rstrip()
    return hashlib.sha256(b).hexdigest()


def encode(v):
    return (json.dumps(v, ensure_ascii=False, allow_nan=False, sort_keys=True) + "\n").encode()


def cuts_from_summary():
    old = json.loads((OLD / "results/summary.json").read_bytes())
    cuts = np.full((2, 2, 5, 3), np.inf)
    for r in old["runs"]:
        for row in r["risk"]:
            if row["method"] in METHOD and row["slot"] in (0, 1, 8):
                cuts[SEEDS.index(r["seed"]), r["g"], METHOD.index(row["method"]), (0, 1, 8).index(row["slot"])] = row[
                    "cut"
                ]
    check(np.all(np.isfinite(cuts[:, :, :, :2])) and np.all(cuts[:, :, 3, 2] == 5), "frozen cutoffs")
    return cuts


def normalize(x, lag, start, arm):
    sl = slice(0, N) if arm == "fixed2020" else slice(start - N, start)
    ref = x[sl]
    valid = np.isfinite(ref)
    if valid.sum() < 256 or np.std(ref[valid]) == 0:
        return None
    if arm != "wind":
        return ref, 0.0, np.ones(H)
    center = np.median(ref[valid])
    size = np.abs(ref - center)
    overall = max(0.01, float(np.nanmedian(size)))

    def groups(w):
        return np.where(np.isfinite(w), np.searchsorted(EDGES, w, side="right"), len(EDGES) + 1)

    bins = groups(lag[sl])
    scales = np.full(len(EDGES) + 2, overall)
    for j in range(len(EDGES) + 1):
        active = (bins == j) & valid
        if active.sum() >= 80:
            scales[j] = max(0.01, float(np.median(size[active])))
    return (ref - center) / scales[bins], float(center), scales[groups(lag[start : start + H])]


def replay(x, lag, start, g, cuts):
    original = x[start : start + H]
    median = float(np.nanmedian(x[:N]))
    times = np.full((2, 3, len(CONFIG), len(METHOD), 3), H, dtype=np.int16)
    params = settings(g)
    support = []
    for arm, name in enumerate(ARM):
        fit = normalize(x, lag, start, name)
        if fit is None:
            support.append(0)
            continue
        ref, center, scale = fit
        support.append(int(np.isfinite(ref).sum()))
        refinfo = prepare(ref, params, True)
        for pos, (tau, mult) in enumerate(CONFIG):
            current = original.copy()
            if pos:
                current[tau:] = median + mult * (current[tau:] - median)
            v = scores(refinfo, (current - center) / scale, params, False)
            for k, metric in enumerate(METHOD):
                high = v[METHODS.index(metric)][None, None, :] > cuts[:, g, k, :, None]
                times[:, arm, pos, k, :] = np.where(high.any(axis=-1), high.argmax(axis=-1), H)
    return times, support


def smoke():
    rng = np.random.default_rng(197013)
    x = rng.normal(size=2 * N + H)
    lag = rng.uniform(0, 16, len(x))
    x[::9] = np.nan
    lag[::31] = np.nan
    cuts = cuts_from_summary()
    for arm in ARM:
        result = normalize(x, lag, 2 * N, arm)
        updated = x.copy()
        updated[2 * N :] = 100
        other = normalize(updated, lag, 2 * N, arm)
        for a, b in zip(result, other, strict=True):
            np.testing.assert_equal(a, b)
    results, counts = replay(x, lag, 2 * N, 0, cuts)
    check(min(counts) > 256 and np.all(results >= 0), "sample")
    x[N : 2 * N] = np.nan
    r, counts = replay(x, lag, 2 * N, 1, cuts)
    check(counts[1:] == [0, 0] and np.all(r[:, 1:] == H), "unsupported")
    print("E197 smoke OK", flush=True)


def audit(all_results, seed):
    # Inspect six entire periods per year, no independence assumption about turbines.
    rng = np.random.default_rng(seed)
    ids = rng.choice(12, 6, replace=False)
    count = int(all_results[ids].sum())
    k = np.arange(13)
    accepted = k[(hypergeom.cdf(count, 12, k, 6) >= 0.025) & (hypergeom.sf(count - 1, 12, k, 6) >= 0.025)]
    return [count, int(accepted.min()), int(accepted.max())]


def aggregate(rows):
    summary = []
    for farm, year in product(FARMS, YEARS):
        records = [r for r in rows if r["farm"] == farm and r["year"] == year]
        ts = np.array([r["times"] for r in records])
        count = len(ts)
        check(count == (72 if farm == FARMS[0] else 60), "coverage")
        for (i, seed), (j, arm), (k, m), (v, slot) in product(
            enumerate(SEEDS), enumerate(ARM), enumerate(METHOD), enumerate(SLOT)
        ):
            if v == 2 and k != 3:
                continue
            base = ts[:, i, j, 0, k, v]
            old = ts[:, i, 0, 0, k, v]
            original = base < H
            alarm = original.reshape(-1, 12).any(axis=0)
            row = {
                "farm": farm,
                "year": year,
                "seed": seed,
                "arm": arm,
                "method": m,
                "slot": slot,
                "n": count,
                "R": int(original.sum()),
                "active_periods": int(alarm.sum()),
                "rejected": sum(r["support"][j] == 0 for r in records),
                "hours": sum(r["observed"] for r in records),
                "added_alarm": int((original & (old == H)).sum()),
                "removed_alarm": int((~original & (old < H)).sum()),
                "audit": [audit(alarm, z) for z in (197014, 197114)],
                "changes": [],
            }
            for p, (tau, scale) in enumerate(CONFIG[1:], 1):
                hit = ts[:, i, j, p, k, v]
                fixed = ts[:, i, 0, p, k, v]
                for d in sorted({168, 360, H - tau}):
                    if d > H - tau:
                        continue
                    active = (hit >= tau) & (hit < tau + d)
                    new = active & ~original
                    prev = (fixed >= tau) & (fixed < tau + d) & (old == H)
                    row["changes"].append(
                        {
                            "tau": tau,
                            "s": scale,
                            "deadline": d,
                            "total": int(active.sum()),
                            "new": int(new.sum()),
                            "early": int((hit < tau).sum()),
                            "lost": int((prev & ~new).sum()),
                            "added": int((new & ~prev).sum()),
                        }
                    )
            row["passes"] = row["R"] == 0 and core(row)["new"] >= 0.8 * count
            summary.append(row)
    return summary


def core(r):
    return next(t for t in r["changes"] if t["s"] == 1.5 and t["tau"] == 72 and t["deadline"] == 648)


def restore():
    manifest = load_manifest(E26)
    old = load_manifest(E03)
    cuts = cuts_from_summary()
    rows = []
    sources = []
    with np.load(E88, allow_pickle=False) as archive:
        for g, farm in enumerate(FARMS):
            spec = manifest[farm]
            later = {}
            for year in YEARS:
                print("restoring", farm, year, flush=True)
                later[year] = load_forward_year(
                    farm,
                    spec["turbines"],
                    year,
                    old[farm]["rated_kw"],
                    spec["files"][str(year)],
                    reconstruct_export=True,
                )
            for i, turbine in enumerate(spec["turbines"]):
                _, model, _, _, _ = load_frozen_forecast(farm, turbine)
                path = E03 / "results" / f"{farm}_{turbine:02d}.csv.gz"
                sources.append(path)
                df = pd.read_csv(
                    path,
                    usecols=["utc_hour", "healthy_soft", "r_healthy_soft", "lag_wind"],
                    parse_dates=["utc_hour"],
                    index_col="utc_hour",
                ).loc["2020":"2022"]
                data = [df.r_healthy_soft.where(df.healthy_soft)]
                wind = [df.lag_wind]
                for year in YEARS:
                    features = later[year][turbine][0]
                    e = features.power_pu - predict_ridge_spline(features, model)
                    ix = hourly_index(2020, year).size
                    expected = archive[farm + "_losses"][i].ravel()[ix : ix + len(e)]
                    np.testing.assert_allclose(np.abs(e.to_numpy()), expected, rtol=0, atol=1e-10, equal_nan=True)
                    data.append(e.where(features.healthy_soft))
                    wind.append(features.lag_wind)
                full = pd.concat(data)
                grid = hourly_index(2020, 2025)
                check(full.index.equals(grid) and pd.concat(wind).index.equals(grid), "grid")
                x = full.to_numpy()
                lag = pd.concat(wind).to_numpy()
                for year in YEARS:
                    a = int(np.flatnonzero(grid.year == year)[0])
                    for p in range(12):
                        start = a + p * H
                        result, support = replay(x, lag, start, g, cuts)
                        ok = np.isfinite(x[start : start + H])
                        rows.append(
                            {
                                "farm": farm,
                                "year": year,
                                "turbine": turbine,
                                "period": p,
                                "times": result.tolist(),
                                "observed": int(ok.sum()),
                                "availability_bits": np.packbits(ok).tolist(),
                                "support": support,
                            }
                        )
    return rows, sources


def plot(stats):
    fig = Figure(figsize=(10.7, 4.9), layout="constrained")
    ax = fig.subplots(1, 2)
    for j, label, col in zip(
        ARM, ("Начало 2020", "Предыдущие 90 суток", "90 суток и ветер"), ("#bd6542", "#086e67", "#41537c"), strict=True
    ):
        subset = [r for r in stats if r["arm"] == j and r["method"] == "fit" and r["slot"] == "q005"]
        x = np.repeat(np.arange(4), 2) + (ARM.index(j) - 1) * 0.19
        ax[0].scatter(x, [r["R"] for r in subset], color=col, s=42, label=label)
        ax[1].scatter(x, [100 * core(r)["new"] / r["n"] for r in subset], color=col, s=42)
    for a in ax:
        a.spines[["top", "right"]].set_visible(False)
        a.set_xticks(range(4), ["Kelmarsh\n2023", "Kelmarsh\n2024", "Penmanshiel\n2023", "Penmanshiel\n2024"])
        a.set_xlim(-0.48, 3.48)
    ax[0].set_ylabel("Исходные заявки за 12 периодов")
    ax[0].set_ylim(bottom=-1)
    ax[1].set(ylim=(-2, 104), ylabel="Новые попадания, %")
    ax[1].axhline(80, ls="--", color="#505976")
    fig.legend(loc="outside lower center", frameon=False, ncol=3)
    fig.suptitle("Одинаковые пороги CUSUM  ·  масштаб ×1,5  ·  квота 0,005")
    fig.savefig(HERE / "report/transfer.png", dpi=140)


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    for name in ("run", "verify", "smoke"):
        group.add_argument("--" + name, action="store_true")
    args = parser.parse_args()
    smoke()
    if args.smoke:
        return
    status = RES / "status.json"
    if args.run:
        RES.mkdir(exist_ok=True)
        (HERE / "report").mkdir(exist_ok=True)
        status.write_bytes(encode({"state": "running"}))
    rows, sources = restore()
    stats = aggregate(rows)
    main_rows = [r for r in stats if r["arm"] == "recent" and r["method"] == "fit" and r["slot"] == "q005"]
    check(len(main_rows) == 8, "cases")
    payload = {
        RES / "observations.json": rows,
        RES / "summary.json": {"stats": stats, "passed": all(r["passes"] for r in main_rows)},
    }
    for path, v in payload.items():
        if args.run:
            path.write_bytes(encode(v))
        check(json.loads(path.read_bytes()) == v, "replay")
    if args.run:
        plot(stats)
    src = [
        HERE / "README.md",
        Path(__file__),
        OLD / "paths.py",
        OLD / "results/summary.json",
        E88,
        E26 / "archives.json",
        E26 / "source.py",
        E26 / "cumulative_export.py",
        E03 / "archives.json",
        E03 / "scada.py",
        E03 / "download.py",
        CODE / "fleetcal/scale_cusum.py",
        *sources,
    ]
    doc = {
        "state": "complete",
        "python": platform.python_version(),
        "versions": {k: version(k) for k in ("numpy", "matplotlib", "scipy", "pandas", "numba")},
        "sources": {p.relative_to(CODE).as_posix(): sha(p) for p in src},
        "artifacts": {p.name: sha(p) for p in [*payload, HERE / "report/transfer.png"]},
    }
    if args.run:
        status.write_bytes(encode(doc))
    check(json.loads(status.read_bytes()) == doc, "hashes")
    print("E197 verified" if args.verify else "E197 complete", payload[RES / "summary.json"]["passed"])


if __name__ == "__main__":
    main()
