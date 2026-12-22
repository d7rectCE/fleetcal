"""Generate, verify and summarize E169 full-fleet histories."""

import argparse
import csv
import hashlib
import json
import math
import time
from pathlib import Path

import engine as e
import matplotlib
import numba
import numpy as np
from scipy.stats import beta

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "results"
REPORT = ROOT / "report"
BLOCK = 50
PROBABILITIES = (
    "fdp",
    "peak",
    "h24",
    "h192",
    "h576",
    "h640",
    "late192",
    "late576",
    "one576",
    "two576",
    "raw576",
    "mean576",
)
FAMILY = 28


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def margins(y, m):
    delta = math.sqrt(math.log(2 * m / 0.05) / (2 * len(y)))
    return max(0.0, y.mean() - delta), min(1.0, y.mean() + delta)


def compress(values, seed, k, case, method):
    out = {"seed": seed, "k": k, "case": case, "method": method, "n": len(values)}
    key = dict(zip(e.FIELDS, values.T, strict=True))
    num = key["target"][0]
    assert len(values) == e.N and np.all(key["target"] == num)
    assert np.all(key["v"] <= key["r"]) and np.all(key["fdp"] <= key["peak"])
    assert np.all(key["h640"] + key["duplicates"] + key["outside"] + key["v"] - key["bad_outside"] == key["r"])
    tests = []
    for field, v in key.items():
        data = v
        if field in ("h24", "h192", "h576", "h640", "wait576", "wait192", "raw576", "mean576"):
            data = v / max(1, num)
        elif field in ("one576", "two576", "late192", "late576"):
            data = v / max(1, num / 3)
        out[field] = data.mean()
        if field in PROBABILITIES:
            out[field + "_lo"], out[field + "_hi"] = margins(data, 1)
        if method == "stepup" and (
            field == "peak" or (num and field == ("late192" if case == "strong" else "late576"))
        ):
            lo, hi = margins(data, FAMILY)
            risk = field == "peak"
            passed = hi <= 0.05 if risk else lo >= 0.80
            excluded = lo > 0.05 if risk else hi < 0.80
            tests.append(
                {
                    "seed": seed,
                    "k": k,
                    "case": case,
                    "metric": field,
                    "estimate": data.mean(),
                    "lo": lo,
                    "hi": hi,
                    "result": "pass" if passed else "fail" if excluded else "open",
                }
            )
    out["avg_when_found"] = key["conditional_total"].sum() / max(1, key["h576"].sum())
    out["any_false"] = (key["v"] > 0).mean()
    out["ever_repeat"] = (key["n_repeat_addresses"] > 0).mean()
    out["max_seen"] = int(key["max_batch"].max())
    if not num:
        z = int((key["r"] > 0).sum())
        assert np.all(key["peak"] == (key["r"] > 0))
        out["cp_lo"] = beta.ppf(0.025, z, e.N - z + 1) if z else 0
        out["cp_hi"] = beta.isf(0.025, z + 1, e.N - z) if z < e.N else 1
    else:
        out["cp_lo"] = out["cp_hi"] = None
    return out, tests


def export(name, rows):
    with (REPORT / name).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def plot(rows):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
    for k, ax in zip(e.SIZES, axes, strict=True):
        for m, c in zip(e.MODES, ["#96502c", "#067465", "#375d9a"], strict=True):
            block = [r for r in rows if r["k"] == k and r["method"] == m and r["case"] == "modest"]
            y = [100 * np.mean([r[key] for r in block]) for key in ("one576", "two576", "late576")]
            ax.plot([1, 2, 3], y, "o-", c=c, label=m, lw=2)
        ax.axhline(80, c="#8a94a5", ls="--")
        ax.set(ylim=(0, 103), xticks=[1, 2, 3], xlabel="Номер эпизода", title=f"K = {k}")
        ax.grid(axis="y", c="#dbe4e9")
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Верные решения к 576, %")
    fig.suptitle("Три устойчивых нарушения у одной пятой парка   /   риск 25%", size=14, weight="bold")
    fig.subplots_adjust(bottom=0.24, top=0.81)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=3, frameon=False)
    fig.savefig(REPORT / "episodes.png", dpi=135)
    plt.close(fig)


def run():
    arg = argparse.ArgumentParser()
    modes = arg.add_mutually_exclusive_group()
    for name in ("smoke", "replay", "verify"):
        modes.add_argument("--" + name, action="store_true")
    args = arg.parse_args()
    start = time.monotonic()
    numba.set_num_threads(min(8, numba.config.NUMBA_NUM_THREADS))
    if args.smoke:
        print([e.check(5, i, e.SEEDS[0]) for i in range(4)])
        return
    RAW.mkdir(exist_ok=True)
    REPORT.mkdir(exist_ok=True)
    status = RAW / "status.json"
    old = json.loads(status.read_bytes()) if status.exists() else None
    if args.replay and not old:
        raise ValueError("No complete run")
    sources = {
        str(path.relative_to(ROOT.parents[1])): sha(path)
        for path in (
            ROOT / "engine.py",
            ROOT.parent / "E165-stream-pvalue/stream.py",
            ROOT.parents[1] / "fleetcal/confirmation.py",
        )
    }
    if old and old["inputs"] != sources:
        raise ValueError("Model or simulator changed")
    hashes = {}
    allrows = []
    tests = []
    matches = 0
    assert e.N % BLOCK == 0
    for seed in e.SEEDS:
        for k in e.SIZES:
            for i, case in enumerate(e.CASES):
                if not args.replay:
                    matches += e.check(k, i, seed)
                parts = []
                for b in range(e.N // BLOCK):
                    path = RAW / f"{seed}-{k}-{case}-{b:03}.npy"
                    if args.verify or (not args.replay and not path.exists()):
                        part = e.many(e.noise(seed, k, i, b, BLOCK), i)
                        if path.exists():
                            np.testing.assert_array_equal(part, np.load(path, allow_pickle=False))
                        else:
                            tmp = path.with_suffix(".tmp.npy")
                            np.save(tmp, part, allow_pickle=False)
                            tmp.replace(path)
                    hashes[path.name] = sha(path)
                    parts.append(np.load(path, allow_pickle=False))
                data = np.concatenate(parts)
                assert data.shape == (e.N, len(e.MODES), len(e.FIELDS))
                for j, mode in enumerate(e.MODES):
                    row, test = compress(data[:, j], seed, k, case, mode)
                    allrows.append(row)
                    tests.extend(test)
                print(seed, k, case, round(time.monotonic() - start, 1), flush=True)
    assert len(tests) == FAMILY
    if old:
        assert old["artifacts"] == hashes
        if not args.replay:
            assert old["matched_events"] == matches
    else:
        payload = {
            "state": "complete",
            "block_size": BLOCK,
            "matched_events": matches,
            "matched_panels": 16,
            "fields": e.FIELDS,
            "modes": e.MODES,
            "inputs": sources,
            "artifacts": hashes,
        }
        status.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    export("primary.csv", tests)
    export("summary.csv", allrows)
    plot(allrows)
    print("verified", len(hashes), "blocks, passed", sum(x["result"] == "pass" for x in tests), "/", FAMILY)


if __name__ == "__main__":
    run()
