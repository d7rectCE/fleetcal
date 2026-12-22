"""Calibrate a time-dependent boundary for a fixed CUSUM score."""

import argparse
import hashlib
import json
import math
import platform
import sys
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from scipy.stats import beta, binom

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "E196-scale-cusum"
ROOT = HERE.parents[1]
RES = HERE / "results"
sys.path.insert(0, str(OLD))
sys.dont_write_bytecode = True
from paths import ARCH, CASES, DESIGN, E04, E05, H, N, mask_bank, sample, settings

from fleetcal.scale_cusum import ScaleCUSUM, _components, _contribution, _estimate

SIZES = (400000, 800000, 20000)
SEEDS = (198014, 198114)
BATCH = 500
AMPS = (1.25, 1.4, 1.5, 1.55, 1.6, 1.75, 2.0)
ALT = np.array([(72, d) for d in AMPS] + [(i, 1.5) for i in [0, 360, 552]])
RULES = ("late", "plain", "close", "sum")
LEVEL = 0.0005
SLOPE = 0.02


def check(ok, why):
    if not ok:
        raise AssertionError(why)


def sha(path):
    b = path.read_bytes()
    if path.suffix in (".md", ".json", ".py"):
        b = b.replace(b"\r\n", b"\n")
    if path.name == "README.md":
        b = b.split("\n## Результат".encode())[0].rstrip()
    return hashlib.sha256(b).hexdigest()


def encode(v):
    return (json.dumps(v, ensure_ascii=False, allow_nan=False, sort_keys=True) + "\n").encode()


@nb.njit
def trace(y, mu, v, params):
    c = _components(y, mu, params[0], params[1], params[2])
    s = total = 0.0
    out = np.full((4, H), -np.inf)
    any_observed = False
    for i in range(H):
        e, a, d = c[i]
        if np.isnan(e):
            continue
        any_observed = True
        value = _contribution(e, a, d, v, 1.5)
        s = max(0.0, s + value)
        total += value
        offset = SLOPE * (H - i - 1)
        out[0, i] = s - offset
        out[1, i] = s
        out[3, i] = total - offset
    if any_observed:
        out[2, H - 1] = s
    return out


@nb.njit(nogil=True)
def blocks(z, mask, params):
    out = np.empty((len(z), 4))
    for j in range(len(z)):
        x = np.where(mask[j], z[j], np.nan)
        mu, v, _ = _estimate(x[:N], params[0], params[1], params[2])
        paths = trace(x[N:], mu, v, params)
        for k in range(4):
            out[j, k] = paths[k].max()
    return out


@nb.njit
def first(row, limits, tau):
    t = np.full(5, H, dtype=np.int16)
    operating, low, high = limits
    for i, m in enumerate(row):
        if t[0] == H and m > operating:
            t[0] = i
        if t[1] == H and m >= low:
            t[1] = i
        if t[2] == H and m > high:
            t[2] = i
        if i >= tau:
            if t[3] == H and m >= low:
                t[3] = i
            if t[4] == H and m > high:
                t[4] = i
    return t


@nb.njit(nogil=True)
def interventions(z, mask, params, limits):
    out = np.empty((len(z), len(ALT), 4, 5), np.int16)
    for j in range(len(z)):
        x = np.where(mask[j], z[j], np.nan)
        mu, v, _ = _estimate(x[:N], params[0], params[1], params[2])
        for pos, setting in enumerate(ALT):
            tau = int(setting[0])
            y = x[N:].copy()
            y[tau:] = params[3] + setting[1] * (y[tau:] - params[3])
            paths = trace(y, mu, v, params)
            for k in range(4):
                out[j, pos, k] = first(paths[k], limits[k], tau)
    return out


def boundaries(train):
    n = len(train)
    operating = (7 * (n + 1)) // 20000
    tail = 0.01 / (2 * 16)
    lower = int(binom.isf(tail, n, LEVEL)) + 1
    upper = int(binom.ppf(tail, n, LEVEL))
    check(binom.cdf(upper - 1, n, LEVEL) <= tail and binom.sf(lower - 1, n, LEVEL) <= tail, "quantiles")
    ordered = np.sort(train, axis=0)
    return ordered[[-operating, -lower, -upper]].T.copy(), [operating, lower, upper]


def smoke():
    for g in (0, 1, 2):
        params = settings(g)
        z, mask = sample(198013, g, 0, 0, mask_bank(g), 3)
        mx = blocks(z, mask, params)
        cut = np.tile(mx[0, :, None], (1, 3))
        out = interventions(z, mask, params, cut)
        for j in range(len(z)):
            x = np.where(mask[j], z[j], np.nan)
            det = ScaleCUSUM.fit(x[:N], phi=params[0], alpha=params[1], beta=params[2])
            for i, (before, factor) in enumerate(ALT):
                a = int(before)
                y = x[N:].copy()
                y[a:] = params[3] + factor * (y[a:] - params[3])
                path = det.path(y)
                # Independent running sum from log densities without reflection.
                c = _components(y, det.center, *params[:3])
                v0 = c[:, 1] + c[:, 2] * det.variance
                v1 = c[:, 1] + c[:, 2] * det.variance * 2.25
                inc = 0.5 * np.log(v0 / v1) + 2.5 * (np.log1p(c[:, 0] / (2 * v0)) - np.log1p(c[:, 0] / (2 * v1)))
                total = np.nancumsum(inc)
                total[np.isnan(inc)] = np.nan
                close = np.full(H, np.nan)
                close[-1] = path[np.isfinite(path)][-1]
                waits = (H - 1 - np.arange(H)) * SLOPE
                ref = np.stack([path - waits, path, close, total - waits])
                compare = trace(y, det.center, det.variance, params)
                np.testing.assert_allclose(np.where(np.isnan(ref), -np.inf, ref), compare, rtol=0, atol=1e-10)
                for k, row in enumerate(compare):
                    for op in range(5):
                        passed = row >= cut[k, 0] if op in (1, 3) else row > cut[k, 0]
                        if op >= 3:
                            passed[:a] = False
                        check(int(out[j, i, k, op]) == (int(passed.argmax()) if passed.any() else H), "first")
    print("E198 smoke OK", flush=True)


def series(seed, g, role, cut=None):
    n = SIZES[role]
    bank = mask_bank(g)
    params = settings(g)

    def task(i):
        z, mask = sample(seed, g, role, i, bank)
        return blocks(z, mask, params) if role < 2 else interventions(z, mask, params, cut)

    with ThreadPoolExecutor(max_workers=10) as pool:
        out = np.concatenate(list(pool.map(task, range(n // BATCH))))
    check(len(out) == n and np.isfinite(out).all(), "count")
    return out


def bounds(k, n, tail=0.05 / (2 * 176)):
    return [
        float(beta.ppf(tail, k, n - k + 1)) if k else 0.0,
        float(beta.ppf(1 - tail, k + 1, n - k)) if k < n else 1.0,
    ]


def summarize(seed, g, cut, orders, mx, obs):
    data = {"seed": seed, "law": CASES[g]["name"], "orders": orders, "risk": {}, "power": []}
    n = len(obs)
    tail = 0.02 / (2 * 160)
    radius = math.sqrt(math.log(1 / tail) / (2 * n))
    for k, key in enumerate(RULES):
        count = int((mx[:, k] > cut[k, 0]).sum())
        data["risk"][key] = {"n": len(mx), "count": count, "ci": bounds(count, len(mx)), "cuts": cut[k].tolist()}
        for i, (before, amp) in enumerate(ALT):
            a = int(before)
            size = H - a
            t, low, high, afterlow, afterhigh = obs[:, i, k].T
            sure = (low >= a) & (afterhigh < H)
            maybe = (high >= a) & (afterlow < H)
            d1 = np.where(maybe, afterlow - a + 1, size)
            d2 = np.where(sure, afterhigh - a + 1, size)
            check(np.all(~sure | maybe) and np.all(d1 <= d2), "bracket")
            hits = (t >= a) & (t < H)
            delays = t[hits] - a + 1
            r = int(hits.sum())
            data["power"].append(
                {
                    "method": key,
                    "tau": a,
                    "s": amp,
                    "n": n,
                    "found": r,
                    "early": int((t < a).sum()),
                    "ci": bounds(r, n),
                    "penalty": float(np.where(hits, t - a + 1, size).mean()),
                    "median": float(np.median(delays)) if r else None,
                    "times": {str(d): int((delays <= d).sum()) for d in (168, 360, 504) if d <= size},
                    "matched": [bounds(int(sure.sum()), n, tail)[0], bounds(int(maybe.sum()), n, tail)[1]],
                    "matched_delay": [
                        max(1.0, float(d1.mean() - radius * size)),
                        min(float(size), float(d2.mean() + radius * size)),
                    ],
                }
            )
    return data


def archive(g, cut):
    files = json.loads((E05 / "scada-holdout.json").read_bytes())["files"]
    logs = []
    for name, digest in files.items():
        if int(name.startswith("Penmanshiel")) != g:
            continue
        path = ARCH / name
        check(sha(path) == digest, "E05G")
        df = pd.read_csv(path, usecols=["r_healthy_soft", "target_year", "healthy_soft"])
        x = df.r_healthy_soft.where(df.healthy_soft)
        ref = x[df.target_year == 2020].to_numpy()[:N]
        mu, v, _ = _estimate(ref, *settings(g)[:3])
        center = np.nanmedian(ref)
        future = x[df.target_year == 2022].to_numpy()
        for j in range(12):
            times = []
            for mult in (1.0, 1.5):
                y = future[j * H : (j + 1) * H].copy()
                if mult != 1:
                    y[72:] = center + mult * (y[72:] - center)
                paths = trace(y, mu, v, settings(g))
                times.append([int(first(paths[k], cut[k], 72)[0]) for k in range(2)])
            logs.append({"source": name, "period": j + 1, "original": times[0], "injected": times[1]})
    check(len(logs) == (120 if g else 72), "farm")
    return logs


def plot(data):
    fig = Figure(figsize=(10.8, 4.9), layout="constrained")
    axes = fig.subplots(1, 2, sharey=True)
    for g, ax in enumerate(axes):
        for k, title, color in zip(
            ("late", "plain", "close", "sum"),
            ("С наклоном", "Постоянный", "На закрытии", "Без отражения"),
            ("#06766d", "#cd662a", "#3e5b9c", "#9a7298"),
            strict=True,
        ):
            rows = [r for r in data if r["law"] == CASES[g]["name"]]
            lines = np.array(
                [
                    [
                        next(
                            w["found"] / w["n"]
                            for w in r["power"]
                            if w["method"] == k and w["tau"] == 72 and w["s"] == s
                        )
                        for s in AMPS
                    ]
                    for r in rows
                ]
            )
            ax.plot(AMPS, 100 * lines.mean(axis=0), "o-", label=title, color=color, ms=4)
        ax.axhline(80, ls="--", color="#666784")
        ax.set(ylim=(0, 103), title=CASES[g]["name"], xlabel="Множитель масштаба")
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Обнаружено к закрытию, %")
    axes[1].legend(frameon=False, loc="lower right")
    fig.suptitle("Один входной балл  ·  72 часа до скачка  ·  квота 0,0005")
    fig.savefig(HERE / "report/power.png", dpi=140)


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    for n in ("smoke", "verify", "run"):
        group.add_argument("--" + n, action="store_true")
    args = parser.parse_args()
    smoke()
    if args.smoke:
        return
    files = [
        Path(__file__),
        HERE / "README.md",
        OLD / "paths.py",
        ROOT / "fleetcal/scale_cusum.py",
        DESIGN,
        E05 / "scada-holdout.json",
        *[E04 / c["mask_bank"] for c in CASES[:2]],
    ]
    manifest = {
        "sources": {p.resolve().relative_to(ROOT).as_posix(): sha(p) for p in files},
        "python": platform.python_version(),
        "versions": {k: version(k) for k in ("numpy", "matplotlib", "scipy", "pandas", "numba")},
    }
    status = RES / "status.json"
    if args.run:
        RES.mkdir(exist_ok=True)
        (HERE / "report").mkdir(exist_ok=True)
        if status.exists():
            check(json.loads(status.read_bytes())["sources"] == manifest["sources"], "source mix")
        status.write_bytes(encode({**manifest, "state": "running", "completed": 0}))
    data = []
    artifacts = []
    for seed in SEEDS:
        for g in range(2):
            cut = None
            results = []
            for role in range(3):
                x = series(seed, g, role, cut)
                if role == 0:
                    cut, orders = boundaries(x)
                else:
                    results.append(x)
                path = RES / f"data-{seed}-{g}-{role}.npy"
                if args.run:
                    np.save(path, x, allow_pickle=False)
                check(np.array_equal(x, np.load(path, allow_pickle=False)), "array")
                artifacts.append(path)
                if args.run:
                    status.write_bytes(encode({**manifest, "state": "running", "completed": len(artifacts)}))
                print(seed, g, role, len(x), flush=True)
            out = summarize(seed, g, cut, orders, *results)
            out["archive"] = archive(g, cut)
            data.append(out)
            print(
                "primary",
                [(k, v["count"]) for k, v in out["risk"].items()],
                [(v["method"], v["found"]) for v in out["power"] if v["s"] == 1.5 and v["tau"] == 72],
                flush=True,
            )
    summary = RES / "summary.json"
    if args.run:
        summary.write_bytes(encode(data))
        plot(data)
    check(json.loads(summary.read_bytes()) == data, "summary")
    manifest.update(
        state="complete", artifacts={p.name: sha(p) for p in [*artifacts, summary, HERE / "report/power.png"]}
    )
    if args.run:
        status.write_bytes(encode(manifest))
    check(json.loads(status.read_bytes()) == manifest, "hash")
    print("E198 verified" if args.verify else "E198 complete")


if __name__ == "__main__":
    main()
