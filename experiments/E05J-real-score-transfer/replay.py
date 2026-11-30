"""Chronological replay of a shared period-score rule on real sensors."""

import argparse
import hashlib
import time
from dataclasses import dataclass
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd

from fleetcal.period import empirical_tail as tail_rank
from fleetcal.period import strict_threshold

ROOT = Path(__file__).resolve().parent
BDG = ROOT.parent / "E04E-calendar-seasonality" / "input"
SCADA = ROOT.parent / "E03-scada-residuals" / "results"
CHECKSUMS = {
    "electricity": "b01056f4ceec1992ce019297e674d6d6ecd0240e50a2aaeb6f958c65efdc282d",
    "chilledwater": "8211aaf210379af50cbf7af87579d12414c3500d3e3f4dea725761c93a172bcd",
    "hotwater": "9714f1e803c88f7efe294480e8a32c61317e84edc65ad55ea7e9fc3282e80fce",
    "steam": "ea5956c49ed1d6cc1b611a752b5a9dc3bcd4d45ddcd674e53b3c41661a6d3b9b",
    "water": "cf3474e7d3ca89b7e04674ef80ed6d6248473f5ccd523b1624ad73625d5fb220",
}
N, H, TAU = 2160, 720, 72
Q = (0.005, 0.05, 0.10)
DETECTORS = ("rank_cusum", "ewma", "shewhart")
SPLITS = ("pooled", "corpus", "family", "site_family")


@dataclass(frozen=True)
class Sensor:
    key: str
    family: str
    site: str
    reference: np.ndarray
    reference_hour: np.ndarray
    calibration: tuple
    test: tuple


@dataclass(frozen=True)
class ScoreNorm:
    center: np.ndarray
    spread: np.ndarray
    quantiles: np.ndarray
    rank_center: float
    rank_spread: float


def robust_fit(sample, fallback):
    if not len(sample):
        return fallback
    center = float(np.median(sample))
    quartiles = np.quantile(sample, [0.25, 0.75])
    spread = float(quartiles[1] - quartiles[0])
    return (center, spread) if spread > 1e-12 else (center, fallback[1])


def fit_norm(values, hours, calendar):
    valid = np.isfinite(values)
    sample = values[valid]
    pool = robust_fit(sample, (0.0, max(1e-12, float(sample.std()))))
    centers = np.full(168, pool[0])
    spreads = np.full(168, pool[1])
    if calendar:
        daily = [robust_fit(sample[hours[valid] % 24 == phase], pool) for phase in range(24)]
        for phase in range(168):
            cell = sample[hours[valid] == phase]
            parent = daily[phase % 24]
            centers[phase], spreads[phase] = robust_fit(cell, parent) if len(cell) >= 6 else parent
    absolute = np.abs(sample - centers[hours[valid]]) / spreads[hours[valid]]
    quantiles = np.quantile(absolute, np.arange(1, 256) / 256)
    ranks = np.searchsorted(quantiles, absolute, side="left") / 256
    # Atoms, including a zero meter increment, get a conservative lower rank.
    return ScoreNorm(centers, spreads, quantiles, float(ranks.mean()), max(1e-12, float(ranks.std())))


@nb.njit(cache=True)
def detector_paths(values, quantiles, center, spread):
    paths = np.full((3, len(values)), -np.inf)
    cusum = 0.0
    ewma = 0.0
    for t, value in enumerate(values):
        if not np.isfinite(value):
            continue
        rank = np.searchsorted(quantiles, value) / 256.0
        cusum = max(0.0, cusum + (rank - center) / spread - 0.10)
        ewma = 0.9 * ewma + 0.1 * value
        paths[0, t] = cusum
        paths[1, t] = ewma
        paths[2, t] = value
    return paths


def score(norm, values, hours):
    z = (values - norm.center[hours]) / norm.spread[hours]
    return detector_paths(np.abs(z), norm.quantiles, norm.rank_center, norm.rank_spread)


def interfere(values, center, spread, scenario):
    z = values.copy()
    if scenario == "scale":
        z[TAU:] = center + 1.5 * (z[TAU:] - center)
    elif scenario == "pulse":
        candidates = np.flatnonzero(np.isfinite(z[TAU:]))
        if len(candidates):
            t = TAU + candidates[0]
            z[t] = center + abs(z[t] - center) + 6.0 * spread
    return z


def blocks(year, values, hours, start):
    for begin in range(start, len(values) - H + 1, H):
        window = values[begin : begin + H]
        if np.isfinite(window).sum() >= 0.60 * H:
            yield year, begin, window, hours[begin : begin + H]


def meter_panels(smoke):
    expected = pd.date_range("2016-01-01", "2018-01-01", freq="h", inclusive="left")
    hours = expected.day_of_week.to_numpy() * 24 + expected.hour.to_numpy()
    split = 8784
    for family, digest in CHECKSUMS.items():
        source = BDG / f"{family}_cleaned.csv"
        with source.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(f"Unexpected BDG2 bytes for {family}")
        csv = pd.read_csv(source)
        if not expected.equals(pd.DatetimeIndex(pd.to_datetime(csv.pop("timestamp")))):
            raise ValueError("Unexpected BDG2 time grid")
        used = {}
        for key in sorted(csv):
            site = key.split("_", 1)[0]
            if used.get(site, 0) >= 16:
                continue
            values = csv[key].to_numpy(dtype=float)
            residual = np.diff(values, prepend=np.nan)
            ref = residual[:N]
            if np.isfinite(ref).mean() < 0.80 or np.nanstd(ref) <= 1e-12:
                continue
            cal = tuple(blocks(2016, residual[:split], hours[:split], N))
            if len(cal) < 4:
                continue
            device = Sensor(
                key, family, site, ref, hours[:N], cal, tuple(blocks(2017, residual[split:], hours[split:], 0))
            )
            used[site] = used.get(site, 0) + 1
            yield device
            if smoke and sum(used.values()) == 2:
                break


def wind_panels(smoke):
    used = {}
    for source in sorted(SCADA.glob("*.csv.gz")):
        key = source.name.removesuffix(".csv.gz")
        site = key.split("_", 1)[0]
        if smoke and used.get(site, 0) >= 2:
            continue
        data = pd.read_csv(source, usecols=["target_year", "healthy_soft", "r_healthy_soft"])
        per_year = {}
        for year in (2020, 2021, 2022):
            f = data[data.target_year == year]
            expected = pd.date_range(f"{year}-01-01", f"{year + 1}-01-01", freq="h", inclusive="left")
            if len(expected) != len(f):
                raise ValueError(f"{key}: incomplete calendar grid in {year}")
            values = f.r_healthy_soft.where(f.healthy_soft).to_numpy()
            per_year[year] = values, expected.day_of_week.to_numpy() * 24 + expected.hour.to_numpy()
        values, hours = per_year[2020]
        used[site] = used.get(site, 0) + 1
        cal = (*blocks(2020, values, hours, N), *blocks(2021, *per_year[2021], 0))
        yield Sensor(key, "wind_power", site, values[:N], hours[:N], cal, tuple(blocks(2022, *per_year[2022], 0)))


def bank_key(pool, sensor, profile, detector):
    corpus = "SCADA" if sensor.family == "wind_power" else "BDG2"
    group = {
        "pooled": "all",
        "corpus": corpus,
        "family": sensor.family,
        "site_family": (sensor.site, sensor.family),
    }[pool]
    return pool, group, profile, detector


def calibrate(panels):
    norms, buckets = {}, {}
    for device in panels:
        for profile in ("constant", "calendar"):
            norm = fit_norm(device.reference, device.reference_hour, profile == "calendar")
            norms[device.family, device.key, profile] = norm
            maxima = np.array([score(norm, x, h).max(axis=1) for _, _, x, h in device.calibration])
            for detector, values in zip(DETECTORS, maxima.T, strict=True):
                for pool in SPLITS:
                    buckets.setdefault(bank_key(pool, device, profile, detector), []).extend(values)
    return norms, {key: np.sort(values) for key, values in buckets.items()}


def replay(panels, norms, banks):
    for device in panels:
        fixed = norms[device.family, device.key, "constant"]
        for profile in ("constant", "calendar"):
            norm = norms[device.family, device.key, profile]
            for year, begin, values, hours in device.test:
                for scenario in ("historical", "scale", "pulse"):
                    changed = interfere(values, fixed.center[0], fixed.spread[0], scenario)
                    paths = score(norm, changed, hours)
                    for detector, path in zip(DETECTORS, paths, strict=True):
                        maximum = path.max()
                        for pool in SPLITS:
                            bank = banks[bank_key(pool, device, profile, detector)]
                            p = tail_rank(bank, maximum)
                            for q in Q:
                                limit = strict_threshold(bank, q)
                                if np.isfinite(limit):
                                    hits = np.flatnonzero(path > limit)
                                    first = int(hits[0]) if hits.size else H
                                    assert (first < H) == (p <= q)
                                else:
                                    first = None
                                yield {
                                    "family": device.family,
                                    "site": device.site,
                                    "device": device.key,
                                    "begin": begin,
                                    "year": year,
                                    "profile": profile,
                                    "detector": detector,
                                    "scenario": scenario,
                                    "pool": pool,
                                    "q": q,
                                    "bank": len(bank),
                                    "p": p,
                                    "first": first,
                                    "hours": int(np.isfinite(values).sum()),
                                }


@nb.njit(cache=True)
def time_kernel(values, wrapped, threshold, detector):
    out = np.zeros(values.shape[1])
    for col in range(values.shape[1]):
        state = 0.0
        hit = 0.0
        maximum = -np.inf
        for t in range(values.shape[0]):
            x = values[t, col]
            if detector == 0:
                state = max(0.0, state + x - 0.1)
            elif detector == 1:
                state = 0.9 * state + 0.1 * x
            else:
                state = x
            test_score = state
            if wrapped:
                maximum = max(maximum, state)
                test_score = maximum
            if test_score > threshold:
                hit = 1.0
        out[col] = state + hit
    return out


def runtime(device):
    values = device.reference[np.isfinite(device.reference)]
    magnitudes = np.abs(values - np.median(values)) / max(float(np.std(values)), 1e-12)
    for count in (1, 100, 1000):
        samples = np.asfortranarray(np.tile(magnitudes[:H, None], (1, count)))
        for detector_index, name in enumerate(DETECTORS):
            for mode in (False, True):
                time_kernel(samples, mode, 6.0, detector_index)
            repeats = 11
            cycles = {1: 16384, 100: 512, 1000: 64}[count]
            for iteration in range(repeats):
                for mode in (bool(iteration % 2), not bool(iteration % 2)):
                    wall, cpu = time.perf_counter_ns(), time.process_time_ns()
                    for _ in range(cycles):
                        time_kernel(samples, mode, 6.0, detector_index)
                    yield (
                        count,
                        name,
                        mode,
                        iteration,
                        cycles,
                        time.perf_counter_ns() - wall,
                        time.process_time_ns() - cpu,
                    )


def check_rank():
    scores = np.array([-6.0, 1.0, 1.0, 2.0, 8.0, 9.0])
    for x in (-10.0, -6.0, 1.0, 1.5, 9.0, 10.0):
        original = tail_rank(scores, x)
        assert original == tail_rank(3 * scores + 2, 3 * x + 2)
        for level in (0.005, 1 / 7, 0.3, 0.4, 0.5, 0.999):
            assert (x > strict_threshold(scores, level)) == (original <= level)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    check_rank()
    datasets = [*wind_panels(args.smoke), *meter_panels(args.smoke)]
    start = time.perf_counter_ns()
    norms, banks = calibrate(datasets)
    elapsed = (time.perf_counter_ns() - start) / 1e6
    rows = pd.DataFrame(replay(datasets, norms, banks))
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    prefix = "smoke-" if args.smoke else ""
    rows.to_csv(out / f"{prefix}replay.csv", index=False)
    clocks = pd.DataFrame(
        runtime(datasets[0]), columns=["K", "detector", "wrapped", "run", "cycles", "wall_ns", "cpu_ns"]
    )
    clocks.to_csv(out / f"{prefix}runtime.csv", index=False)
    print(f"{len(datasets)} sensors, {len(rows)} rows, total calibration wall ms {elapsed:.1f}", flush=True)


if __name__ == "__main__":
    main()
