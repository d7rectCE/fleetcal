"""Evaluate the frozen close rule on the E05G and E197 turbine histories."""

import argparse
import importlib.util
import json
import platform
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from importlib.metadata import version
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
RES = HERE / "results"
E197 = HERE.parent / "E197-scale-forward"
E198 = HERE.parent / "E198-scale-deadline"
sys.path.insert(0, str(CODE))
sys.dont_write_bytecode = True


def load_module(name, folder):
    spec = importlib.util.spec_from_file_location(name, folder / "reproduce.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


forward = load_module("forward197", E197)
dl = load_module("deadline198", E198)
from fleetcal.scale_close import CloseBank
from fleetcal.scale_cusum import ScaleCUSUM

H, N = dl.H, dl.N
check, encode, sha = dl.check, dl.encode, dl.sha
LEVEL = Fraction(1, 2000)


def read(path):
    return json.loads(path.read_bytes())


def load_year(args):
    g, year = args
    farm = forward.FARMS[g]
    spec = forward.load_manifest(forward.E26)[farm]
    old = forward.load_manifest(forward.E03)[farm]
    data = forward.load_forward_year(
        farm, spec["turbines"], year, old["rated_kw"], spec["files"][str(year)], reconstruct_export=True
    )
    return {
        (g, year, t): v[0][["power_pu", "healthy_soft", "lag_wind"]].assign(
            prediction=forward.predict_ridge_spline(v[0], forward.load_frozen_forecast(farm, t)[1])
        )
        for t, v in data.items()
    }


def checked_files():
    files = [HERE / "README.md", Path(__file__), CODE / "fleetcal/scale_close.py"]
    for folder in (E197, E198):
        status = folder / "results/status.json"
        m = read(status)
        check(m["state"] == "complete", "prerequisite")
        files.append(status)
        for key, digest in m["sources"].items():
            check(sha(CODE / key) == digest, key)
        for key, digest in m["artifacts"].items():
            path = folder / ("report" if key.endswith(".png") else "results") / key
            check(sha(path) == digest, key)
    return files


def late_data():
    rows = read(E197 / "results/observations.json")
    masks = {(r["farm"], r["turbine"], r["year"], r["period"]): r["availability_bits"] for r in rows}
    check(len(masks) == 264, "E197 count")
    years = forward.YEARS
    later = {}
    with ProcessPoolExecutor(max_workers=4) as pool:
        for chunk in pool.map(load_year, product(range(2), years)):
            later.update(chunk)
            print("restored", next(iter(chunk))[:2], flush=True)
    grid = forward.hourly_index(2020, 2025)
    with np.load(forward.E88, allow_pickle=False) as archive:
        for g, farm in enumerate(forward.FARMS):
            spec = forward.load_manifest(forward.E26)[farm]
            for i, t in enumerate(spec["turbines"]):
                df = pd.read_csv(
                    dl.ARCH / f"{farm}_{t:02d}.csv.gz",
                    usecols=["utc_hour", "healthy_soft", "r_healthy_soft", "lag_wind"],
                    parse_dates=["utc_hour"],
                    index_col="utc_hour",
                ).loc["2020":"2022"]
                data = [df.r_healthy_soft.where(df.healthy_soft)]
                wind = [df.lag_wind]
                for year in years:
                    features = later[g, year, t]
                    e = features.power_pu - features.prediction
                    ix = forward.hourly_index(2020, year).size
                    expected = archive[farm + "_losses"][i].ravel()[ix : ix + len(e)]
                    np.testing.assert_allclose(np.abs(e.to_numpy()), expected, rtol=0, atol=1e-10, equal_nan=True)
                    data.append(e.where(features.healthy_soft))
                    wind.append(features.lag_wind)
                check(pd.concat(data).index.equals(grid) and pd.concat(wind).index.equals(grid), "grid")
                x = pd.concat(data).to_numpy()
                lag = pd.concat(wind).to_numpy()
                for year in years:
                    start = int(np.flatnonzero(grid.year == year)[0])
                    for j in range(12):
                        pos = start + j * H
                        check(np.packbits(np.isfinite(x[pos : pos + H])).tolist() == masks[farm, t, year, j], "mask")
                        yield g, year, f"{farm}_{t:02d}.csv.gz", j, x, lag, pos


def early_data():
    for name, digest in read(dl.E05 / "scada-holdout.json")["files"].items():
        g = int(name.startswith("Penmanshiel"))
        path = dl.ARCH / name
        check(sha(path) == digest, name)
        df = pd.read_csv(path, usecols=["r_healthy_soft", "target_year", "healthy_soft"])
        x = df.r_healthy_soft.where(df.healthy_soft)
        z = np.r_[x[df.target_year == 2020].to_numpy()[:N], x[df.target_year == 2022].to_numpy()]
        for j in range(12):
            yield g, 2022, name, j, z, None, N + j * H


def setup():
    banks = {}
    audits = []
    for r in read(E198 / "results/summary.json"):
        seed = r["seed"]
        g = [c["name"] for c in dl.CASES[:2]].index(r["law"])
        risk = r["risk"]["close"]
        prefix = E198 / "results" / f"data-{seed}-{g}"

        def matrix(i, base=prefix):
            return np.load(str(base) + f"-{i}.npy", allow_pickle=False, mmap_mode="r")

        bank = CloseBank(matrix(0)[:, 2], horizon=H)
        threshold = bank.threshold(LEVEL)
        check(threshold == risk["cuts"][0], "threshold")
        alarms = int((matrix(1)[:, 2] > threshold).sum())
        check(alarms == risk["count"], "null")
        # E198 retained first crossing times on alternatives, not terminal scores.
        found = int((matrix(2)[:, 2, 2, 0] == H - 1).sum())
        target = next(p for p in r["power"] if p["method"] == "close" and p["s"] == 1.5 and p["tau"] == 72)
        check(dl.ALT[2].tolist() == [72, 1.5] and found == target["found"], "power")
        audits.append({"seed": seed, "g": g, "null": alarms, "found": found, "threshold": threshold})
        old = {(z["source"], z["period"]): z for z in r["archive"]}
        banks[g, seed] = bank, old, [r["risk"][k]["cuts"][0] for k in ("late", "plain")]
    return banks, audits


def replay(record, banks):
    g, year, name, j, x, lag, pos = record
    center = float(np.nanmedian(x[:N]))
    phi, alpha, beta = dl.settings(g)[:3]
    for arm in forward.ARM if year > 2022 else ("fixed2020",):
        fit = forward.normalize(x, lag, pos, arm)
        check(fit is not None, "reference")
        ref, loc, scale = fit
        det = ScaleCUSUM.fit(ref, phi=phi, alpha=alpha, beta=beta)
        a = x[pos : pos + H]
        b = a.copy()
        b[72:] = center + 1.5 * (b[72:] - center)
        paths = [det.path((z - loc) / scale) for z in (a, b)]
        for seed in dl.SEEDS:
            bank, old, cuts = banks[g, seed]
            details = {}
            for key, score in zip(("original", "injected"), paths, strict=True):
                decision = bank.evaluate(score, level=LEVEL)
                state = score[np.isfinite(score)]
                last = state[-1] if state.size else -np.inf
                check(bool(decision.tick) == (last > bank.threshold(LEVEL)) == (decision.tail <= LEVEL), "close")
                check(decision.p_value is None, "empirical")
                if year == 2022:
                    hits = [
                        np.flatnonzero(v > c)
                        for v, c in zip((score - dl.SLOPE * np.arange(H - 1, -1, -1), score), cuts, strict=True)
                    ]
                    check([int(t[0]) if len(t) else H for t in hits] == old[name, j + 1][key], "E198 timings")
                details[key] = {"tail": str(decision.tail), "terminal": decision.terminal, "alarm": bool(decision.tick)}
            yield dict(farm=forward.FARMS[g], year=year, source=name, period=j + 1, seed=seed, arm=arm, **details)


def aggregate(rows):
    stats = []
    for arm, seed, farm, year in product(forward.ARM, dl.SEEDS, forward.FARMS, (2022, 2023, 2024)):
        if year == 2022 and arm != "fixed2020":
            continue
        r = [v for v in rows if (v["arm"], v["seed"], v["farm"], v["year"]) == (arm, seed, farm, year)]
        n = len(r)
        check(
            n
            == len({(v["source"], v["period"]) for v in r})
            == (72 if farm == "Kelmarsh" else (120 if year == 2022 else 60)),
            "coverage",
        )
        alarms = sum(v["original"]["alarm"] for v in r)
        new = sum(v["injected"]["alarm"] and not v["original"]["alarm"] for v in r)
        stats.append(
            {
                "arm": arm,
                "seed": seed,
                "farm": farm,
                "year": year,
                "R": alarms,
                "n": n,
                "new": new,
                "passes": alarms == 0 and 5 * new >= 4 * n,
            }
        )
    return stats


def plot(stats):
    fig = Figure(figsize=(10.5, 4.7), layout="constrained")
    ax = fig.subplots(1, 2)
    for i, seed in enumerate(dl.SEEDS):
        data = [r for r in stats if r["arm"] == "fixed2020" and r["seed"] == seed]
        x = np.arange(6) + (i - 0.5) * 0.34
        color = ("#226867", "#cd7143")[i]
        ax[0].bar(x, [r["R"] for r in data], 0.33, color=color, label=f"Банк {seed}")
        ax[1].bar(x, [100 * r["new"] / r["n"] for r in data], 0.33, color=color)
    for a in ax:
        a.spines[["top", "right"]].set_visible(False)
        a.set_xticks(np.arange(6), [r["farm"][0] + "\n" + str(r["year"]) for r in data])
    ax[0].set_ylabel("Исходные заявки за 12 периодов")
    ax[1].set(ylim=(0, 102), ylabel="Новые обнаружения, %")
    ax[1].axhline(80, ls="--", color="#505976")
    fig.suptitle("Решение на 720-м часу  ·  K — Kelmarsh, P — Penmanshiel  ·  опора 2020")
    fig.legend(loc="outside lower center", frameon=False, ncol=2)
    fig.savefig(HERE / "report/close.png", dpi=140)


def smoke():
    bank = CloseBank([0.0] * 3998 + [2.0], horizon=3, exchangeable=True)
    for path, tick, tail in [
        ([5, 2, np.nan], None, Fraction(2, 2800)),
        ([1, 3, np.nan], 3, Fraction(1, 2800)),
        ([np.nan] * 3, None, Fraction(1)),
    ]:
        outcome = bank.evaluate(path, level=LEVEL)
        check(outcome.tick == tick and outcome.p_value == tail, "smoke")
    print("E199 smoke OK", flush=True)


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    for arg in ("smoke", "run", "verify"):
        group.add_argument("--" + arg, action="store_true")
    args = parser.parse_args()
    smoke()
    if args.smoke:
        return
    files = checked_files()
    banks, audit = setup()
    status = RES / "status.json"
    manifest = {
        "sources": {p.relative_to(CODE).as_posix(): sha(p) for p in files},
        "versions": {k: version(k) for k in ("numpy", "matplotlib", "scipy", "pandas", "numba")},
        "python": platform.python_version(),
    }
    if args.run:
        RES.mkdir(exist_ok=True)
        (HERE / "report").mkdir(exist_ok=True)
        if status.exists():
            check(read(status)["sources"] == manifest["sources"], "sources")
        status.write_bytes(encode({**manifest, "state": "running"}))
    rows = []
    artifacts = []
    for stream, key in ((early_data(), "2022"), (late_data(), "2023-2024")):
        subset = [info for record in stream for info in replay(record, banks)]
        path = RES / f"replay-{key}.json"
        if args.run:
            path.write_bytes(encode(subset))
        check(read(path) == subset, "replay")
        rows.extend(subset)
        artifacts.append(path)
        print(key, len(subset), "records checked", flush=True)
    stats = aggregate(rows)
    summary = RES / "summary.json"
    result = {
        "stats": stats,
        "passed": all(r["passes"] for r in stats if r["arm"] == "fixed2020"),
        "simulation_audit": audit,
    }
    if args.run:
        summary.write_bytes(encode(result))
        plot(stats)
    check(read(summary) == result, "summary")
    manifest.update(
        state="complete", artifacts={p.name: sha(p) for p in [*artifacts, summary, HERE / "report/close.png"]}
    )
    if args.run:
        status.write_bytes(encode(manifest))
    check(read(status) == manifest, "manifest")
    print("E199 verified" if args.verify else "E199 complete", result["passed"])


if __name__ == "__main__":
    main()
