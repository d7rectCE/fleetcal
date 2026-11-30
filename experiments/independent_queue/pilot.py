"""Timing only: discarded numerical outputs; no grid selection by results."""

import json
import time
from datetime import datetime

import engine


def main():
    tasks = engine.tasks()
    # Compile before timing; the ordinary seed is changed solely for discarded pilot.
    warm = dict(next(t for t in tasks if t["cfg"]["stage"] == "train"), reps=1)
    engine.run_task(warm)
    rows = []
    for cfg in engine.bases():
        task = next(t for t in tasks if t["cfg"]["base"] == cfg["base"] and t["cfg"]["stage"] == "train")
        sample = dict(task, reps=30, chunk=100000)
        start = time.perf_counter()
        output = engine.run_task(sample)
        elapsed = time.perf_counter() - start
        repeats = sum(t["reps"] for t in tasks if t["cfg"]["base"] == cfg["base"])
        row = {
            "base": cfg["base"],
            "group": cfg["group"],
            "k": cfg["k"],
            "pilot_reps": 30,
            "seconds": elapsed,
            "planned_repeats": repeats,
            "serial_hours": elapsed / 30 * repeats / 3600,
            "shape": list(output["maxima"].shape),
        }
        rows.append(row)
        print(json.dumps(row), flush=True)
    total = sum(row["serial_hours"] for row in rows)
    result = {
        "recorded": datetime.now().astimezone().isoformat(timespec="seconds"),
        "rows": rows,
        "serial_hours": total,
        "ideal_four_worker_hours": total / 4,
        "planning_hours_with_overhead": [total / 4 * 1.5, total / 4 * 3],
        "note": "30 training replicates per base, no IO/summary/evaluation-threshold cost; concurrent E-H and thermal/IO limits can change duration. Grid fixed before timing. Numerical pilot results discarded.",
    }
    (engine.HERE / "timing.json").write_text(json.dumps(result, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
