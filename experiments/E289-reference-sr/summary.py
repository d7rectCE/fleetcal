"""Summarize paired park records. Empty CI endpoints denote zero observed variance."""

import csv
import json
from pathlib import Path

import numpy as np
from scipy.stats import t


def put(row, label, arr):
    n = len(arr)
    avg = float(arr.mean())
    row[label] = avg
    radius = float(t.ppf(0.975, n - 1) * arr.std(ddof=1) / np.sqrt(n))
    row[label + "_lo"] = avg - radius if radius else None
    row[label + "_hi"] = avg + radius if radius else None


def compute(rows):
    n = len(rows)
    onset = rows[:, :, 0]
    changed = onset < 721
    k = int(changed[0].sum())
    assert np.all(changed.sum(1) == k) and k in (0, 5)
    out = {}
    for j, key in enumerate(("safe", "full", "plug", "nominal", "solo", "oracleA", "meanA", "tuned", "equal"), 1):
        z = rows[:, :, j]
        v = ((z <= 720) & ~changed).sum(1)
        r = {"EV": v, "any": (v > 0).astype(float)}
        if k:
            delay = z - onset + 1
            hit = (delay >= 1) & (delay <= 192) & changed & (z <= 720)
            r.update(
                hit=hit.sum(1) / k,
                early=((z < onset) & changed).sum(1) / k,
                late=((delay > 192) & changed & (z <= 720)).sum(1) / k,
                miss=((z > 720) & changed).sum(1) / k,
                penalty=np.where(hit, delay, 192 * changed).sum(1) / k,
            )
            np.testing.assert_allclose(r["hit"] + r["early"] + r["late"] + r["miss"], 1)
        if key in ("safe", "full", "tuned"):
            depleted = rows[:, :, 11 if key == "full" else 10]
            no_supply = (depleted <= 720) & (z == 721)
            r["empty_null"] = (no_supply & ~changed).sum(1) / (100 - k)
            if k:
                r["empty_end"] = (no_supply & changed).sum(1) / k
                r["empty_due"] = (no_supply & changed & (depleted <= onset + 191)).sum(1) / k
        assert len(v) == n
        out[key] = r
    return out


def summarize(out):
    meta = json.loads((out / "complete.json").read_text())
    seen = set()
    single = []
    paired = []
    for case, n in meta["per_seed"].items():
        parts = []
        for seed in meta["seeds"]:
            for idx in range(n // 250):
                with np.load(out / "raw" / f"{case}_{seed}_{idx:02}.npz") as raw:
                    key = raw["digest"].item()
                    assert key not in seen
                    seen.add(key)
                    parts.append(raw["records"].reshape(250, 100, 12))
        records = np.concatenate(parts)
        assert records.shape == (2 * n, 100, 12)
        vals = compute(records)
        for seed, sl in [("both", slice(None)), (28911, slice(n)), (28912, slice(n, 2 * n))]:
            for variant, stats in vals.items():
                row = {
                    "case": case,
                    "seed": seed,
                    "method": variant,
                    "parks": len(stats["EV"][sl]),
                    "false": int(stats["EV"][sl].sum()),
                }
                for label, a in stats.items():
                    put(row, label, a[sl])
                single.append(row)
            for a, b in [("safe", k) for k in vals if k != "safe"] + [("tuned", "plug")]:
                row = {"case": case, "seed": seed, "left": a, "right": b}
                for label in ("EV", "hit", "penalty"):
                    if label in vals[a]:
                        put(row, label, (vals[a][label] - vals[b][label])[sl])
                paired.append(row)
        del parts, records
    assert len(seen) == 408
    for filename, rows in [("summary.csv", single), ("paired.csv", paired)]:
        with (out / filename).open("w", newline="", encoding="utf8") as f:
            w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
            w.writeheader()
            w.writerows(rows)
    print(len(seen), "test parts;", len(single), "summaries;", len(paired), "comparisons")


if __name__ == "__main__":
    summarize(Path(__file__).resolve().parent / "results")
