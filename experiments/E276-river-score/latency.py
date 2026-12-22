"""Additional timing of computed PH scores, checked against the immutable log."""

import json
import time
from pathlib import Path

import numpy as np
from river import drift

from fleetcal import FleetCal

here = Path(__file__).resolve().parent
data = [json.loads(s) for s in (here / "results/nyiso.jsonl").read_text().splitlines()]
measurements = []
for j, zone in enumerate(("CAPITL", "CENTRL", "WEST")):
    rows = [row for row in data if row["zone"] == zone and row["detector"] == "PageHinkley"]
    for repeat in range(2):
        monitor = FleetCal(drift.PageHinkley(), seed=276100 + 10 * j)
        for row in rows:
            start = time.perf_counter_ns()
            result = monitor.update(row["input"])
            elapsed = time.perf_counter_ns() - start
            if row != {"zone": zone, "input": row["input"], **result}:
                raise ValueError("PH replay mismatch")
            if repeat and result["draws"]:
                measurements.append(
                    {"zone": zone, "n": result["observations"], "draws": result["draws"], "ns": elapsed}
                )
ms = np.array([s["ns"] for s in measurements]) / 1e6
out = {"ms_p50_p95_p99_max": np.percentile(ms, [50, 95, 99, 100]).tolist(), "scores": measurements}
(here / "report/latency.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
print(len(ms), out["ms_p50_p95_p99_max"])
