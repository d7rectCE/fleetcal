"""Wall and CPU cost of the public scalar EWMA/period monitor on a SCADA stream."""

from pathlib import Path
from time import perf_counter_ns, process_time_ns

import numpy as np
import pandas as pd
from replay import SCADA

from fleetcal import PeriodCalibration, PeriodMonitor

ROOT = Path(__file__).resolve().parent
H = 720


def baseline(values, threshold):
    state, alarm = 0.0, False
    for x in values:
        if x is not None:
            state = 0.9 * state + 0.1 * x
            alarm |= state > threshold
    return int(alarm)


def wrapped(values, monitor):
    state = 0.0
    monitor.reset()
    for x in values:
        score = None
        if x is not None:
            state = 0.9 * state + 0.1 * x
            score = state
        monitor.observe(score)
    return int(monitor.alarm_at is not None)


def main():
    path = SCADA / "Kelmarsh_01.csv.gz"
    f = pd.read_csv(path, usecols=["target_year", "healthy_soft", "r_healthy_soft"])
    x = [
        float(value) if np.isfinite(value) else None
        for value in f.loc[f.target_year.eq(2022), "r_healthy_soft"].where(f.healthy_soft).abs().iloc[:H]
    ]
    maxima = []
    for year in (2020, 2021):
        history = f.loc[f.target_year.eq(year), "r_healthy_soft"].where(f.healthy_soft).abs().to_numpy()
        for start in range(0, len(history) - H + 1, H):
            peak, state = 0.0, 0.0
            for value in history[start : start + H]:
                if np.isfinite(value):
                    state = 0.9 * state + 0.1 * float(value)
                    peak = max(peak, state)
            maxima.append(peak)
    config = PeriodCalibration(maxima, horizon=H, level=0.1)
    assert np.isfinite(config.threshold)
    rows = []
    for size in (1, 100, 1000):
        monitors = [PeriodMonitor(config) for _ in range(size)]
        assert baseline(x, config.threshold) == wrapped(x, monitors[0])
        cycles = max(1, 200 // size)
        for repeat in range(7):
            for apply_wrapper in (bool(repeat % 2), not bool(repeat % 2)):
                wall, cpu = perf_counter_ns(), process_time_ns()
                if apply_wrapper:
                    for _ in range(cycles):
                        result = sum(wrapped(x, monitor) for monitor in monitors)
                else:
                    for _ in range(cycles):
                        result = sum(baseline(x, config.threshold) for _ in monitors)
                rows.append(
                    (size, apply_wrapper, cycles, repeat, result, perf_counter_ns() - wall, process_time_ns() - cpu)
                )
    out = ROOT / "results"
    frame = pd.DataFrame(rows, columns=["K", "wrapped", "cycles", "repeat", "actions", "wall_ns", "cpu_ns"])
    frame.to_csv(out / "python-stream-cost.csv", index=False)
    frame["wall_us_fleet_hour"] = frame.wall_ns / frame.cycles / H / 1000
    print(frame.groupby(["K", "wrapped"]).wall_us_fleet_hour.median().to_string())


if __name__ == "__main__":
    main()
