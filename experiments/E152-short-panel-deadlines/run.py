"""E152: one alert per panel, limited history and deadline-matched comparators."""

import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.stats import beta, binom

HERE = Path(__file__).resolve().parent
P = HERE.parent / "E151-h100-fixed-bank"
OUT = HERE / "results"
LABELS = ("flags", "rolling", "prefix", "closing")
ETA = 0.05 / 24
N = 160000


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def save(p, data):
    p.write_text(json.dumps(data, sort_keys=True, allow_nan=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def times(x, u):
    y = np.full((len(x), 4, 30), -np.inf)
    y[:, 0] = np.where(x > u, x, -np.inf)
    y[:, 1, 6:] = np.lib.stride_tricks.sliding_window_view(x, 7, axis=-1).mean(axis=-1)
    y[:, 2, 21] = x[:, :22].mean(axis=-1)
    y[:, 3, 29] = x.mean(axis=-1)
    return y


def first(own, others, threshold):
    high = np.maximum(own, others)
    win = own >= others
    hits = high > threshold
    idx = hits.argmax(axis=1)
    active = hits.any(axis=1)
    hour = np.where(active, (idx + 1) * 24, 721)
    selected = win[np.arange(len(own)), idx] & active
    right = selected & (hour > 360)
    before = selected & (hour <= 360)
    wrong = active & ~selected
    miss = ~active
    assert (right | before | wrong | miss).all()
    return {
        "by384": int((right & (hour <= 384)).sum()),
        "by528": int((right & (hour <= 528)).sum()),
        "right": int(right.sum()),
        "early": int(before.sum()),
        "wrong": int(wrong.sum()),
        "any_early": int((hour <= 360).sum()),
        "none": int(miss.sum()),
        "delay": float(np.median(hour[right] - 361)) if right.any() else None,
    }


def over_banks(own, others, thresholds):
    # At t count thresholds strictly below the current maximum but >= every earlier maximum.
    z = np.maximum(own, others)
    heights = np.searchsorted(np.sort(thresholds), z, side="left")
    new = np.diff(np.maximum.accumulate(heights, axis=1), axis=1, prepend=0)
    good = new * (own >= others)

    def by(j):
        return int(good[:, 15:j].sum())

    return {
        "by384": by(16),
        "by528": by(22),
        "right": by(30),
        "early": int(good[:, :15].sum()),
        "wrong": int((new - good).sum()),
        "none": int(own.shape[0] * len(thresholds) - new.sum()),
    }


def bounds(x, n):
    return (float(beta.ppf(ETA, x, n - x + 1)) if x else 0.0, float(beta.isf(ETA, x + 1, n - x)) if x < n else 1.0)


def check():
    assert 0.95**121 <= ETA < 0.95**120
    assert binom.cdf(1, 121, 0.05) > ETA
    assert bounds(7750, N)[1] <= 0.05 < bounds(7751, N)[1]
    for i in [0, 1, 2]:
        rng = np.random.default_rng(20261212152 + i)
        own = rng.integers(0, 20, size=(32, 30)).astype(float)
        other = rng.integers(0, 20, size=own.shape).astype(float)
        own[:, :15] /= 10
        other[:, :15] /= 10
        if i == 1:
            other[:] = own
        if i == 2:
            own[:, :21] = -np.inf
            other[:, :21] = -np.inf
        cuts = np.array([-np.inf, 0, 1, 4, 8, 14, 18, 19, 21], float)
        a = over_banks(own, other, cuts)
        b = [first(own, other, c) for c in cuts]
        assert all(v == sum(row[k] for row in b) for k, v in a.items())
    print("Three schedules including ties, no releases, ceilings and exact cutoff OK")


def panel(key):
    folder = P / "results" / key
    with np.load(folder / "fit.npz", allow_pickle=False) as z:
        a = z["fit"][0]
    u = a.mean() + 3 * a.std()

    def concat(role, field):
        rows = []
        for path in sorted(folder.glob(f"r{role}-*.npz")):
            with np.load(path, allow_pickle=False) as z:
                rows.append(z[field])
        return np.concatenate(rows, axis=1 if field == "changed" else 0)

    bank = concat(1, "panels")
    audit = concat(2, "panels")
    moved = concat(3, "changed")
    rest = concat(3, "others")
    assert bank.shape == (43999, 4) and audit.shape == (N, 4)
    assert moved.shape == (2, 4000, 2, 30) and rest.shape == (4000, 4, 30)
    assert np.array_equal(moved[0, :, :, :15], moved[1, :, :, :15])
    cases = {"bias": times(moved[0, :, 0], u), "burst": times(moved[1, :, 0], u)}
    result = {}
    for i, label in enumerate(LABELS):
        t = bank[:121, i].max()
        x = int((audit[:, i] > t).sum())
        l, h = bounds(x, N)
        row = {"count": x, "risk": x / N, "lo": l, "hi": h, "threshold": float(t), "blocks": {}}
        for name, own in cases.items():
            row[name] = first(own[:, i], rest[:, i], t)
        row["active"] = bool(x > 0 or row["bias"]["none"] < len(rest) or row["burst"]["none"] < len(rest))
        ordered = np.sort(audit[:, i])
        for m in (19, 121):
            cuts = bank[: 363 * 121, i].reshape(363, 121)[:, :m].max(axis=1)
            if m == 121:
                assert cuts[0] == t
            counts = N - np.searchsorted(ordered, cuts, side="right")
            stats = {
                "null_count": int(counts.sum()),
                "risk": float(counts.mean() / N),
                "above_fraction": float((counts > N * 0.05).mean()),
                "range": (np.quantile(counts, [0.05, 0.95]) / N).tolist(),
            }
            for name, own in cases.items():
                stats[name] = over_banks(own[:, i], rest[:, i], cuts)
            row["blocks"][str(m)] = stats
        result[label] = row
    return result


def main(verify):
    status = read(P / "results/status.json")
    assert status["state"] == "complete"
    inputs = {p.name: sha(p) for p in (HERE / "README.md", HERE / "run.py", P / "results/status.json")}
    for f in ("README.md", "run.py"):
        assert status["sources"]["experiments/" + HERE.name + "/" + f] == inputs[f]
    assert all(sha(P / "results" / k) == v for k, v in status["artifacts"].items())
    if not verify:
        OUT.mkdir(exist_ok=False)
        save(OUT / "status.json", {"state": "running", "inputs": inputs})
    start = time.perf_counter()
    cells = {f"{law}-{c}": panel(f"{law}-{c}") for law in ("gaussian", "heavy", "garch") for c in range(2)}
    verdict = {}
    for name in LABELS:
        rows = [r[name] for r in cells.values()]
        verdict[name] = {
            "within": sum(r["hi"] <= 0.05 for r in rows),
            "above": sum(r["lo"] > 0.05 for r in rows),
            "pass": all(r["hi"] <= 0.05 and r["active"] for r in rows),
        }
    result = {"cells": cells, "verdict": verdict}
    if verify:
        old = read(OUT / "status.json")
        assert old["inputs"] == inputs and old["state"] == "complete"
        assert old["hash"] == sha(OUT / "summary.json") and read(OUT / "summary.json") == result
    else:
        save(OUT / "summary.json", result)
        save(
            OUT / "status.json",
            {
                "state": "complete",
                "inputs": inputs,
                "hash": sha(OUT / "summary.json"),
                "seconds": time.perf_counter() - start,
            },
        )
    print(verdict)


if __name__ == "__main__":
    if not __debug__ or sys.argv[1:] not in (["--run"], ["--verify"], ["--smoke"]):
        raise SystemExit("use --run, --verify or --smoke")
    check()
    if sys.argv[1] != "--smoke":
        main(sys.argv[1] == "--verify")
