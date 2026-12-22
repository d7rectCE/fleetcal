"""One read-only pilot followed by a fresh E290 simulation and replay."""

import argparse
import csv
import hashlib
import json
import time
from pathlib import Path

import cost
import engine as e
import field
import numpy as np
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
SEEDS = (29001, 29002)


def write(path, rows):
    with path.open("w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


def digest(file):
    with file.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def exact(x, n):
    a = 0.05 / 48
    return (beta.ppf(a, x, n - x + 1) if x else 0.0, beta.isf(a, x + 1, n - x) if x < n else 1.0)


def ci(x):
    delta = 1.96 * x.std(ddof=1) / np.sqrt(len(x))
    return (x.mean() - delta, x.mean() + delta) if delta else ("", "")


def run_null(root, seed, mode, rho, stress, upper, levels, tables):
    count = np.zeros((40000, 2, 2, len(e.NAMES)), np.uint8)
    pos = 0
    for a in e.simulate((seed, 2, mode), len(count), rho, stress, upper, levels):
        for b, k in enumerate(e.KS):
            for i in range(2):
                count[pos : pos + len(a), b, i] = (a[:, i:k:2, 0, b] > 0).sum(axis=1)
        pos += len(a)
    if pos != 40000:
        raise ValueError("incomplete")
    np.savez_compressed(root / f"null-{seed}-{mode}.npz", by_type=count, methods=e.NAMES)
    rates = {}
    for b, k in enumerate(e.KS):
        amounts = count[:, b].astype(int).sum(axis=1)
        for j, name in enumerate(e.NAMES):
            v = amounts[:, j]
            lo, hi = ci(v)
            dif = v - amounts[:, 3]
            dl, du = ci(dif)
            if name == "matched":
                dl = du = 0.0
            rates[k, name] = v.mean() / k
            tables["null"].append(
                {
                    "seed": seed,
                    "k": k,
                    "rho": rho,
                    "stress": int(stress),
                    "method": name,
                    "n": len(v),
                    "ev": v.mean(),
                    "lo": lo,
                    "hi": hi,
                    "p3": np.mean(v >= 3),
                    "p1": np.mean(v >= 1),
                    "delta": dif.mean(),
                    "dl": dl,
                    "du": du,
                    "near": int(dl != "" and dl >= -0.01 and du <= 0.01),
                }
            )
        if mode == 0:
            x = count[:, b, :, 1].sum(axis=0).astype(int)
            n = len(count) * k // 2
            low, high = np.mean([exact(j, n) for j in x], axis=0) * k
            tables["bounds"].append(
                {
                    "hyp": "H1",
                    "seed": seed,
                    "k": k,
                    "rho": "both",
                    "x1": x[0],
                    "x2": x[1],
                    "each": n,
                    "point": amounts[:, 1].mean(),
                    "lo": low,
                    "hi": high,
                }
            )
    return rates


def run_alt(root, seed, mode, rho, upper, levels, rates, tables):
    paths = np.concatenate(list(e.simulate((seed, 3, mode), 1000, rho, False, upper, levels, alt=True)))
    np.savez_compressed(root / f"changes-{seed}-{mode}.npz", times=paths, methods=e.NAMES, cases=e.CASES)
    for b, k in enumerate(e.KS):
        for c, case in enumerate(e.CASES[1:], 1):
            s = 145 if case == "early" else 361
            for label, m in [("one", 1), ("ten_pct", k // 10), ("all", k)]:
                ids = np.arange(k)[None, :] < m
                if label == "one":
                    ids = np.arange(k)[None, :] == np.arange(1000)[:, None] % 2
                ids = np.broadcast_to(ids, (1000, k))
                base = paths[:, :k, 0, b, :]
                shift = paths[:, :k, c, b, :]
                false = ((base > 0) & (~ids[:, :, None])).sum(axis=1)
                t = shift[ids].reshape(1000, m, -1)
                for j, name in enumerate(e.NAMES):
                    y = t[:, :, j]
                    v = false[:, j]
                    hit = y >= s
                    before = (y > 0) & ~hit
                    ontime = hit & (y < s + 192)
                    q = ontime.mean(axis=1)
                    left, right = ci(q)
                    lo, hi = ci(v)
                    tables["power"].append(
                        {
                            "seed": seed,
                            "k": k,
                            "rho": rho,
                            "scenario": case,
                            "group": label,
                            "method": name,
                            "targets": y.size,
                            "early": before.mean(),
                            "timely": q.mean(),
                            "tl": left,
                            "tu": right,
                            "late": np.mean(y >= s + 192),
                            "hit": hit.mean(),
                            "miss": np.mean(y == 0),
                            "median": np.median(y[hit] - s) if hit.any() else "",
                            "ev": v.mean(),
                            "lo": lo,
                            "hi": hi,
                            "p3": np.mean(v >= 3),
                        }
                    )
                    if label == "one" and case == "shift" and name == "open":
                        x = [int(ontime[i::2].sum()) for i in range(2)]
                        low, high = np.mean([exact(a, 500) for a in x], axis=0)
                        tables["bounds"].append(
                            {
                                "hyp": "H2",
                                "seed": seed,
                                "k": k,
                                "rho": rho,
                                "x1": x[0],
                                "x2": x[1],
                                "each": 500,
                                "point": q.mean(),
                                "lo": low,
                                "hi": high,
                            }
                        )
                    if label == "all" and s == 361:
                        tables["econ_input"].append(
                            {
                                "seed": seed,
                                "k": k,
                                "rho": rho,
                                "scenario": case,
                                "method": name,
                                "a0": rates[k, name],
                                "a1": np.mean(y > 0),
                                "h": hit.mean(),
                                "d": np.mean(np.where(hit, 720 - y, 0)),
                            }
                        )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--repeat", action="store_true")
    p.add_argument("--pilot", action="store_true")
    args = p.parse_args()
    e.check()
    cost.check()
    field.check()
    if args.pilot:
        return
    start = time.monotonic()
    root = HERE / ("repeat-" + str(time.time_ns()) if args.repeat else "results")
    root.mkdir()
    source = {f: digest(HERE / f) for f in ("README.md", "engine.py", "run.py", "cost.py", "field.py")}

    def mark(state):
        record = {"state": state, "seconds": round(time.monotonic() - start, 2), "seeds": SEEDS, "source": source}
        if state == "complete":
            record["artifacts"] = {p.name: digest(p) for p in root.iterdir() if p.name != "status.json"}
        (root / "status.json").write_text(json.dumps(record, indent=2), encoding="utf8")
        print(state, record["seconds"], flush=True)

    mark("pilot ok")
    field.build(root)
    mark("field complete")
    tables = {key: [] for key in ["null", "bounds", "power", "econ_input"]}
    for seed in SEEDS:
        upper, levels = e.calibrate(seed, 499999)
        np.savez(root / f"bank-{seed}.npz", upper=upper, levels=levels)
        mark(f"{seed} bank frozen")
        for mode, (rho, stress) in enumerate([(0.0, False), (0.5, False), (0.5, True)]):
            rates = run_null(root, seed, mode, rho, stress, upper, levels, tables)
            if not stress:
                run_alt(root, seed, mode, rho, upper, levels, rates, tables)
            for key, rows in tables.items():
                write(root / (key + ".csv"), rows)
            mark(f"{seed} mode {mode} complete")
    cost.build(root)
    mark("complete")


if __name__ == "__main__":
    main()
