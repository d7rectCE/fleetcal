"""Bonferroni on two unlike sensor streams of a real hydraulic rig."""

from pathlib import Path

import numpy as np
import pandas as pd
from hydraulic_cycles import COOLING, H, load, trajectories

from fleetcal import PeriodCalibration, PeriodMonitor

ROOT = Path(__file__).resolve().parent
STREAMS = {"PS1": 1, "TS1": 0}
SEED, REPEATS = 202611211507, 128
Q = 0.05 / len(STREAMS)


def replay(sensors):
    for seed in range(SEED, SEED + REPEATS):
        ordering = np.random.default_rng(seed).permutation(48)
        train, calibration, test = ordering[:4], ordering[4:43], ordering[43:]
        paths = {sensor: trajectories(sensors[sensor], train)[:, :, k] for sensor, k in STREAMS.items()}
        configs = {
            sensor: PeriodCalibration(path[0, calibration].max(axis=1), horizon=H, level=Q)
            for sensor, path in paths.items()
        }
        for cohort, efficiency in enumerate(COOLING):
            for regime in test:
                output = {}
                for key, path in paths.items():
                    monitor = PeriodMonitor(configs[key])
                    for value in path[cohort, regime]:
                        monitor.observe(value)
                    result = monitor.result()
                    output[f"{key}_p"] = result.tail
                    output[f"{key}_at"] = result.alarm_at
                yield {"seed": seed, "regime": regime, "efficiency": efficiency, **output}


def main():
    table = pd.DataFrame(replay(load()))
    table["alerts"] = table[["PS1_at", "TS1_at"]].notna().sum(axis=1)
    out = ROOT / "results"
    table.to_csv(out / "hydraulic-fleet.csv", index=False)
    print(table.groupby("efficiency").alerts.agg(["size", "sum", "mean"]).round(4).to_string())


if __name__ == "__main__":
    main()
