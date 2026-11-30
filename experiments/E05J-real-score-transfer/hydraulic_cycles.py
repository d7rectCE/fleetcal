"""Test the same p-value map on physically intervened hydraulic sensor cycles."""

import hashlib
from itertools import product
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from replay import DETECTORS, detector_paths

from fleetcal import PeriodCalibration, PeriodMonitor

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "input" / "hydraulics.zip"
EXPECTED = "24128aad2ee45eea7e6b63ebbd9992cdf25d0483a2cebefbfc13bc69079af1f2"
SENSORS = ("PS1", "FS1", "TS1", "VS1", "EPS1")
COOLING = (100, 20, 3)
H, REPEATS, FIRST_SEED = 60, 128, 202611211107


def load():
    with ARCHIVE.open("rb") as reader:
        if hashlib.file_digest(reader, "sha256").hexdigest() != EXPECTED:
            raise ValueError("Unexpected UCI hydraulic ZIP checksum")
    with ZipFile(ARCHIVE) as archive:
        labels = np.loadtxt(archive.open("profile.txt"), dtype=np.int64)
        params = sorted({tuple(row[1:4]) for row in labels if row[4] == 0})
        if len(params) != 48:
            raise ValueError("The factorial design must contain 48 nuisance combinations")
        row_index = {}
        for i, row in enumerate(labels):
            if row[4] == 0:
                row_index.setdefault((row[0], *row[1:4]), i)
        tracks = np.array([[row_index[(efficiency, *p)] for p in params] for efficiency in COOLING])
        sensors = {}
        for name in SENSORS:
            cycle_data = np.loadtxt(archive.open(f"{name}.txt"), dtype=float)
            if len(cycle_data) != len(labels) or cycle_data.shape[1] % H:
                raise ValueError(f"{name}: inconsistent cycle sampling")
            sensors[name] = cycle_data[tracks].reshape(len(COOLING), len(params), H, -1).mean(axis=-1)
    return sensors


def trajectories(x, train):
    stable = x[0, train]
    phase_median = np.median(stable, axis=0)
    centered_training = stable - phase_median
    quartiles = np.quantile(centered_training, [0.25, 0.75], axis=0)
    global_q = np.quantile(centered_training, [0.25, 0.75])
    floor = max(1e-10, 0.10 * (global_q[1] - global_q[0]))
    scale = np.maximum(quartiles[1] - quartiles[0], floor)
    train_score = np.abs(centered_training / scale)
    table = np.quantile(train_score, np.arange(1, 256) / 256)
    ranks = np.searchsorted(table, train_score) / 256
    center, spread = ranks.mean(), max(ranks.std(), 1e-12)
    measured = np.abs((x - phase_median) / scale)
    return np.array([[detector_paths(block, table, center, spread) for block in cycles] for cycles in measured])


def evaluate(data):
    for seed in range(FIRST_SEED, FIRST_SEED + REPEATS):
        permutation = np.random.default_rng(seed).permutation(48)
        train, cal, test = permutation[:8], permutation[8:37], permutation[37:]
        for sensor, values in data.items():
            paths = trajectories(values, train)
            for index, detector in enumerate(DETECTORS):
                reference = paths[0, cal, index].max(axis=1)
                for q, delta in product((0.05, 0.10), (None, 0.05)):
                    m = PeriodMonitor(PeriodCalibration(reference, horizon=H, level=q, calibration_delta=delta))
                    for source, efficiency in enumerate(COOLING):
                        for regime in test:
                            m.reset()
                            for value in paths[source, regime, index]:
                                m.observe(value)
                            r = m.result()
                            yield {
                                "seed": seed,
                                "sensor": sensor,
                                "detector": detector,
                                "q": q,
                                "method": "rank" if delta is None else "simes",
                                "efficiency": efficiency,
                                "regime": regime,
                                "available": r.status != "insufficient_reference",
                                "flag": r.status == "alarm",
                                "p": r.tail,
                                "at": r.alarm_at,
                            }


def main():
    results = pd.DataFrame(evaluate(load()))
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    results.to_csv(out / "hydraulic-cycles.csv", index=False)
    print(results.groupby(["method", "q", "efficiency"]).flag.mean().unstack().round(4).to_string())


if __name__ == "__main__":
    main()
