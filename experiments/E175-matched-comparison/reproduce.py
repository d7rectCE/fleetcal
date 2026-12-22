"""E175. Ex ante size matching by one independent continuous tie key per path."""

import argparse
import csv
import hashlib
import io
import itertools
import json
import math
import platform
import time
from pathlib import Path

import checks
import engine
import matplotlib
import numba as nb
import numpy as np
import river
from scipy.stats import beta

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
RAW = HERE / "results"
REPORT = HERE / "report"
SEEDS = (175014, 175915)
T = 720
START = 144
BANKS = 2000
SIZE = 1999
BLOCK = 20
N_ALTS = 64
N_TEST = 500_000
RULES = ("ph_peak", "mean64", "cusum", "rank40", "rank25", "free40", "free25")
CASES = ("moderate", "strong", "pulse")
DEADLINES = (24, 192, 576)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, data):
    if path.exists():
        if path.read_bytes() != data:
            raise RuntimeError(f"Different content on replay: {path}")
    else:
        tmp = path.with_suffix(".writing")
        tmp.write_bytes(data)
        tmp.replace(path)


def packed(**values):
    buf = io.BytesIO()
    np.savez_compressed(buf, **values)
    return buf.getvalue()


def table(name, rows):
    buf = io.StringIO(newline="")
    out = csv.DictWriter(buf, fieldnames=rows[0].keys(), lineterminator="\n")
    out.writeheader()
    out.writerows(rows)
    save(REPORT / name, buf.getvalue().encode())


def simulate(rng, n, p):
    return (rng.random((n, T)) < p).astype(np.uint8)


def trial(bits, rng, limits):
    u = rng.random(len(bits))
    assert not np.any(u[:, None] == limits[:, :, 1])
    result = engine.first(bits, u, limits)
    assert result.shape == (len(bits), len(RULES)) and 0 <= result.min() <= result.max() <= T
    return result


def group(seed, b, n=BLOCK):
    rng = np.random.default_rng([seed, b, 0])
    x = simulate(rng, n * SIZE, 0.15).reshape(n, SIZE, T)
    keys = rng.random((n, SIZE))
    assert np.all(np.diff(np.sort(keys, axis=1), axis=1) > 0)
    thresholds = engine.batch_banks(x, keys)
    assert thresholds.shape == (n, 5, 2)
    assert not np.isnan(thresholds).any() and not np.isposinf(thresholds).any()
    assert np.all((thresholds[:, :, 1] >= 0) & (thresholds[:, :, 1] < 1))
    limits = np.repeat(thresholds, N_ALTS, axis=0)
    arms = []
    for i, case in enumerate(CASES):
        rng = np.random.default_rng([seed, b, 1 + i])
        p = np.full(T, 0.15)
        p[START : START + 24 if case == "pulse" else T] = 0.25 if case == "moderate" else 0.45
        y = simulate(rng, n * N_ALTS, p)
        arms.append(trial(y, rng, limits).reshape(n, N_ALTS, len(RULES)))
    return thresholds, np.stack(arms, axis=1)


def audit(seed, thresholds):
    out = []
    for i in range(N_TEST // 10000):
        rng = np.random.default_rng([seed, i, 4])
        ids = rng.integers(len(thresholds), size=10000)
        bits = simulate(rng, len(ids), 0.15)
        out.append(trial(bits, rng, thresholds[ids]))
    return np.concatenate(out)


def intervals(seed, times, thresholds):
    n = len(times)
    assert n == N_TEST
    out = []
    for i, name in enumerate(RULES):
        count = int((times[:, i] > 0).sum())
        out.append(
            {
                "seed": seed,
                "rule": name,
                "empty_banks": int(np.isneginf(thresholds[:, i, 0]).sum()) if i < 5 else None,
                "n": n,
                "false": count,
                "risk": count / n,
                "lo": beta.ppf(0.025, count, n - count + 1) if count else 0,
                "hi": beta.isf(0.025, count + 1, n - count) if count < n else 1,
            }
        )
    return out


def describe(seed, paths):
    assert paths.shape == (BANKS, len(CASES), N_ALTS, len(RULES))
    rows = []
    for i, case in enumerate(CASES):
        for j, name in enumerate(RULES):
            times = paths[:, i, :, j]
            delay = times - START
            row = {
                "seed": seed,
                "case": case,
                "rule": name,
                "n": times.size,
                "early": int(((times > 0) & (times <= START)).sum()),
                "miss": int((times == 0).sum()),
            }
            for h in DEADLINES:
                timely = (delay >= 1) & (delay <= h)
                row[f"count{h}"] = int(timely.sum())
                row[f"rate{h}"] = timely.mean()
                row[f"wait{h}"] = np.where(timely, delay, h).mean()
            assert row["count576"] + row["miss"] + row["early"] == times.size
            rows.append(row)
    tests = []
    on = (paths[:, 0, :, :5] > START).mean(axis=1)
    for i, j in itertools.combinations(range(5), 2):
        delta = on[:, i] - on[:, j]
        assert len(delta) == BANKS and np.max(np.abs(delta)) <= 1
        L = math.log(80 / 0.05)
        variance = delta.var(ddof=1)
        radius = math.sqrt(2 * variance * L / BANKS) + 14 * L / (3 * (BANKS - 1))
        lo, hi = max(-1, delta.mean() - radius), min(1, delta.mean() + radius)
        tests.append(
            {
                "seed": seed,
                "left": RULES[i],
                "right": RULES[j],
                "delta": delta.mean(),
                "variance": variance,
                "radius": radius,
                "lo": lo,
                "hi": hi,
                "higher": RULES[i] if lo > 0 else RULES[j] if hi < 0 else "open",
            }
        )
    return rows, tests


def chart(rows):
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 5.1), sharey=True)
    labels = (
        "PH, балл при флаге",
        "Среднее за 64",
        "CUSUM 25% против 15%",
        "PH + r = 0,40",
        "PH + r = 0,25",
        "Без банка, r = 0,40",
        "Без банка, r = 0,25",
    )
    for ax, h in zip(axes, (192, 576), strict=True):
        values = [
            100 * np.mean([row[f"rate{h}"] for row in rows if row["rule"] == name and row["case"] == "moderate"])
            for name in RULES
        ]
        colors = ["#597189", "#597189", "#597189", "#137b79", "#137b79", "#b46a26", "#b46a26"]
        bars = ax.barh(range(7), values, height=0.62, color=colors)
        ax.bar_label(bars, labels=[f"{v:.1f}%" for v in values], padding=4, fontsize=9)
        ax.axhline(4.5, ls="--", color="#8c9cab", lw=1)
        ax.set(yticks=range(7), yticklabels=labels, xlim=(0, 119), xticks=[0, 25, 50, 75, 100], ylim=(6.55, -0.55))
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(length=0)
        ax.set_title(f"За {h} наблюдений", weight="bold", loc="left")
    fig.suptitle("Риск вырос с 15% до 25%   /   первая заявка в срок", weight="bold", fontsize=15)
    fig.text(
        0.5,
        0.04,
        "Выше пунктира — одинаковый риск 0,0005 за 720 шагов в среднем по банкам. Ниже — только верхняя граница.",
        ha="center",
        fontsize=10,
    )
    fig.subplots_adjust(left=0.215, right=0.98, bottom=0.15, top=0.81, wspace=0.10)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=145)
    plt.close(fig)
    save(REPORT / "matched.png", buf.getvalue())


def run():
    arg = argparse.ArgumentParser()
    modes = arg.add_mutually_exclusive_group()
    for flag in ("smoke", "verify", "replay"):
        modes.add_argument("--" + flag, action="store_true")
    args = arg.parse_args()
    if not __debug__:
        raise RuntimeError("Enable assertions for scientific replay")
    nb.set_num_threads(min(14, nb.config.NUMBA_NUM_THREADS))
    start = time.monotonic()
    if not args.replay:
        checks.smoke()
        thresholds, arms = group(900001, 0, 3)
        assert arms.shape == (3, 3, N_ALTS, 7)
        assert np.isfinite(thresholds).all()
        print("Smoke checks passed", flush=True)
    if args.smoke:
        return
    RAW.mkdir(exist_ok=True)
    REPORT.mkdir(exist_ok=True)
    state = RAW / "status.json"
    if args.replay and not state.exists():
        raise ValueError("No complete E175 results")
    if state.exists():
        old = json.loads(state.read_bytes())
        for name, value in old["artifacts"].items():
            if sha(HERE / name) != value:
                raise ValueError(name)
    settings = {
        "inputs": {p.name: sha(p) for p in sorted(HERE.glob("*.py"))},
        "versions": [platform.python_version(), np.__version__, nb.__version__, river.__version__],
        "seeds": SEEDS,
        "rules": RULES,
        "cases": CASES,
        "banks": BANKS,
        "size": SIZE,
        "n_test": N_TEST,
        "block": BLOCK,
        "n_alts": N_ALTS,
        "start_before": START,
        "length": T,
    }
    save(RAW / "settings.json", json.dumps(settings, indent=2).encode())
    rows, tests, audits = [], [], []
    for seed in SEEDS:
        limits, alternatives = [], []
        for b in range(BANKS // BLOCK):
            path = RAW / f"{seed}-{b:03}.npz"
            if args.verify or not path.exists():
                thresholds, arms = group(seed, b)
                save(path, packed(thresholds=thresholds, arms=arms))
            with np.load(path, allow_pickle=False) as data:
                limits.append(data["thresholds"])
                alternatives.append(data["arms"])
            if (b + 1) % 25 == 0:
                print(seed, b + 1, round(time.monotonic() - start, 1), flush=True)
        thresholds = np.concatenate(limits)
        zero = RAW / f"{seed}-null.npz"
        if args.verify or not zero.exists():
            save(zero, packed(first=audit(seed, thresholds)))
        with np.load(zero, allow_pickle=False) as data:
            audits.extend(intervals(seed, data["first"], thresholds))
        main, criteria = describe(seed, np.concatenate(alternatives))
        rows.extend(main)
        tests.extend(criteria)
    assert len(tests) == 20 and len(rows) == 42 and len(audits) == 14
    table("primary.csv", tests)
    table("summary.csv", rows)
    table("null.csv", audits)
    chart(rows)
    files = [RAW / "settings.json", *sorted(RAW.glob("*.npz")), *sorted(REPORT.glob("*.csv")), REPORT / "matched.png"]
    hashes = {p.relative_to(HERE).as_posix(): sha(p) for p in files}
    save(state, json.dumps({"state": "complete", "artifacts": hashes}, indent=2).encode())
    print("verified", len(files), round(time.monotonic() - start, 1))


if __name__ == "__main__":
    run()
