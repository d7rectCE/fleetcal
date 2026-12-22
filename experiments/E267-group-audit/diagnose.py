"""Post-protocol check of pair evidence, coverage, CLI and ID exclusions."""

import argparse
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from run import CODE, OUT, old, os, write


def log_score(y, z, lag):
    a, b, c = y[lag - 1 : -1], y[lag:], z[:-lag] if lag == 6 else z[lag:]
    keep = (a >= 0) & (b >= 0) & (c >= 0)
    table = np.bincount((4 * c + 2 * a + b)[keep], minlength=8).reshape(2, 2, 2)
    kt = sum(
        math.lgamma(i + 0.5) + math.lgamma(j + 0.5) - math.lgamma(i + j + 1) - math.log(math.pi)
        for i, j in table.reshape(-1, 2)
    )
    mle = sum(n * math.log(n / sum(row)) for row in table.sum(axis=0) for n in row if n)
    return float(kt - mle)


def run(verify):
    os.environ["UV_OFFLINE"] = "1"
    if not old.src.FILE.exists():
        raise FileNotFoundError(old.src.FILE)
    errors, _ = old.src.data()
    names = list(errors)[:100]
    grid = pd.date_range("2021-01-15", periods=150 * 144, freq="10min")
    x = np.stack([errors[k].reindex(grid, fill_value=-1).to_numpy() for k in names])
    split = 90 * 144
    a = json.loads((OUT / "audit.json").read_bytes())
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "input.json"
        path.write_text(
            json.dumps({"split": split, "series": dict(zip(names, x.tolist(), strict=True))}), encoding="utf8"
        )
        cli = json.loads(
            subprocess.check_output(
                [sys.executable, "-B", "-X", "utf8", "-m", "fleetcal.group_audit", str(path)], cwd=CODE
            )
        )
        assert cli == a
    audit = x[:, split:]
    profiles = {}
    for i, k in enumerate(names):
        rows = []
        for y in (x[i, :split], audit[i]):
            rows.append(
                {
                    "observed": int((y >= 0).sum()),
                    "total": len(y),
                    "outgoing": [int(((y[:-1] == bit) & (y[1:] >= 0)).sum()) for bit in (0, 1)],
                }
            )
        profiles[k] = {"windows": rows, "lag6": log_score(audit[i], audit[i], 6)}
    pairs = []
    for i, k in enumerate(names):
        for j in range(i):
            v = log_score(audit[i], audit[j], 1)
            w = log_score(audit[j], audit[i], 1)
            pairs.append([k, names[j], v, w])
    good = [row for row in pairs if not set(row[:2]).intersection(a["insufficient"])]

    def describe(data):
        return {
            "pairs": len(data),
            "rejected": sum(max(v, w) > math.log(684000) + 1e-8 for _, _, v, w in data),
            "least": min(data, key=lambda r: max(r[2:])),
        }

    check = {
        "all": describe(pairs),
        "eligible_only": describe(good),
        "lag6_rejections": sum(r["lag6"] > math.log(36000) + 1e-8 for r in profiles.values()),
        "profiles": profiles,
    }
    assert check["all"]["rejected"] == a["conflicts"]["edges"]
    print(check["all"], check["eligible_only"], check["lag6_rejections"], profiles["52"])
    write("diagnostic.json", check, verify)
    write("pairs.json", pairs, verify)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--verify", action="store_true")
    run(p.parse_args().verify)
