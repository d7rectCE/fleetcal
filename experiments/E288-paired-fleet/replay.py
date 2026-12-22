"""One-command deterministic replay into a new directory, without modifying original outputs."""

import csv
import json
import math
import subprocess
import sys
from datetime import datetime
from pathlib import Path

here = Path(__file__).resolve().parent
result = here / "results"
out = here / ("repeat-" + datetime.now().strftime("%Y%m%d-%H%M%S"))


def run(script, *args):
    subprocess.run([sys.executable, "-B", "-X", "utf8", str(here / script), *args], check=True)


def same(a, b):
    if a == b:
        return True
    try:
        return math.isclose(float(a), float(b), rel_tol=1e-10, abs_tol=1e-12)
    except ValueError:
        return False


if __name__ == "__main__":
    run("test_common.py")
    run("test_local260.py")
    run("run.py", "--pilot")
    run("run.py", "--out", str(out))
    run("summarize.py", "--out", str(out))
    for file in ("summary.csv", "paired.csv"):
        with (out / file).open(newline="") as new, (result / file).open(newline="") as ref:
            for i, (r, s) in enumerate(zip(csv.reader(new), csv.reader(ref), strict=True)):
                if not all(same(v, w) for v, w in zip(r, s, strict=True)):
                    raise ValueError(f"Check {file}, row {i + 1}")

    def cuts(folder):
        return json.loads((folder / "frozen.json").read_text())

    a, b = cuts(out), cuts(result)
    if a.keys() != b.keys() or not all(same(val, b[k][field]) for k, row in a.items() for field, val in row.items()):
        raise ValueError("Different calibration")
    print("Calibration and summaries reproduced:", out)
