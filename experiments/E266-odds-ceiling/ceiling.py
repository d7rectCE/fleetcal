"""Information limit when the neighboring histories have identical laws under both hypotheses."""

import argparse
import hashlib
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E250-stopping-bound"))
from bound import PRICES, A, evaluate, generate, tables
from test_bound import test_generator, test_tables, test_tiny

POINTS = np.array([[24, 264], [25, 267], [26, 270], [27, 273], [28, 280]])
N = 100000


def run(seed, n, verify):
    rng = np.random.default_rng([seed, 0])
    s = np.random.default_rng([seed, 1]).integers(1, 530, n)
    bits = hashlib.sha256()
    vals = []
    matrix = POINTS[:3] if n < N else POINTS
    lut = [tables(r) for r in matrix]
    for i in range(0, n, 5000):
        dates = s[i : i + 5000]
        x = generate(rng.integers(400, size=(len(dates), 1440)), dates)
        bits.update(x.tobytes())
        vals.append(np.stack([evaluate(x, dates, r, tab) for r, tab in zip(matrix, lut, strict=True)], axis=1))
    w = np.concatenate(vals)
    dest = HERE / "results" / f"{seed}.npy"
    if verify:
        assert np.array_equal(np.load(dest), w)
    else:
        dest.parent.mkdir(exist_ok=True)
        with dest.open("xb") as f:
            np.save(f, w)
    report = {
        "seed": seed,
        "paths": n,
        "input": bits.hexdigest(),
        "dates": hashlib.sha256(s.tobytes()).hexdigest(),
        "bounds": [],
    }
    if n == N:
        for i, r in enumerate(matrix):
            gamma = max(Fraction(int(a * (400 - b)), int(b * (400 - a))) for a, b in zip(r, A, strict=True))
            upper = w[:, i].mean(axis=0) + PRICES / 2000 + math.sqrt(math.log(40 / 0.025) / (2 * N)) + 1e-8
            report["bounds"].append(
                {
                    "R": r.tolist(),
                    "gamma": str(gamma),
                    "price": PRICES.tolist(),
                    "upper": upper.tolist(),
                    "best": float(upper.min()),
                }
            )
            print(seed, r, gamma, upper.min(), flush=True)
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--main", action="store_true")
    g.add_argument("--verify", action="store_true")
    v = p.parse_args().verify
    test_generator()
    test_tables()
    test_tiny()
    results = [run(seed, N if seed != 26601 else 100, v) for seed in [26601, 26611, 26612]]
    data = (json.dumps(results, indent=2, allow_nan=False) + "\n").encode()
    file = HERE / "results/summary.json"
    if v:
        assert file.read_bytes() == data
    else:
        with file.open("xb") as f:
            f.write(data)
