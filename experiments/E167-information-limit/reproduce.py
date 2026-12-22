"""E167. Exact randomized binomial envelope and first-crossing recursion."""

import csv
import itertools
import math
from pathlib import Path

import matplotlib
import numpy as np
from scipy.stats import binom

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
B, C = 0.15, 0.30
N = 2048
Q = (0.0005, 0.01, 0.05)
P = (B, 0.25, 0.45)


def envelope(n, q, p):
    k = binom.isf(q, n, B).astype(int)
    u = (q - binom.sf(k, n, B)) / binom.pmf(k, n, B)
    assert np.all((u >= -1e-10) & (u <= 1 + 1e-10))
    return k, u, binom.sf(k, n, p) + u * binom.pmf(k, n, p)


def crossing(nmax, q, p, r):
    paths = np.array([1.0])
    hits = np.empty(nmax)
    hit = 0.0
    log0 = math.log((1 - r) / (1 - B))
    log1 = math.log(r / B)
    cut = math.log(2 / q) + C * (r - B) / (B * (1 - B))
    for n in range(1, nmax + 1):
        next_mass = np.zeros(n + 1)
        next_mass[1:] = paths * p
        next_mass[:-1] += paths * (1 - p)
        threshold = math.ceil((cut - n * log0) / (log1 - log0))
        hit += next_mass[threshold:].sum()
        next_mass[threshold:] = 0.0
        hits[n - 1] = hit
        paths = next_mass
    assert abs(hit + paths.sum() - 1) < 2e-12
    return hits


def smoke():
    for q, r in itertools.product(Q, (0.25, 0.4)):
        n = 10
        for p in P:
            brute = 0.0
            for bits in itertools.product((0, 1), repeat=n):
                w = math.exp(-C * (r - B) / (B * (1 - B))) / 2
                for bit in bits:
                    w *= r / B if bit else (1 - r) / (1 - B)
                    if w * q >= 1:
                        brute += p ** sum(bits) * (1 - p) ** (n - sum(bits))
                        break
            assert abs(brute - crossing(n, q, p, r)[-1]) < 1e-12
            k, u, val = envelope(np.array([n]), q, p)
            ref = sum(
                math.comb(n, i) * p**i * (1 - p) ** (n - i) * (1 if i > k[0] else u[0] if i == k[0] else 0)
                for i in range(n + 1)
            )
            assert abs(ref - val[0]) < 1e-12


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        w = csv.DictWriter(file, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def first(x, level):
    idx = np.flatnonzero(x >= level)
    return int(idx[0] + 1) if len(idx) else None


def main():
    smoke()
    raw = ROOT / "results"
    report = ROOT / "report"
    for folder in (raw, report):
        folder.mkdir(exist_ok=True)
    n = np.arange(1, N + 1)
    summary = []
    rows = []
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.7))
    for q, p in itertools.product(Q, P):
        k, u, opt = envelope(n, q, p)
        if p == B:
            assert np.max(np.abs(opt - q)) < 1e-12
        vals = [opt, crossing(N, q, p, 0.25), crossing(N, q, p, 0.4)]
        for label, y in zip(("oracle", "r25", "r40"), vals, strict=True):
            assert np.max(y - opt) < 1e-10 and np.min(np.diff(y)) > -1e-10
            summary.append(
                {
                    "q": q,
                    "p": p,
                    "test": label,
                    "at24": y[23],
                    "at192": y[191],
                    "at512": y[511],
                    "at1024": y[1023],
                    "n80": first(y, 0.8),
                    "n90": first(y, 0.9),
                }
            )
        rows.extend(
            {"q": q, "p": p, "n": i + 1, "k": k[i], "u": u[i], "oracle": opt[i], "r25": vals[1][i], "r40": vals[2][i]}
            for i in range(N)
        )
        if q == 0.0005 and p > B:
            ax = axes[int(p > 0.3)]
            end = 1152 if p < 0.3 else 128
            for y, label, color in zip(
                vals,
                ("Известны сроки и закон", "Идеальный флаг, r = 0,25", "Идеальный флаг, r = 0,40"),
                ("#152d47", "#007970", "#c25e26"),
                strict=True,
            ):
                ax.plot(n[:end], 100 * y[:end], label=label, c=color, lw=2)
            ax.axhline(80, c="#677e95", ls="--", lw=1)
            ax.axvline(192 if p < 0.3 else 24, c="#677e95", ls=":", lw=1.5)
            ax.set(ylim=(-1, 103), xlim=(0, end), xlabel="Наблюдений после изменения")
            ax.set_title(f"Риск после изменения {100 * p:.0f}%", loc="left", weight="bold", size=12)
            ax.grid(axis="y", c="#dbe1eb")
            ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Обнаружение, %")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=3, frameon=False)
    fig.subplots_adjust(bottom=0.24, top=0.81)
    fig.suptitle("Один адрес   /   уровень 0,0005   /   нулевой риск 15%", fontsize=15, weight="bold", color="#152d47")
    fig.savefig(report / "power.png", dpi=145)
    plt.close(fig)
    write(raw / "grid.csv", rows)
    write(report / "limits.csv", summary)
    print("checked", len(rows), "rows")


if __name__ == "__main__":
    main()
