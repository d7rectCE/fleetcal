"""Interval estimates use independent parks, not addresses or individual ticks."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np
from scipy.stats import t

ROOT = Path(__file__).resolve().parent
PAIRS = [
    ("SR20_match", "SR1_match"),
    ("graph_match", "edBonf_match"),
    ("edBH_match", "edBonf_match"),
    ("BH_match", "Bonf_match"),
]


def interval(x, level=0.95):
    n = len(x)
    mean = float(x.mean())
    se = float(x.std(ddof=1)) / np.sqrt(n)
    if not se:
        return mean, None, None
    radius = float(t.ppf(0.5 + level / 2, n - 1)) * se
    return mean, mean - radius, mean + radius


def triple(row, name, x, level=0.95):
    row[name], row[name + "_lo"], row[name + "_hi"] = interval(x, level)


def metrics(dates, time):
    changed = dates <= 720
    v = ((~changed) & (time <= 720)).sum(1)
    out = {"EV": v, "any": (v > 0).astype(float)}
    if not changed.any():
        return out
    m = changed.sum(axis=1)
    delay = time - dates + 1
    hit = changed & (time <= 720) & (delay >= 1) & (delay <= 192)
    out.update(
        hit=hit.sum(1) / m,
        early=((time < dates) & changed).sum(1) / m,
        late=((delay > 192) & changed & (time <= 720)).sum(1) / m,
        miss=((time == 721) & changed).sum(1) / m,
        penalty=np.where(hit, delay, 192 * changed).sum(1) / m,
    )
    np.testing.assert_allclose(sum(out[k] for k in ("hit", "early", "late", "miss")), 1.0)
    return out


def process(folder):
    status = json.loads((folder / "complete.json").read_text())
    seen = set()
    summaries = []
    contrasts = []
    for case, n in status["per_seed"].items():
        pieces = {}
        for seed in status["seeds"]:
            for idx in range(n // 250):
                with np.load(folder / "raw" / f"{case}-{seed}-{idx:02}.npz") as raw:
                    key = raw["sha256"].item()
                    assert key not in seen
                    seen.add(key)
                    for field in raw.files:
                        if field != "sha256":
                            pieces.setdefault(field, []).append(raw[field].reshape(250, 100))
        onset = np.concatenate(pieces.pop("onset"))
        expected = {"one": 1, "chain": 10, "random": 10}.get(case, 0)
        assert onset.shape == (2 * n, 100) and np.all((onset <= 529).sum(1) == expected)
        assert len(pieces) == 27
        stats = {k: metrics(onset, np.concatenate(vals)) for k, vals in pieces.items()}
        for seed, subset in [
            ("both", slice(None)),
            (status["seeds"][0], slice(n)),
            (status["seeds"][1], slice(n, 2 * n)),
        ]:
            for name, m in stats.items():
                row = {
                    "case": case,
                    "seed": seed,
                    "method": name,
                    "parks": len(m["EV"][subset]),
                    "false_total": int(m["EV"][subset].sum()),
                }
                for metric, values in m.items():
                    triple(row, metric, values[subset])
                summaries.append(row)
            for a, b in PAIRS + [("E260", k) for k in stats if k != "E260"]:
                row = {"case": case, "seed": seed, "left": a, "right": b}
                level = 0.975 if case == "one" and a == "E260" and b in ("local_match", "noflag_match") else 0.95
                row["hit_ci_level"] = level
                for metric in ("EV", "hit", "penalty"):
                    if metric in stats[a]:
                        triple(
                            row,
                            metric,
                            (stats[a][metric] - stats[b][metric])[subset],
                            level if metric == "hit" else 0.95,
                        )
                row["equiv_A"] = (
                    case == "A" and row["EV_lo"] is not None and row["EV_lo"] >= -0.01 and row["EV_hi"] <= 0.01
                )
                contrasts.append(row)
    for target, rows in [("summary.csv", summaries), ("paired.csv", contrasts)]:
        with (folder / target).open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
            writer.writeheader()
            writer.writerows(rows)
    assert len(seen) == 148
    print(len(seen), "test shards;", len(summaries), "summary rows;", len(contrasts), "paired rows")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT / "results")
    process(ap.parse_args().out)
