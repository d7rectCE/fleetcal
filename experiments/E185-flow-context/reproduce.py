"""Paired replay of E183 with a symmetric terminal context on both sides."""

import argparse
import hashlib
import importlib.util
import json
import sys
from fractions import Fraction
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from matplotlib.figure import Figure
from scipy.stats import hypergeom

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
sys.dont_write_bytecode = True
from fleetcal.context_rank import ContextRankCalibration

BASE = HERE.parent / "E181-pump-direction"
PRIOR = HERE.parent / "E183-bank-stability/results/records.json"
REF = BASE / "results/records.json"
ZIP = HERE.parent / "E05J-real-score-transfer/input/hydraulics.zip"
SHA = "1c2c6422db2332e7ace230a87ba54cf50578627b30e0b61346852cf6625d15d5"
KEYS = ("other", "drop")
SPLITS = {"normal": slice(0, 304), "weak": slice(304, 584), "strong": slice(584, 864)}
SCORES = {"mean": "Средний дефицит", "cusum": "CUSUM", "ph": "Page–Hinkley"}


def check(condition, msg):
    if not condition:
        raise AssertionError(msg)


def sha(path):
    data = path.read_bytes()
    if path.suffix in (".py", ".md", ".json"):
        data = data.replace(b"\r\n", b"\n")
    if path == HERE / "README.md":
        data = data.split("\n## Результат".encode())[0].rstrip()
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return (json.dumps(obj, sort_keys=True, allow_nan=False, ensure_ascii=False) + "\n").encode()


def context(data, forecast):
    active = (forecast >= np.median(forecast) / 2) & (forecast > 0)
    durations = np.sum((data < forecast / 2) & active, axis=1)
    return durations, np.where(durations >= 15, "drop", "other").tolist()


def trial_inputs():
    check(sha(REF) == SHA, "E181 input")
    spec = importlib.util.spec_from_file_location("e181", BASE / "reproduce.py")
    old = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    meta, paths = old.read_inputs()
    raw = json.loads(REF.read_bytes())
    for name in ("fit", "bank", "audit"):
        check(meta[name] == raw[name], name)
    check(max(raw["fit"]) < min(raw["bank"]) and max(raw["bank"]) < min(raw["audit"]), "time")
    check(len(set(raw["fit"] + raw["bank"] + raw["audit"])) == 1049, "no overlap")
    for score, x in paths.items():
        check(x.max(axis=1)[:, 0].tolist() == raw["scores"][score], score)
    with ZipFile(ZIP) as z, z.open("FS1.txt") as f:
        signal = np.loadtxt(f).reshape(2205, 60, 10).mean(axis=-1)
    forecast = np.median(signal[raw["fit"]], axis=0)
    check(forecast[:, None].tolist() == meta["training"]["forecast"], "fit")
    seconds, labels = context(signal[raw["bank"] + raw["audit"]], forecast)
    return raw, labels, seconds


def grid(nums, dens):
    # All empirical CDF jumps, including jumps with different denominators.
    if not len(nums):
        return None
    counts = {}
    for n, d in zip(nums.tolist(), dens.tolist(), strict=True):
        u = Fraction(n, d)
        counts[u] = counts.get(u, 0) + 1
    total, first, excess = 0, None, Fraction(0)
    for u in sorted(counts):
        total += counts[u]
        gap = total * u.denominator - u.numerator * len(nums)
        if gap > 0 and first is None:
            first = str(u)
        excess = max(excess, Fraction(gap, len(nums) * u.denominator))
    return {"n": total, "ok": first is None, "first": first, "max_excess": float(excess)}


def inspection(decisions):
    out = {}
    n = np.arange(305)
    for seed in (185001, 185002):
        sample = np.random.Generator(np.random.PCG64(seed)).choice(304, 152, replace=False)
        found = int(decisions[sample].sum())
        valid = n[(hypergeom.cdf(found, 304, n, 152) >= 0.025) & (hypergeom.sf(found - 1, 304, n, 152) >= 0.025)]
        out[str(seed)] = [found, int(valid[0]), int(valid[-1])]
    return out


def counts(values):
    return {name: int(values[s].sum()) for name, s in SPLITS.items()}


def evaluate(values, labels, start, m, split):
    labels = labels if split else ["all"] * len(labels)
    ref = slice(start - 1, start - 1 + m)
    x, y = values[ref], values[125:]
    a, b = labels[ref], labels[125:]
    c = ContextRankCalibration(zip(a, x, strict=True))
    cases = [c.evaluate(k, float(v)) for k, v in zip(b, y, strict=True)]
    num = np.array([q.rank for q in cases])
    den = np.array([q.matches + 1 for q in cases])
    same = np.equal.outer(b, a)
    check(np.array_equal(den, same.sum(axis=1) + 1), "support")
    check(np.array_equal(num, (same & (x[None, :] >= y[:, None])).sum(axis=1) + 1), "ranks")
    check(all(q.p_value is None for q in cases), "unqualified")
    accept = 20 * num <= den
    check(not accept[den < 20].any(), "unsupported")
    outcomes = counts(accept)
    overall = grid(num[:304], den[:304])
    cells = {}
    for key in KEYS if split else ("all",):
        mask = np.array(b) == key
        size = a.count(key)
        null = mask[:304]
        cells[key] = {
            "size": size,
            "can_alert": size >= 19,
            "counts": counts(mask),
            "hits": counts(mask & accept),
            "grid": grid(num[:304][null], den[:304][null]),
        }
    record = {
        "start": start,
        "m": m,
        "outcomes": outcomes,
        "unavailable": counts(den < 20),
        "grid": overall,
        "cells": cells,
        "budget": outcomes["normal"] <= 15,
        "power": outcomes["strong"] >= 168,
    }
    record["joint"] = record["budget"] and record["power"] and overall["ok"]
    if m == 125 or start in (1, 56, 57, 66):
        record["inspection"] = inspection(accept)
    return record, num, den


def smoke():
    rows = np.ones((3, 60))
    rows[0, :14] = rows[1, :15] = 0.49
    rows[2, :20] = 0.5
    check(context(rows, np.ones(60))[1] == ["other", "drop", "other"], "duration")
    check(context(rows, np.r_[np.zeros(1), np.ones(59)])[1] == ["other"] * 3, "activity")
    for n in (0, 18, 19):
        labels = ["drop"] * n + ["other"] * (125 - n) + ["drop"] * 864
        values = np.r_[np.zeros(125), np.ones(864)]
        values[125] = 0
        data, nums, dens = evaluate(values, labels, 1, 60, True)
        check(data["power"] == (n == 19) and nums[0] == dens[0], "edge")
    check(grid(np.array([1, 2, 1]), np.array([3, 3, 1]))["ok"], "grid")
    check(grid(np.array([1, 1, 1]), np.array([3, 2, 1]))["first"] == "1/2", "mixed denominators")
    print("E185 smoke OK")


def compute():
    raw, labels, seconds = trial_inputs()
    previous = json.loads(PRIOR.read_bytes())
    check(previous["bank"] == raw["bank"] and previous["audit"] == raw["audit"], "roles")
    data = {"labels": labels, "duration": seconds.tolist(), "archive_indices": raw["bank"] + raw["audit"]}
    summary = {}
    for score in SCORES:
        v = np.array(raw["scores"][score])
        check(np.isfinite(v).all(), "finite")
        summary[score] = {}
        data[score] = {}
        for variant in ("pooled", "context"):
            records = []
            ranks = []
            for start, m in [(i, 60) for i in range(1, 67)] + [(1, 125)]:
                result, num, den = evaluate(v, labels, start, m, variant == "context")
                if variant == "pooled" and m == 60 and score in previous:
                    check(previous[score]["fixed_ranks"][start - 1] == num.tolist(), "E183 all ranks")
                records.append(result)
                ranks.append([num.tolist(), den.tolist()])
            data[score][variant] = ranks
            fixed = records[:66]
            summary[score][variant] = {
                "fixed": fixed,
                "full": records[-1],
                "total": {
                    "budget": sum(x["budget"] for x in fixed),
                    "power": sum(x["power"] for x in fixed),
                    "grid": sum(x["grid"]["ok"] for x in fixed),
                    "joint": sum(x["joint"] for x in fixed),
                },
            }
        matched = []
        for a, b in zip(summary[score]["pooled"]["fixed"], summary[score]["context"]["fixed"], strict=True):
            if a["outcomes"]["normal"] == b["outcomes"]["normal"]:
                matched.append(b["outcomes"]["strong"] - a["outcomes"]["strong"])
        summary[score]["matched_delta_strong"] = matched
    summary["passed"] = summary["mean"]["context"]["total"]["joint"] >= 60
    return summary, data


def figure(summary):
    fig = Figure(figsize=(10.5, 5.3), layout="constrained")
    axes = fig.subplots(2, 1, sharex=True)
    for kind, color, name in (("pooled", "#ad592a", "Все опоры"), ("context", "#096c69", "Тот же режим")):
        results = summary["mean"][kind]["fixed"]
        for ax, target in zip(axes, ("strong", "normal"), strict=True):
            ax.plot(
                range(1, 67),
                [v["outcomes"][target] for v in results],
                color=color,
                label=name,
                linewidth=2.4,
                linestyle="--" if kind == "pooled" else "-",
                drawstyle="steps-mid",
            )
    for ax, threshold, title in zip(axes, (168, 15), ("Сильные утечки из 280", "Ложные заявки из 304"), strict=True):
        ax.axhline(threshold, color="#666677", ls=":", label=f"Граница {threshold}")
        ax.set_ylabel(title)
        ax.set_xlim(0.5, 66.5)
        ax.set_ylim(-0.06 * max(ax.get_ylim()[1], threshold), max(ax.get_ylim()[1], threshold * 1.2))
        ax.grid(axis="x", alpha=0.15)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].legend(loc="center left", bbox_to_anchor=(1, 0.5), frameon=False)
    axes[1].legend(loc="center left", bbox_to_anchor=(1, 0.5), frameon=False)
    axes[1].set_xticks([1, 10, 20, 30, 40, 50, 56, 60, 66])
    axes[1].set_xlabel("Начало отрезка из 60 штатных опор")
    fig.suptitle("Насос ZeMA  ·  Средний дефицит на закрытии цикла", fontweight="bold", fontsize=15)
    return fig


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    for opt in ("smoke", "run", "verify"):
        group.add_argument("--" + opt, action="store_true")
    args = parser.parse_args()
    smoke()
    if args.smoke:
        return
    summary, data = compute()
    res = HERE / "results"
    pic = HERE / "report/context.png"
    files = {res / "summary.json": encode(summary), res / "records.json": encode(data)}
    if args.run:
        res.mkdir(exist_ok=True)
        pic.parent.mkdir(exist_ok=True)
        figure(summary).savefig(pic, dpi=145)
        for file, payload in files.items():
            file.write_bytes(payload)
    for file, payload in files.items():
        check(file.read_bytes().replace(b"\r\n", b"\n") == payload, file.name)
    sources = [
        Path(__file__),
        HERE / "README.md",
        CODE / "fleetcal/context_rank.py",
        CODE / "fleetcal/panel.py",
        CODE / "fleetcal/detectors.py",
        BASE / "reproduce.py",
        BASE.parent / "E179-real-null-audit/reproduce.py",
    ]
    status = {
        "state": "complete",
        "versions": {p: version(p) for p in ("river", "numpy", "scipy", "matplotlib", "fleetcal")},
        "python": sys.version.split()[0],
        "sources": {p.relative_to(CODE).as_posix(): sha(p) for p in sources},
        "inputs": {p.relative_to(CODE).as_posix(): sha(p) for p in (ZIP, REF, PRIOR)},
        "artifacts": {p.relative_to(HERE).as_posix(): sha(p) for p in [*files, pic]},
        "protocol": "README.md before result heading, LF and right trim",
    }
    manifest = res / "status.json"
    if args.run:
        manifest.write_bytes(encode(status))
    check(status == json.loads(manifest.read_bytes()), "hashes")
    print("E185", "verified" if args.verify else "complete", summary["passed"])
    for k in SCORES:
        print(k, summary[k]["context"]["total"])


if __name__ == "__main__":
    main()
