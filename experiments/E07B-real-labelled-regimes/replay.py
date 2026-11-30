"""Calibrate scores on labelled normal and anomalous acoustic runs of real gearboxes."""

import argparse
import re
import time
import wave
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import ks_2samp

from fleetcal.period import empirical_tail, strict_threshold

ROOT = Path(__file__).resolve().parent
NAMES = re.compile(r"section_(0[012])_(source|target)_(train|test)_(normal|anomaly)_(\d+)")
FEATURES = ("log_energy", "log_band_ratio")
SCORES = ("ewma_absolute", "two_sided_cusum", "ks20")
LEVELS = (0.05, 0.10)
H = 100


def extract(file):
    with wave.open(str(file), "rb") as source:
        if (source.getnchannels(), source.getsampwidth(), source.getframerate(), source.getnframes()) != (
            1,
            2,
            16000,
            160000,
        ):
            raise ValueError(f"Unexpected WAV format: {file.name}")
        x = np.frombuffer(source.readframes(160000), dtype="<i2").astype(float).reshape(H, -1) / 32768
    energy = np.log(np.maximum(np.mean(x * x, axis=1), 1e-14))
    f = np.fft.rfftfreq(x.shape[1], 1 / 16000)
    psd = np.abs(np.fft.rfft(x * np.hanning(x.shape[1]), axis=1)) ** 2
    low = psd[:, (f >= 100) & (f < 1000)].sum(axis=1)
    high = psd[:, (f >= 1000) & (f <= 4000)].sum(axis=1)
    ratio = np.log(np.maximum(high, 1e-14) / np.maximum(low, 1e-14))
    return np.stack((energy, ratio))


def read(sections):
    tables = {}
    for file in sorted((ROOT / "input" / "audio").glob("*.wav")):
        info = NAMES.match(file.stem)
        if info is None:
            raise ValueError(f"Unrecognized dataset label: {file.name}")
        key = info.groups()[:4]
        if key[0] not in sections:
            continue
        tables.setdefault(key, []).append((file.name, extract(file)))
    if len(tables) != 6 * len(sections) or sum(len(v) for v in tables.values()) != 402 * len(sections):
        raise ValueError("The frozen section/label input is incomplete")
    return tables


def detector_paths(values, reference):
    nominal_low, center, nominal_high = np.quantile(reference, [0.25, 0.5, 0.75])
    spread = max(nominal_high - nominal_low, 1e-12)
    z = (values - center) / spread
    paths = np.full((3, H), -np.inf)
    e, up, down = 0.0, 0.0, 0.0
    for t, datum in enumerate(z):
        e = 0.9 * e + 0.1 * abs(datum)
        up = max(0.0, up + datum - 0.25)
        down = max(0.0, down - datum - 0.25)
        paths[0, t], paths[1, t] = e, max(up, down)
    for stop in range(20, H + 1, 20):
        paths[2, stop - 1] = ks_2samp(reference, values[stop - 20 : stop], method="asymp").statistic
    return paths


def paths_for(table, reference, section):
    result = {}
    for key, entries in table.items():
        if key[0] != section:
            continue
        domain, source, label = key[1:]
        if source == "train" and domain == "source":
            entries = entries[96:]
        result[domain, source, label] = [
            (name, np.array([detector_paths(x, r) for x, r in zip(features, reference, strict=True)]))
            for name, features in entries
        ]
    return result


def bank(clips):
    return np.sort(np.stack([x.max(axis=2) for _, x in clips]), axis=0)


def evaluate(section, policy, tests, ordered, seed):
    powers = []
    for (domain, label), clips in tests.items():
        for file, path_set in clips:
            for i, j in product(range(len(FEATURES)), range(len(SCORES))):
                curve = path_set[i, j]
                ref = ordered[:, i, j]
                p = empirical_tail(ref, curve.max())
                for q in LEVELS:
                    threshold = strict_threshold(ref, q)
                    hits = np.flatnonzero(curve > threshold)
                    assert bool(hits.size) == (p <= q)
                    powers.append(
                        {
                            "section": section,
                            "policy": policy,
                            "domain": domain,
                            "label": label,
                            "file": file,
                            "split_seed": seed,
                            "feature": FEATURES[i],
                            "detector": SCORES[j],
                            "bank": len(ref),
                            "q": q,
                            "p": p,
                            "supported": np.isfinite(threshold),
                            "first": int(hits[0]) + 1 if len(hits) else None,
                        }
                    )
    return powers


def experiments(table, section):
    train = np.stack([sound for _, sound in table[section, "source", "train", "normal"][:96]])
    # Use a fixed arithmetic sample of 960 time frames per feature for the KS reference.
    reference = np.swapaxes(train, 0, 1).reshape(len(FEATURES), -1)[:, ::10]
    curves = paths_for(table, reference, section)
    source_only = bank(curves["source", "train", "normal"])
    tests = {
        (domain, label): curves[domain, "test", label]
        for domain, label in product(("source", "target"), ("normal", "anomaly"))
    }
    yield from evaluate(section, "source_bank", tests, source_only, 0)
    desired = {key: value for key, value in tests.items() if key[0] == "target"}
    initial = curves["target", "train", "normal"]
    yield from evaluate(section, "target10", desired, bank(initial), 0)
    labelled = desired["target", "normal"]
    for start in range(202611212101, 202611212165):
        order = np.random.default_rng(start).permutation(len(labelled))
        for count in (19, 39):
            ref = [labelled[i] for i in order[:count]]
            subset = {**desired, ("target", "normal"): [labelled[i] for i in order[count:]]}
            yield from evaluate(section, f"target{count}", subset, bank(ref), start)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--section", choices=("00", "01", "02"))
    args = parser.parse_args()
    sections = (args.section,) if args.section else ("00", "01", "02")
    start = time.perf_counter()
    table = read(sections)
    elapsed = time.perf_counter() - start
    output = ROOT / "results"
    output.mkdir(exist_ok=True)
    for section in sections:
        start = time.perf_counter()
        frame = pd.DataFrame(experiments(table, section))
        frame.to_csv(output / f"section-{section}.csv", index=False)
        print(f"{section}: {len(frame)} paired outcomes in {time.perf_counter() - start:.2f}s", flush=True)
    print(f"Audio and features: {elapsed:.2f}s", flush=True)


if __name__ == "__main__":
    main()
