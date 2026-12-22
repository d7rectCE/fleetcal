"""E282 reproducible first-flag audit. No model selection."""

import argparse
import hashlib
import io
import json
import math

import numpy as np
from ph282 import CASES, COLS, HERE, MODES, cohort
from scipy.stats import beta

DEST = HERE / "results"
LEVELS = (10, 20, 100, 200, 1000, 2000)
SEEDS = (28201, 28202)


def interval(k, n, delta):
    return [
        float(beta.ppf(delta / 2, k, n - k + 1)) if k else 0.0,
        float(beta.ppf(1 - delta / 2, k + 1, n - k)) if k < n else 1.0,
    ]


def describe(a, j, null):
    num, den, attempts, accepted, _, reason = a[:, 2 + j * 6 : 8 + j * 6].T
    assert np.all((num >= 1) & (num <= den) & (den <= 2000))
    levels = {}
    for d in LEVELS:
        k = int(np.sum(num * d <= den))
        lo, hi = interval(k, len(a), 0.025 / 48 if null else 0.05)
        levels[str(d)] = {
            "k": k,
            "rate": k / len(a),
            "ci": [lo, hi],
            "decision": ("over" if lo > 1 / d else "bounded" if hi <= 1 / d else "open") if null else "descriptive",
        }
    return {
        "levels": levels,
        "ones": float(np.mean(num == den)),
        "quantiles": np.quantile(num / den, [0.05, 0.25, 0.5, 0.75, 0.95]).tolist(),
        "reasons": np.bincount(reason.astype(int), minlength=5).tolist(),
        "mean_attempts": float(attempts.mean()),
        "mean_accepted": float(accepted.mean()),
    }


def auc(z, v):
    a = np.sort(z)
    return float((np.searchsorted(a, v, "left") + np.searchsorted(a, v, "right")).mean() / (2 * len(a)))


def losses(train, test):
    y = np.repeat([0.0, 1.0], 8000)
    pred = (1 + np.bincount(train, weights=y, minlength=40)) / (2 + np.bincount(train, minlength=40))
    return ((pred[test] - y) ** 2).reshape(2, -1).mean(axis=0)


def compare(z, v, before):
    tr = np.vstack((z[:8000], v[:8000]))
    te = np.vstack((z[8000:16000], v[8000:16000]))
    edges = np.quantile(tr[:, 1], np.arange(1, 10) / 10)
    g, h = [np.searchsorted(edges, a[:, 1], "right") for a in (tr, te)]
    base = losses(g, h)
    result = {
        "auc_score": auc(te[:8000, 1], te[8000:, 1]),
        "brier_score": float(base.mean()),
        "edges": edges.tolist(),
        "methods": {},
    }
    for j, m in enumerate(MODES):
        k = 2 + j * 6
        u, p = [a[:, k] / a[:, k + 1] for a in (tr, te)]
        revised = losses(4 * g + np.searchsorted([0.05, 0.2, 0.5], u), 4 * h + np.searchsorted([0.05, 0.2, 0.5], p))
        diff = base - revised
        n = len(diff)
        c = math.log(4 / (0.025 / 40))
        r = math.sqrt(2 * diff.var(ddof=1) * c / n) + 14 * c / (3 * (n - 1))
        gain = float(diff.mean())
        one = {"brier": float(revised.mean()), "gain": gain, "ci": [gain - r, gain + r], "auc": auc(-p[:n], -p[n:])}
        if before:
            w = float(np.mean((p[n:] < p[:n]) + 0.5 * (p[n:] == p[:n])))
            rad = math.sqrt(math.log(2 / (0.01 / 8)) / (2 * n))
            one.update(wins=w, win_ci=[w - rad, w + rad])
        result["methods"][m] = one
    return result


def encode(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main(verify):
    if not verify:
        DEST.mkdir(exist_ok=True)

    def record(name, data):
        path = DEST / name
        if verify or path.exists():
            if path.read_bytes() != data:
                raise ValueError(f"byte mismatch {path}")
        else:
            path.write_bytes(data)
        return digest(data)

    root = HERE.parents[1]
    paths = (
        [HERE / f for f in ("README.md", "ph282.py", "run.py", "test_ph282.py")]
        + [root / "fleetcal" / f for f in ("_river_score.py", "river_flag.py", "river_score.py")]
        + [root / "docs/research/architecture-720/ph-information.md"]
    )
    hashes = {p.relative_to(root).as_posix(): digest(p.read_bytes()) for p in paths}
    out = {"columns": COLS, "series": {}}
    for seed in SEEDS:
        series = {}
        for kind, name in enumerate(CASES):
            n = 16000 if kind else 40000
            _, a, info = cohort(seed, kind, n)
            print(seed, name, info, flush=True)
            if len(a) < n:
                raise RuntimeError("Insufficient flags. No positive verdict.")
            stream = io.BytesIO()
            np.save(stream, a, allow_pickle=False)
            f = f"{seed}-{name}.npy"
            hashes[f] = record(f, stream.getvalue())
            info["methods"] = {m: describe(a, j, not kind) for j, m in enumerate(MODES)}
            if kind == 0:
                z = a
            else:
                info["test"] = compare(z, a, name == "before")
            if name == "before":
                for j, k in ((2, 28), (14, 30)):
                    valid = a[:, 27] == 1
                    info["matched_" + ("local" if j == 2 else "joint120")] = int(
                        np.sum(valid & (a[:, j] * a[:, k + 1] == a[:, j + 1] * a[:, k]))
                    )
            series[name] = info
        out["series"][str(seed)] = series
    hashes["summary.json"] = record("summary.json", encode(out))
    record("manifest.json", encode(hashes))
    print("Verified" if verify else "Written", len(hashes), "hashes")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    main(ap.parse_args().verify)
