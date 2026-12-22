"""Calibrate the first shared E251 crossing once, independently of field data."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "2"
os.environ["MKL_NUM_THREADS"] = "2"
import argparse
import hashlib
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as F
from itertools import product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E251-shared-null"))
from checks import direct, tiny
from core import e, mask
from shared import CAP, EPS, FINE, TH, bank, certify, decisions, moments, tails
from shared import HERE as BASE
from stream_core import _draw

N = 2000000
L = 0.08
D = 4 * 128**2
Q = 0.0005


def exact():
    cases = 0
    for vals in [(0, 1), (0, F(1, 3), F(2, 3)), (0, 0, 1), (0, 0, 0), (1, 1)]:
        for n in range(1, 6):
            mu = F(sum(vals), len(vals))
            probs = {}
            for xs in product(vals, repeat=n):
                c = F(1 + sum(xs), n + 1)
                probs[c] = probs.get(c, 0) + F(1, len(vals) ** n)
            assert mu * sum(p / c for c, p in probs.items()) <= 1
            for u in probs:
                assert mu * sum(p for c, p in probs.items() if c <= u) <= u
                cases += 1
    return cases


def safe_total(x, flags, dur, near, total, tolerance=1.0e-10):
    """Replace only ambiguous paths by their cap. Never redraw or drop a path."""
    if near >= tolerance:
        return total
    result = np.zeros_like(total)
    for i in range(len(x)):
        sl = slice(i, i + 1)
        cnt, inv, _, gap = decisions(x[sl], flags[sl], dur[sl], TH)
        result += CAP if gap < tolerance else moments(cnt, inv)[0]
    return result


def simulate(seed, n):
    rng, dates = [np.random.default_rng([seed, 3, i]) for i in range(2)]
    s = dates.integers(1, 530, n, dtype=np.int64)
    h = hashlib.sha256()
    total = np.zeros((len(TH), 33, 33))
    hist = np.zeros(len(TH), np.int64)
    gap = 1e10
    for lo in range(0, n, 10000):
        dur = s[lo : lo + 10000]
        x = _draw(rng.integers(400, size=(len(dur), 1440), dtype=np.int64), 3, dur)
        h.update(np.packbits(x, axis=1))
        off, tick = e.histories(x)
        if not lo:
            e.check_reference(x, off, tick, 3)
        flags = mask(off, tick)
        counts, inv, stops, near = decisions(x, flags, dur, TH)
        gap = min(gap, near)
        hist += ((stops >= dur) & (stops < dur + 192)).sum(axis=1)
        batch = moments(counts, inv)
        if n == 4000:
            direct(x, flags, counts, inv, stops, batch)
        total += safe_total(x, flags, dur, near, batch[0])
        if not lo % 200000:
            print(seed, lo + len(dur), file=sys.stderr, flush=True)
    return (
        total,
        hist,
        {
            "seed": seed,
            "n": n,
            "sha256": h.hexdigest(),
            "onset_sha256": hashlib.sha256(s).hexdigest(),
            "gap": float(gap),
        },
    )


def proof(weights):
    cap = certify(np.full((len(TH), 33, 33), CAP), weights)["upper"]
    # Independent of the interpolation weights for k, use also a unit total.
    unit = np.zeros_like(weights)
    unit[0] = 1.0
    cap = max(cap, certify(np.full((len(TH), 33, 33), CAP), unit)["upper"])
    outside = max(tails()[0]) + EPS
    if cap >= L or outside > Q:
        raise ArithmeticError("bound")
    summary = json.loads((BASE / "report/summary.json").read_text(encoding="utf-8"))
    rows = []
    for src in summary["main"]:
        if src["min_relative_gap"] < 1.0e-10:
            raise ArithmeticError("recompute original bound with capped ambiguous paths")
        mu = src["level"]["upper"]
        r = Q - mu - L / (N + 1) - 1e-7
        fail = min(1.0, D * math.exp(-N * r * r / (2 * L * (mu + r / 3)))) if r > 0 else 1.0
        rows.append(
            {"seed": src["seed"], "mu": mu, "r": r, "veto_upper": fail, "power_lower": (1 - fail) * src["power_lower"]}
        )
    return {"D": D, "L": L, "cap_upper": cap, "outside": outside, "sources": rows}


def calibrate(seeds, weights):
    sums = np.zeros((len(TH), 33, 33))
    info = []
    with ProcessPoolExecutor(max_workers=2) as pool:
        for total, _, details in pool.map(simulate, seeds, [N // 2] * 2):
            sums += total
            info.append(details)
    cert = certify(sums / (N + 1), weights)
    c = max(max(tails()[0]) + EPS, cert["upper"] + L / (N + 1))
    return {"n": N, "streams": info, "grid": cert, "p_if_release": min(1.0, c), "active": c <= Q}


def save(name, data, verify):
    f = HERE / name
    if verify or f.exists():
        assert json.loads(f.read_text(encoding="utf-8")) == data
    else:
        f.parent.mkdir(exist_ok=True)
        f.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--verify", action="store_true")
    mode.add_argument("--fresh", action="store_true")
    args = parser.parse_args()
    weights = bank(FINE)
    bounds = proof(weights)
    if args.fresh:
        seeds = [int.from_bytes(os.urandom(16), "big") for _ in range(2)]
        print(json.dumps(calibrate(seeds, weights), allow_nan=False))
        return
    protocol = (HERE / "README.md").read_text(encoding="utf-8").split("## Результат")[0].strip()
    pilot = {
        "protocol": hashlib.sha256(protocol.encode()).hexdigest(),
        "exact": exact(),
        "tiny": tiny(),
        "bounds": bounds,
    }
    _, hist, meta = simulate(25901, 4000)
    pilot.update(power=float(weights[:, 64, 64] @ hist / 4000), sample=meta)
    save("results/pilot.json", pilot, args.verify)
    assert pilot["power"] >= 0.75
    result = calibrate([25911, 25912], weights)
    save("results/calibration.json", result, args.verify)
    save("report/summary.json", {"pilot": pilot, "example": result}, args.verify)
    print(result["p_if_release"], bounds)


if __name__ == "__main__":
    main()
