"""Timing-only pilot: full B, independent scratch calls, no scientific result files."""

import ctypes
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import breadth_engine as engine


def main():
    if os.name == "nt":
        from ctypes import wintypes

        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = wintypes.HANDLE
        kernel.SetPriorityClass.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        if not kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000):
            raise ctypes.WinError()
    tasks = engine.tasks()
    rows = []
    for cfg in engine.bases():
        task = next(t for t in tasks if t["cfg"]["base"] == cfg["base"] and t["cfg"]["scene"] == "null")
        # For I/J/K train stage costs are also representative of eval score computation.
        # Exclude lazy JIT/cache loading rather than multiplying startup by every repeat.
        engine.run_task(dict(task, reps=1), smoke=True)
        task = dict(task, reps=3)
        start = time.perf_counter()
        engine.run_task(task, smoke=True)
        per_rep = (time.perf_counter() - start) / task["reps"]
        repeats = sum(t["reps"] for t in tasks if t["cfg"]["base"] == cfg["base"])
        row = {
            "base": cfg["base"],
            "group": cfg["group"],
            "seconds_per_repeat": per_rep,
            "full_repeats": repeats,
            "estimated_cpu_seconds": per_rep * repeats,
        }
        rows.append(row)
        print(json.dumps(row), flush=True)
    cpu = sum(r["estimated_cpu_seconds"] for r in rows)
    result = {
        "rows": rows,
        "workers": 4,
        "estimated_worker_hours": cpu / 3600,
        "estimated_wall_hours_four_workers": cpu / 4 / 3600,
        "caveat": "Short warmed timing pilot under competing E-H load; ignores worker startup, disk, and parameter-fit variability. Not a deadline.",
    }
    (HERE / "timing.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}), flush=True)


if __name__ == "__main__":
    main()
