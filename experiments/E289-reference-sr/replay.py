"""Reproduce the two cohorts outside the original results and verify recorded output."""

import subprocess
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

root = Path(__file__).resolve().parent
destination = root / ("repeat-" + datetime.now().strftime("%Y%m%d-%H%M%S"))


def call(name, *args):
    subprocess.run([sys.executable, "-B", "-X", "utf8", root / name, *args], check=True)


if __name__ == "__main__":
    call("test_model.py")
    call("run.py", "--out", destination)
    call("publish.py", destination)
    original = root / "results"
    for file in ("summary.csv", "paired.csv", "frozen.json"):
        if (original / file).read_bytes() != (destination / file).read_bytes():
            raise ValueError(f"Check platform versions or mismatched output: {file}")
    files = sorted((original / "raw").glob("*.npz"))
    if len(files) != 488:
        raise ValueError("Expected 80 calibration and 408 test parts")
    for f in files:
        with np.load(f) as old, np.load(destination / "raw" / f.name) as new:
            for name in ("digest", "records"):
                np.testing.assert_array_equal(old[name], new[name], err_msg=f"{f.name}:{name}")
    print("All 488 paired records, thresholds and tables reproduced", destination)
