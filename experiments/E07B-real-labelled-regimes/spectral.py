"""A small spectral adapter with the same period-rank calibration."""

import argparse
import time
import wave
from itertools import pairwise
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd
from replay import NAMES, H

from fleetcal.period import empirical_tail, strict_threshold

ROOT = Path(__file__).resolve().parent
LEVEL = 0.05
EDGES = np.geomspace(100, 8000, 17)
FREQ = np.fft.rfftfreq(1600, 1 / 16000)
BANDS = np.searchsorted(FREQ, EDGES)
BANDS[-1] = len(FREQ)


def extract(path):
    with wave.open(str(path), "rb") as stream:
        if (stream.getnchannels(), stream.getsampwidth(), stream.getframerate(), stream.getnframes()) != (
            1,
            2,
            16000,
            160000,
        ):
            raise ValueError(f"Unexpected MIMII WAV encoding: {path.name}")
        time_samples = np.frombuffer(stream.readframes(160000), dtype="<i2").astype(float).reshape(H, 1600) / 32768
    energy = np.log(np.maximum((time_samples * time_samples).mean(axis=1), 1e-14))
    amplified = np.abs(np.fft.rfft(time_samples * np.hanning(1600), axis=1)) ** 2
    spectral = np.column_stack([amplified[:, lo:hi].mean(axis=1) for lo, hi in pairwise(BANDS)])
    log_bands = np.log(np.maximum(spectral, 1e-14))
    return energy[:, None], log_bands - log_bands.mean(axis=1, keepdims=True)


@nb.njit(cache=True)
def ewma(data):
    results = np.empty(len(data))
    current = 0.0
    for i, value in enumerate(data):
        current = 0.9 * current + 0.1 * value
        results[i] = current
    return results


def training(features, index):
    reference = np.concatenate([x[index] for _, x in features])
    low, center, high = np.quantile(reference, [0.25, 0.5, 0.75], axis=0)
    return center, np.maximum(high - low, 1e-4)


def score(value, center, scale):
    return ewma(np.mean(np.abs((value - center) / scale), axis=1))


def evaluate(meta, section, kind, learn, index):
    center, scale = training(learn, index)
    raw, readings = {}, {}
    for label in ("normal", "anomaly"):
        for path, value in meta[("target", "test", label)]:
            raw[path] = score(value[index], center, scale)
        readings[label] = [path for path, _ in meta[("target", "test", label)]]
    for seed in range(202611212101, 202611212165):
        order = np.random.default_rng(seed).permutation(len(readings["normal"]))
        normal = readings["normal"]
        bank = np.sort([raw[normal[i]].max() for i in order[:39]])
        cutoff = strict_threshold(bank, LEVEL)
        labels = {"normal": [normal[i] for i in order[39:]], "anomaly": readings["anomaly"]}
        for label, entries in labels.items():
            for name in entries:
                curve = raw[name]
                p = empirical_tail(bank, curve.max())
                found = np.flatnonzero(curve > cutoff)
                assert bool(found.size) == (p <= LEVEL)
                yield {
                    "section": section,
                    "seed": seed,
                    "feature": kind,
                    "label": label,
                    "file": name,
                    "p": p,
                    "first": int(found[0]) + 1 if found.size else None,
                }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--section", choices=("00", "01", "02"))
    args = parser.parse_args()
    base = ROOT / "input" / "audio"
    sections = [args.section] if args.section else ["00", "01", "02"]
    output = ROOT / "results"
    output.mkdir(exist_ok=True)
    ewma(np.ones(H))
    for section in sections:
        groups = {}
        start = time.perf_counter()
        for path in sorted(base.glob(f"section_{section}_*.wav")):
            key = NAMES.match(path.stem).groups()[1:4]
            groups.setdefault(key, []).append((path.name, extract(path)))
        if sum(len(v) for v in groups.values()) != 402:
            raise ValueError(f"Incomplete section {section}")
        feature_ms = 1000 * (time.perf_counter() - start) / 402
        final = []
        for domain, depth in (("source", 96), ("target", 10)):
            fit = groups[(domain, "train", "normal")][:depth]
            for i, representation in enumerate(("energy", "spectrum")):
                start = time.perf_counter()
                rows = list(evaluate(groups, section, representation, fit, i))
                frame = pd.DataFrame(rows)
                frame["training_domain"] = domain
                frame["feature_wall_ms_per_clip"] = feature_ms
                frame["wall_ms_scoring_and_replay"] = 1000 * (time.perf_counter() - start)
                final.append(frame)
        sample = pd.concat(final, ignore_index=True)
        sample.to_csv(output / f"spectral-{section}.csv", index=False)
        print(
            section,
            sample.assign(found=sample["first"].notna())
            .groupby(["feature", "training_domain", "label"])
            .found.mean()
            .unstack()
            .round(4)
            .to_string(),
            flush=True,
        )


if __name__ == "__main__":
    main()
