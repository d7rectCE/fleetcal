"""Timing only, no scientific results retained or used to choose design."""

import os

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[variable] = "1"
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import mechanism_engine as engine


def timed(task):
    if task["group"] == "G":
        engine.run_task(dict(task, reps=1, cfg=dict(task["cfg"], b=4, outer=2)))
    start = time.perf_counter()
    result = engine.run_task(dict(task, reps=1, chunk=987654))
    return {
        "group": task["group"],
        "cfg": task["cfg"],
        "seconds": time.perf_counter() - start,
        "shape": list(result["p"].shape),
    }


def key(t):
    c = t["cfg"]
    return t["group"], c["n"], c["noise"]


def main():
    selected, seen = [], set()
    for task in engine.tasks():
        if key(task) not in seen:
            seen.add(key(task))
            selected.append(task)
    with ProcessPoolExecutor(max_workers=6) as pool:
        rows = list(pool.map(timed, selected))
    total = sum(t["reps"] * next(r["seconds"] for r in rows if key(r) == key(t)) for t in engine.tasks())
    output = {"timings": rows, "cpu_seconds": total, "hours_at_six": total / 21600}
    here = Path(__file__).resolve().parent
    (here / "timing.json").write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(json.dumps(output), flush=True)


if __name__ == "__main__":
    main()
