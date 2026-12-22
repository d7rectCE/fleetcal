"""Reproduce the two paired cohorts of E174 and verify the stored summaries."""

import argparse
import csv
import hashlib
import io
import json
import math
import platform
import time

import matplotlib
import numba as nb
import numpy as np
import river
import validate as v
from scipy.stats import beta

matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAW = v.HERE / "results"
REPORT = v.HERE / "report"
FAMILY = 32


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encode(value):
    return (json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2, sort_keys=True) + "\n").encode()


def save(path, data):
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"Different content on replay: {path.name}")
    else:
        temp = path.with_suffix(".tmp.npz")
        temp.write_bytes(data)
        temp.replace(path)


def table(name, rows):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    save(REPORT / name, stream.getvalue().encode())


def criterion(info, key, x):
    assert np.all((0 <= x) & (x <= 1))
    radius = math.sqrt(math.log(2 * FAMILY / 0.05) / (2 * len(x)))
    lo, hi = max(0, x.mean() - radius), min(1, x.mean() + radius)
    passed, failed = (hi <= 0.05, lo > 0.05) if key == "peak" else (lo >= 0.8, hi < 0.8)
    role = "reserve" if key == "late576" and info["case"] == "strong" else "primary"
    return dict(
        info,
        role=role,
        metric=key,
        estimate=x.mean(),
        lo=lo,
        hi=hi,
        result="pass" if passed else "fail" if failed else "open",
    )


def summarize(values, seed, k, case):
    assert values.shape == (v.e.N, 2, len(v.FIELDS)) and np.isfinite(values).all()
    rows, tests = [], []
    for j, length in enumerate(v.LENGTHS):
        x = dict(zip(v.FIELDS, values[:, j].T, strict=True))
        target = int(x["target"][0])
        assert np.all(x["target"] == target) and np.all(x["fdp"] <= x["peak"])
        np.testing.assert_array_equal(x["r"], x["v"] - x["bad_outside"] + x["h640"] + x["duplicates"] + x["outside"])
        for d in (192, 576):
            for prefix, key in (("", "h"), ("third_", "late")):
                total = x[f"{key}{d}"]
                old = x[f"{prefix}old{d}"]
                fresh = x[f"{prefix}fresh{d}"]
                assert np.all((total - old <= fresh) & (fresh <= total) & (old <= total))
        if length == 128:
            assert np.all(x["third_fresh192"] <= x["third_raw64"])
        info = {"seed": seed, "k": k, "case": case, "min_length": length, "n": len(values)}
        if length == 128:
            tests.append(criterion(info, "peak", x["peak"]))
            if target:
                tests.append(criterion(info, "late576", x["late576"] / (target / 3)))
                if case == "strong":
                    tests.append(criterion(info, "late192", x["late192"] / (target / 3)))
        row = dict(info, targets=target)
        for key in ("r", "v", "fdp", "peak", "outside", "unaffected", "duplicates", "raw", "mean"):
            row[key] = x[key].mean()
        row["cp_lo"] = row["cp_hi"] = None
        if not target:
            np.testing.assert_array_equal(x["v"], x["r"])
            np.testing.assert_array_equal(x["peak"], x["r"] > 0)
            a = int(x["peak"].sum())
            n = len(values)
            row["cp_lo"] = beta.ppf(0.025, a, n - a + 1) if a else 0
            row["cp_hi"] = beta.isf(0.025, a + 1, n - a) if a < n else 1
        for key in (
            "duplicates",
            "h24",
            "h192",
            "h576",
            "h640",
            "raw576",
            "mean576",
            "old192",
            "old576",
            "fresh192",
            "fresh576",
            "wait192",
            "wait576",
        ):
            row["per_target" if key == "duplicates" else key] = x[key].mean() / target if target else None
        for key in (
            "one576",
            "two576",
            "late192",
            "late576",
            "third_old192",
            "third_old576",
            "third_fresh192",
            "third_fresh576",
            "third_raw64",
            "third_wait192",
            "third_wait576",
        ):
            row[key] = x[key].mean() / (target / 3) if target else None
        rows.append(row)
    return rows, tests


def plot(rows):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.7))
    groups = [(case, k) for case in v.e.CASES[1:] for k in v.e.SIZES]
    for j, length in enumerate(v.LENGTHS):
        ix = np.arange(len(groups)) + (j - 0.5) * 0.37
        for ax, d in zip(axes, (192, 576), strict=True):
            y = [
                np.mean([r[f"late{d}"] for r in rows if (r["case"], r["k"], r["min_length"]) == (case, k, length)])
                for case, k in groups
            ]
            ax.barh(ix, y, height=0.32, label=f"Минимум {length}", color=("#617690", "#097966")[j])
            for pos, level in zip(ix, y, strict=True):
                ax.text(level + 0.015, pos, f"{100 * level:.1f}%", va="center", fontsize=9)
    for ax, d in zip(axes, (192, 576), strict=True):
        ax.set_xlim(0, 1.23)
        ax.invert_yaxis()
        ax.spines[:].set_visible(False)
        ax.set_xticks([0, 0.4, 0.8, 1], ["0%", "40%", "80%", "100%"])
        ax.grid(axis="x", alpha=0.12)
        ax.tick_params(length=0)
        ax.axvline(0.8, color="#bd712c", ls="--", lw=1.2)
        ax.set_title(f"За {d} наблюдения" if d == 192 else f"За {d} наблюдений")
    axes[0].set_yticks(range(6), [f"{case} · {k}" for case, k in groups])
    axes[1].set_yticks([])
    fig.suptitle("Верные обнаружения в третьем эпизоде", weight="bold", fontsize=14)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False)
    fig.subplots_adjust(left=0.14, bottom=0.18, right=0.985, wspace=0.10, top=0.81)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=160)
    plt.close(fig)
    save(REPORT / "deadlines.png", buf.getvalue())


def trial(seed, k, index, args):
    case = v.e.CASES[index]
    path = RAW / f"{seed}-{k}-{case}.npz"
    if args.replay and not path.exists():
        raise FileNotFoundError(path)
    ref = None if args.replay else v.check(seed, k, index)
    if args.verify or not path.exists():
        parts = [v.many(v.e.noise(seed, k, index, b, v.BLOCK), index) for b in range(v.e.N // v.BLOCK)]
        buf = io.BytesIO()
        np.savez_compressed(buf, values=np.concatenate(parts))
        save(path, buf.getvalue())
    with np.load(path, allow_pickle=False) as archive:
        values = archive["values"]
    if ref is not None:
        np.testing.assert_array_equal(ref, values[0])
    return summarize(values, seed, k, case), int(values[0, :, 0].sum())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    for name in ("smoke", "replay", "verify"):
        group.add_argument(f"--{name}", action="store_true")
    args = parser.parse_args()
    nb.set_num_threads(min(6, nb.config.NUMBA_NUM_THREADS))
    start = time.monotonic()
    if not args.replay:
        v.smoke()
    if args.smoke:
        return
    RAW.mkdir(exist_ok=True)
    REPORT.mkdir(exist_ok=True)
    paths = [
        v.HERE / "reproduce.py",
        v.HERE / "validate.py",
        v.ROOT / "fleetcal/confirmation.py",
        v.HERE.parent / "E165-stream-pvalue/stream.py",
        v.HERE.parent / "E169-repeat-supfdr/engine.py",
        v.HERE.parent / "E173-persistent-interval/persistent.py",
        v.HERE.parent / "E173-persistent-interval/checks.py",
    ]
    settings = {
        "inputs": {p.relative_to(v.ROOT).as_posix(): sha(p) for p in paths},
        "versions": [platform.python_version(), np.__version__, nb.__version__, river.__version__],
        "fields": v.FIELDS,
        "lengths": v.LENGTHS,
        "n": v.e.N,
        "block_size": v.BLOCK,
        "seeds": v.SEEDS,
    }
    statusfile = RAW / "status.json"
    if args.replay and not statusfile.exists():
        raise ValueError("No complete E174 run")
    if statusfile.exists():
        prior = json.loads(statusfile.read_bytes())
        for key, expected in prior["artifacts"].items():
            if sha(v.HERE / key) != expected:
                raise ValueError(f"Hash mismatch: {key}")
    save(RAW / "settings.json", encode(settings))
    rows, tests = [], []
    matched = 0
    for seed in v.SEEDS:
        for k in v.e.SIZES:
            for index, case in enumerate(v.e.CASES):
                (summary, criteria), events = trial(seed, k, index, args)
                matched += events
                rows.extend(summary)
                tests.extend(criteria)
                print(seed, k, case, round(time.monotonic() - start, 1), flush=True)
    assert len(tests) == FAMILY and sum(r["role"] == "reserve" for r in tests) == 4
    table("primary.csv", tests)
    table("summary.csv", rows)
    plot(rows)
    files = [
        RAW / "settings.json",
        *sorted(RAW.glob("*.npz")),
        REPORT / "primary.csv",
        REPORT / "summary.csv",
        REPORT / "deadlines.png",
    ]
    artifacts = {path.relative_to(v.HERE).as_posix(): sha(path) for path in files}
    save(
        statusfile,
        encode({"state": "complete", "matched_events": matched, "matched_panels": 16, "artifacts": artifacts}),
    )
    print(
        "Verified",
        len(files),
        "files and",
        matched,
        "stream events. Passed",
        sum(r["result"] == "pass" for r in tests),
        "of",
        FAMILY,
    )


if __name__ == "__main__":
    main()
