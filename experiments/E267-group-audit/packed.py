"""Additional descriptive diagnostic on the exact E260 reference sequences."""

import argparse
import json
import math
import os

import numpy as np
import pandas as pd
from diagnose import log_score
from run import HERE, digest, old, write


def score(y):
    table = np.zeros((2, 2, 2), dtype=np.int64)
    log = 0.0
    for t in range(6, len(y)):
        z, i, j = y[t - 6], y[t - 1], y[t]
        c = table[z, i]
        log += math.log((c[j] + 0.5) / (c[0] + c[1] + 1))
        c[j] += 1
    return log - sum(n * math.log(n / sum(row)) for row in table.sum(axis=0) for n in row if n)


def main(verify):
    for text in ["0" * 36, "101" * 30, "00011000" * 9]:
        y = np.array(list(map(int, text)))
        assert abs(score(y) - log_score(y, y, 6)) < 1e-10
    os.environ["UV_OFFLINE"] = "1"
    if not old.src.FILE.exists():
        raise FileNotFoundError(old.src.FILE)
    errors, _ = old.src.data()
    cuts = json.loads((old.OLD / "results/periods.json").read_bytes())[11:]
    rows = json.loads((old.OUT / "rows.json").read_bytes())[1100:]
    threshold = math.log(1200 / 0.05)
    tests = []
    for row in rows:
        k = row["address"]
        cut = cuts[row["period"] - 11]["cut"]
        y = errors[k]
        ref = y[y.index < pd.Timestamp(cut)].tail(720).to_numpy()
        assert len(ref) == 720 and int(ref.sum()) == row["history"]
        v = log_score(ref, ref, 6)
        assert abs(score(ref) - v) < 1e-8
        tests.append({"address": k, "cut": cut, "log_e": v, "reject": v > threshold + 1e-8})
    assert len(tests) == 1200 and len({(t["cut"], t["address"]) for t in tests}) == 1200
    rejected = [t for t in tests if t["reject"]]
    result = {
        "tested": len(tests),
        "cutoff": threshold,
        "rejected": len(rejected),
        "addresses": len({t["address"] for t in rejected}),
        "periods": len({t["cut"] for t in rejected}),
        "by_cut": {c["cut"]: sum(t["cut"] == c["cut"] for t in rejected) for c in cuts},
    }
    print(result)
    result["hashes"] = {f: digest(HERE / f) for f in ("packed.py", "packed.md", "diagnose.py", "results/manifest.json")}
    result["tests"] = tests
    write("packed.json", result, verify)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--verify", action="store_true")
    main(p.parse_args().verify)
