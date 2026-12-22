"""E287: fixed-bank simulation. Run from code/. No prior result is modified."""

import argparse
import hashlib
import json
import runpy
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from fleetcal.fleet_review import ProtectedRanks
from fleetcal.online import DualBudgetMonitor
from fleetcal.score_loss import mae_cut

source = HERE.parent / "E284-score-loss/run.py"
e = runpy.run_path(str(source))
grid = (1, 8, 64, 512)
names = tuple(f"m{i}" for i in range(100))
q = 0.0005


def levels():
    d = DualBudgetMonitor(names, 24)
    return np.array([[r.level for r in d.close(t, dict.fromkeys(names, 1))] for t in range(1, 25)])


def paths(seed, n, case):
    rng = np.random.default_rng(seed)
    pieces = []
    for j in range(0, n, 4096):
        x = e["generate"](
            rng,
            min(n - j, 4096),
            phi=0.95 if case == "stress" else 0.6,
            at=361 if case == "middle" else 1,
            factor=2 if case == "middle" else 1,
            extra=0.1 if case == "boundary" else 0,
        )
        times, bank = e["batch"](x, 1.0, 0.1, np.inf, np.inf, 1)
        if j == 0:
            e["verify_native"](x[:2], 1.0, np.inf, times, bank)
            assert np.allclose(bank[:, 1], x.mean(axis=1), rtol=1e-12)
        pieces.append((bank[:, 1].copy(), times[:, 0] <= 720))
    return tuple(np.concatenate(a) for a in zip(*pieces, strict=True))


def estimate(mask, scale=1, tail=0.025):
    n = len(mask)
    count = int(mask.sum())
    lo = beta.ppf(tail, count, n - count + 1) if count else 0.0
    hi = beta.isf(tail, count + 1, n - count) if count < n else 1.0
    return {"n": n, "hits": count, "point": scale * count / n, "lo": scale * float(lo), "hi": scale * float(hi)}


def evaluate(case, seed, n, means, curve, level):
    mae, ph = paths(seed, n, case)
    b = len(means)
    positions = 1 + b - np.searchsorted(means, mae_cut(mae, 0.1, 720), side="left")
    p = np.asarray([*curve.upper, 1.0])[np.searchsorted(grid, positions)]
    for place, val in zip(positions[:100], p[:100], strict=True):
        assert curve.protect(Fraction(int(place), b + 1)) == val
    official = np.where(ph, p, 1.0)
    ordinary = np.where(ph, positions / (b + 1), 1.0)
    scale = 1 if case == "middle" else 100
    out = {
        k: estimate(mask, scale)
        for k, mask in {
            "PH": ph,
            "M_raw": positions / (b + 1) <= q,
            "F_raw": ordinary <= q,
            "M_protected": p <= q,
            "F_protected": official <= q,
        }.items()
    }
    if case == "middle":
        out["last"] = estimate(official <= level[-1, -1], tail=0.005)
        out["last_mae"] = estimate(p <= level[-1, -1])
        out["last_raw"] = estimate(ordinary <= level[-1, -1])
    elif case != "stress":
        out["ceiling"] = estimate(p <= q, 100, tail=0.005)
        # Within a period all addresses see the same path. Before the
        # first discovery the entire deterministic level schedule is known.
        h = official.reshape(-1, 24)
        any_alert = (h <= level.max(axis=1)).any(axis=1)
        out["sup"] = estimate(any_alert, tail=0.005)
        for i in {0, int(np.argmax(any_alert))}:
            d = DualBudgetMonitor(names, 24)
            for t, value in enumerate(h[i], 1):
                d.close(t, dict.fromkeys(names, float(value)))
            assert bool(d.cumulative_alerts) == bool(any_alert[i])
    return out


def run(pilot):
    folder = HERE / "results" / "guarded"
    if not pilot:
        folder.mkdir(parents=True, exist_ok=True)
    b = 1999 if pilot else 1_999_999
    level = levels()
    meta = {
        "K": 100,
        "H": 720,
        "T": 24,
        "B": b,
        "grid": grid,
        "tail_each": 0.025 / len(grid),
        "first": float(level[0, 0]),
        "last": float(level[-1, -1]),
        "short_min": ProtectedRanks(19999, grid, error=0.025).upper[0],
        "hashes": {
            f.relative_to(ROOT).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
            for f in [
                Path(__file__).resolve(),
                source,
                ROOT / "fleetcal/online.py",
                ROOT / "fleetcal/fleet_review.py",
                ROOT / "fleetcal/score_loss.py",
            ]
        },
    }
    curve = ProtectedRanks(b, grid, error=0.025)
    meta["upper"] = curve.upper
    meta["banks"] = {}
    for seed in [28701, 28702]:
        print("bank", seed, flush=True)
        branches = np.random.SeedSequence(seed).spawn(5)
        means = np.sort(paths(branches[0], b, "ref")[0])
        entry = {"cutoffs": [float(means[-r]) for r in grid], "sha256": hashlib.sha256(means.tobytes()).hexdigest()}
        meta["banks"][str(seed)] = entry
        for index, (case, n) in enumerate(
            [("null", 960000), ("boundary", 960000), ("stress", 40000), ("middle", 4000)], 1
        ):
            values = evaluate(case, branches[index], 48 if pilot else n, means, curve, level)
            entry[case] = values
            print(seed, case, values.get("ceiling", values.get("last", values["F_protected"])), flush=True)
            if not pilot:
                (folder / f"{seed}-{case}.json").write_text(json.dumps(values, indent=2) + "\n", encoding="utf-8")
    if not pilot:
        (folder / "summary.json").write_text(json.dumps(meta, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    run(parser.parse_args().pilot)
