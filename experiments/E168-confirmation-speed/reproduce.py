"""Paired first-flag confirmation comparison. Run from code/."""

import argparse
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

import matplotlib
import numba as nb
import numpy as np
from river import drift
from scipy.stats import beta

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / "E165-stream-pvalue"
sys.path.insert(1, str(BASE))
from stream import ph_flags

SEEDS = (168013, 168914)
CASES = ("flat", "pairs", "one25", "one45", "pulse", "ramp", "late25")
RULES = ("ph40", "ph25", "mix", "mean25", "oracle25", "raw", "mean")
BLOCK = 1000
Q = 0.0005


@nb.njit
def draw(noise, case, start):
    y = np.zeros(len(noise), np.uint8)
    excess = np.zeros(len(y) + 1, np.int32)
    p = 2
    for i in range(len(y)):
        if case == 0:
            p = 15
        elif i >= start and case in (2, 3, 5, 6):
            if case == 5:
                # Units 1/(100*192). The last ramp point reaches 0.25 exactly.
                inc = 10 * min(i - start + 1, 192)
                excess[i + 1] = excess[i] + inc
                y[i] = noise[i] < (15 * 192 + inc) / 19200
                continue
            p = 45 if case == 3 else 25
        elif case == 4 and start <= i < start + 24:
            p = 45
        elif i % 2 == 0:
            p = 28 if i and y[i - 1] else 2
        else:
            p = 30 - p
        y[i] = noise[i] < p / 100.0
        excess[i + 1] = excess[i] + (p - 15) * 192
    return y, excess


@nb.njit
def one(y, excess):
    flags = ph_flags(y)
    # First decision, winning start, correct, winning flag number.
    result = np.zeros((7, 4), np.int32)
    logs = np.full(4, -np.inf)
    when = np.zeros(4, np.int32)
    idx = np.zeros(4, np.int32)
    j = 0
    count = 0
    recent = 0
    cut = -math.log(Q)
    for i in range(len(y)):
        for branch in range(4):
            r = 0.4 if branch == 0 else 0.25
            logs[branch] += math.log(r / 0.15) if y[i] else math.log((1 - r) / 0.85)
        recent += int(y[i])
        if i >= 64:
            recent -= int(y[i - 64])
        high = i >= 63 and recent >= 20
        for m in range(5):
            if result[m, 0]:
                continue
            if m == 2:
                b = 1 if logs[1] >= logs[0] else 0
            else:
                b = m if m < 2 else m - 1
            if logs[b] >= cut + (math.log(2.0) if m == 2 else 0.0):
                s = when[b]
                result[m, 0] = i + 1
                result[m, 1] = s
                result[m, 2] = excess[i + 1] - excess[s] > 30 * 192
                result[m, 3] = idx[b]
        if flags[i]:
            j += 1
            if not result[5, 0]:
                result[5, 0] = i + 1
        if high:
            count += 1
            if not result[6, 0]:
                result[6, 0] = i + 1
        for branch in range(4):
            if (branch < 2 and flags[i]) or (branch == 2 and high) or (branch == 3 and i == 511):
                r = 0.4 if branch == 0 else 0.25
                num = j if branch < 2 else (count if branch == 2 else 1)
                new = -(r - 0.15) / (0.15 * 0.85) * 0.30 - math.log(num * (num + 1.0))
                if new > logs[branch]:
                    logs[branch] = new
                    when[branch] = i + 1
                    idx[branch] = num
    return result


@nb.njit(parallel=True)
def many(noise, case, start):
    result = np.empty((len(noise), 7, 4), np.int32)
    for i in nb.prange(len(noise)):
        y, mu = draw(noise[i], case, start)
        result[i] = one(y, mu)
    return result


def direct(y, mu):
    detector = drift.PageHinkley(mode="up", threshold=8, delta=0.01)
    flags = np.zeros(len(y), bool)
    for i, val in enumerate(y):
        detector.update(int(val))
        flags[i] = detector.drift_detected
    np.testing.assert_array_equal(flags, ph_flags(y))
    ms = np.r_[np.zeros(63, bool), np.convolve(y.astype(float), np.ones(64), mode="valid") >= 20]
    actual = one(y, mu)
    for m in range(5):
        times = np.flatnonzero(flags if m < 3 else ms) + 1 if m != 4 else [512]
        best = np.full(len(y), -np.inf)
        winner = np.zeros(len(y), int)
        for r in (0.25, 0.4) if m == 2 else (0.4,) if m == 0 else (0.25,):
            for j, s in enumerate(times, 1):
                bits = y[s:]
                ones = np.cumsum(bits, dtype=np.int64)
                values = ones * np.log(r / 0.15) + (np.arange(1, len(bits) + 1) - ones) * np.log((1 - r) / 0.85)
                values -= np.log(j * (j + 1) * (2 if m == 2 else 1)) + (r - 0.15) / (0.15 * 0.85) * 0.30
                take = values > best[s:]
                winner[s:][take] = s
                best[s:][take] = values[take]
        found = np.flatnonzero(best >= -np.log(Q))
        assert actual[m, 0] == (found[0] + 1 if len(found) else 0)
        if len(found):
            t = found[0]
            assert actual[m, 1] == winner[t]
            assert actual[m, 2] == (mu[t + 1] - mu[winner[t]] > 5760)
    for i, f in enumerate((flags, ms), 5):
        hits = np.flatnonzero(f)
        assert actual[i, 0] == (hits[0] + 1 if len(hits) else 0)


def smoke():
    rng = np.random.default_rng(986)
    for case in range(len(CASES)):
        start = 4096 if case == 6 else 512
        u = rng.random((3, start + 576))
        out = many(u, case, start)
        for i in range(3):
            y, mu = draw(u[i], case, start)
            if case < 2:
                assert mu.max() - mu.min() <= 26 * 192 and not out[i, :, 2].any()
            direct(y, mu)
            np.testing.assert_array_equal(one(y, mu), out[i])
    print("21 paths checked against River and all starts", flush=True)


def band(a, n, risk=0.05):
    return (beta.ppf(risk / 2, a, n - a + 1) if a else 0.0, beta.isf(risk / 2, a + 1, n - a) if a < n else 1.0)


def summary(d, seed, case, start):
    rows = []
    main = []
    n = len(d)
    for i, name in enumerate(RULES):
        t, _s, v, j = d[:, i].T
        any_hit = t > 0
        early = any_hit & (t <= start)
        lag = t - start
        count = int(any_hit.sum())
        low, high = band(count, n)
        row = {
            "seed": seed,
            "case": case,
            "rule": name,
            "n": n,
            "alarms": count,
            "low": low,
            "high": high,
            "false": int((any_hit & (v == 0)).sum()) if i < 5 else None,
            "early": int(early.sum()),
            "none": n - count,
        }
        for h in (24, 192, 576):
            ok = (lag >= 1) & (lag <= h)
            on = ok & (v == 1) if i < 5 else ok
            k = int(on.sum())
            lo, hi = band(k, n)
            row.update({f"hit{h}": k, f"lo{h}": lo, f"hi{h}": hi, f"wait{h}": np.where(on, lag, h).mean()})
        ok = (lag >= 1) & ((v == 1) if i < 5 else True)
        row["median576"] = np.median(lag[ok]) if ok.any() else None
        row["median_j"] = np.median(j[ok]) if ok.any() and i < 5 else None
        rows.append(row)
        if name == "ph25" and case in CASES[:4]:
            null = case in CASES[:2]
            k = count if null else row["hit576" if case == "one25" else "hit192"]
            lo, hi = band(k, n, 0.05 / 8)
            main.append(
                {
                    "seed": seed,
                    "case": case,
                    "k": k,
                    "n": n,
                    "lo": lo,
                    "hi": hi,
                    "pass": hi <= Q if null else lo >= 0.80,
                    "reject": lo > Q if null else hi < 0.80,
                }
            )
    return rows, main


def write(folder, name, rows):
    with (folder / f"{name}.csv").open("w", encoding="utf-8", newline="") as file:
        w = csv.DictWriter(file, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def figure(folder, rows):
    fig, ax = plt.subplots(figsize=(9, 4.7))
    labels = ["PH и r = 0,40", "PH и r = 0,25", "PH и две ставки", "Среднее и r = 0,25"]
    for k, (h, c) in enumerate(((192, "#496991"), (576, "#007968"))):
        a = [sum(r[f"hit{h}"] for r in rows if r["case"] == "one25" and r["rule"] == m) / 200 for m in RULES[:4]]
        bars = ax.barh(np.arange(4) + k * 0.32, a, height=0.29, color=c, label=f"К {h}-му наблюдению")
        ax.bar_label(bars, labels=[f"{v:.1f}%".replace(".", ",") for v in a], padding=4)
    ax.set(yticks=np.arange(4) + 0.16, yticklabels=labels, xlim=(0, 104), ylim=(3.7, -0.45))
    ax.set_title("Рост риска до 25%   /   квота 0,0005   /   верные заявки", loc="left", pad=16, weight="bold")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)
    fig.legend(ncol=2, loc="lower center", frameon=False)
    fig.subplots_adjust(left=0.25, bottom=0.18)
    fig.savefig(folder / "timely.png", dpi=140)
    plt.close(fig)


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument("--replay", action="store_true")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    nb.set_num_threads(min(8, nb.config.NUMBA_NUM_THREADS))
    if args.smoke or not args.replay:
        smoke()
        if args.smoke:
            return
    raw = ROOT / "results"
    report = ROOT / "report"
    for folder in (raw, report):
        folder.mkdir(exist_ok=True)
    hashes = {}
    allrows = []
    joint = []
    for seed in SEEDS:
        for i, case in enumerate(CASES):
            start = 4096 if i == 6 else 512
            blocks = []
            for b in range(40 if i < 2 else 10):
                p = raw / f"{seed}-{case}-{b:02}.npy"
                if not args.replay:
                    rng = np.random.default_rng([seed, i, b])
                    d = many(rng.random((BLOCK, start + 576)), i, start)
                    if p.exists():
                        np.testing.assert_array_equal(np.load(p, allow_pickle=False), d)
                    else:
                        np.save(p, d, allow_pickle=False)
                hashes[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
                blocks.append(np.load(p, allow_pickle=False))
            rows, main = summary(np.concatenate(blocks), seed, case, start)
            allrows.extend(rows)
            joint.extend(main)
    status = raw / "status.json"
    payload = {"state": "complete", "block_size": BLOCK, "artifacts": hashes}
    if status.exists() or args.replay:
        assert json.loads(status.read_bytes()) == payload
    else:
        status.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write(report, "summary", allrows)
    write(report, "primary", joint)
    figure(report, allrows)
    print("Blocks", len(hashes), "criteria", sum(r["pass"] for r in joint), "/", len(joint))


if __name__ == "__main__":
    run()
