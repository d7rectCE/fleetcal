"""Replay seed 27201, step45, path 0 through the public external-flag CLI."""

import json
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
RES = HERE / "results"
NAMES = ("adwin", "ddm", "ph")


def main():
    maxima = np.load(RES / "27201-maxima.npy", allow_pickle=False)
    plan = {
        "addresses": [f"model-{i:03d}" for i in range(100)],
        "detectors": NAMES,
        "horizon": 720,
        "input": "bits",
        "basis": "iid_fixed",
        "failure": "1/80",
        "budget": "1/20",
        "maxima": [float(x) if np.isfinite(x) else None for x in maxima],
    }
    gen = runpy.run_path(str(CODE / "experiments/E212-native-rate/run.py"))["generate"]
    bits = gen(27201, "step45", 0, 1)[0]
    log = np.load(RES / "27201-step45.npy", allow_pickle=False)
    original = log[log["path"] == 0]
    source = {int(r["tick"]): [d for j, d in enumerate(NAMES) if int(r["mask"]) & (1 << j)] for r in original}
    data = "".join(
        json.dumps({"address": "model-000", "tick": i, "bit": int(bit), "flags": source.get(i, [])}) + "\n"
        for i, bit in enumerate(bits, 1)
    )
    with tempfile.TemporaryDirectory() as td:
        file = Path(td) / "plan.json"
        file.write_text(json.dumps(plan), encoding="utf-8")
        cmd = [sys.executable, "-B", "-X", "utf8", "-m", "fleetcal.annotate_flags", str(file)]
        proc = subprocess.run(cmd, cwd=CODE, input=data, stdout=subprocess.PIPE, check=True, encoding="utf-8")
    rows = [json.loads(line) for line in proc.stdout.splitlines()]
    for row, expected in zip(rows, original, strict=True):
        assert row["tick"] == expected["tick"] and row["score"] == expected["score"] and row["rank"] == expected["rank"]
        assert row["alert"] == bool(expected["issued"] & 1) and row["passes"] == bool(expected["passed"] & 1)
        print(json.dumps(row))


if __name__ == "__main__":
    main()
