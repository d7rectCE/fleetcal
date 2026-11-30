"""Replay separate training lengths and horizons on real sensor histories."""

import hashlib
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd
from replay import BDG, CHECKSUMS, SCADA, robust_fit

from fleetcal.period import empirical_tail, strict_threshold

ROOT = Path(__file__).resolve().parent
N_GRID = (720, 1440, 2160, 2208, 4320)
H_GRID = (720, 1440, 2160, 2184, 2208)
ANCHOR = 4320


@dataclass(frozen=True)
class RawSensor:
    device: str
    family: str
    site: str
    fitting: tuple
    calibration: tuple
    testing: tuple


def phases(times):
    return times.day_of_week.to_numpy() * 24 + times.hour.to_numpy()


def meters():
    times = pd.date_range("2016-01-01", "2018-01-01", freq="h", inclusive="left")
    phase = phases(times)
    for family, digest in CHECKSUMS.items():
        path = BDG / f"{family}_cleaned.csv"
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(f"Bad BDG2 integrity for {family}")
        table = pd.read_csv(path)
        if not times.equals(pd.DatetimeIndex(pd.to_datetime(table.pop("timestamp")))):
            raise ValueError(f"Bad BDG2 calendar for {family}")
        found = defaultdict(int)
        for key in sorted(table):
            site = key.split("_", 1)[0]
            if found[site] >= 8:
                continue
            x = np.diff(table[key].to_numpy(dtype=float), prepend=np.nan)
            ref = x[:ANCHOR]
            if np.isfinite(ref).mean() < 0.80 or np.nanstd(ref) <= 1e-12:
                continue
            found[site] += 1
            yield RawSensor(
                key,
                family,
                site,
                (ref, phase[:ANCHOR]),
                ((x[ANCHOR:8784], phase[ANCHOR:8784]),),
                (x[8784:], phase[8784:]),
            )


def turbines():
    for path in sorted(SCADA.glob("*.csv.gz")):
        key = path.name.removesuffix(".csv.gz")
        source = pd.read_csv(path, usecols=["target_year", "healthy_soft", "r_healthy_soft"])
        raw = {}
        for year in (2020, 2021, 2022):
            frame = source.loc[source.target_year.eq(year)]
            grid = pd.date_range(f"{year}-01-01", f"{year + 1}-01-01", freq="h", inclusive="left")
            if len(grid) != len(frame):
                raise ValueError(f"Bad SCADA calendar for {key}")
            raw[year] = frame.r_healthy_soft.where(frame.healthy_soft).to_numpy(), phases(grid)
        x, phase = raw[2020]
        yield RawSensor(
            key,
            "wind_power",
            key.split("_")[0],
            (x[:ANCHOR], phase[:ANCHOR]),
            ((x[ANCHOR:], phase[ANCHOR:]), raw[2021]),
            raw[2022],
        )


def profile(values, hours, use_calendar):
    valid = np.isfinite(values)
    sample = values[valid]
    n = len(values)
    if valid.mean() < 0.60 or float(sample.std()) <= 1e-12:
        return None
    locations = np.full(168, np.median(sample))
    scales = np.full(168, np.std(sample))
    common = robust_fit(sample, (locations[0], scales[0]))
    locations[:], scales[:] = common
    if not use_calendar:
        return locations, scales, "constant"
    before_first_week = int((-hours[0]) % 168)
    use_week = (n - before_first_week) // 168 >= 8
    daily = [robust_fit(sample[hours[valid] % 24 == hour], common) for hour in range(24)]
    support = 0
    for t in range(168):
        parent = daily[t % 24]
        selection = sample[hours[valid] == t]
        weekly_cell = use_week and len(selection) >= 6
        locations[t], scales[t] = robust_fit(selection, parent) if weekly_cell else parent
        support += int(weekly_cell)
    return locations, scales, f"week_cells_{support}" if support else "daily"


@nb.njit(cache=True)
def ewma_maxima(normalized, horizon):
    peaks = np.full(len(normalized) // horizon, np.nan)
    for i in range(len(peaks)):
        value = 0.0
        best = 0.0
        count = 0
        for t in range(i * horizon, (i + 1) * horizon):
            observation = normalized[t]
            if np.isfinite(observation):
                count += 1
                value = 0.9 * value + 0.1 * observation
                best = max(best, value)
        if count >= 0.60 * horizon:
            peaks[i] = best
    return peaks


def standardize(values, hours, norm):
    location, scale, _ = norm
    return np.abs((values - location[hours]) / scale[hours])


def calibrate(datasets):
    fit, banks = {}, defaultdict(list)
    for sensor in datasets:
        for n in N_GRID:
            ref, phase = sensor.fitting
            for seasonal in (False, True):
                norm = profile(ref[-n:], phase[-n:], seasonal)
                if norm is None:
                    continue
                fit[sensor.device, sensor.family, n, seasonal] = norm
                source = [standardize(x, hour, norm) for x, hour in sensor.calibration]
                for h in H_GRID:
                    for normalized in source:
                        maxima = ewma_maxima(normalized, h)
                        valid = maxima[np.isfinite(maxima)].tolist()
                        banks[(sensor.family, "", n, seasonal, h)].extend(valid)
                        banks[(sensor.family, sensor.site, n, seasonal, h)].extend(valid)
    return fit, {k: np.sort(v) for k, v in banks.items()}


def evaluate(datasets, fit, banks):
    for sensor in datasets:
        for n in N_GRID:
            for seasonal in (False, True):
                norm = fit.get((sensor.device, sensor.family, n, seasonal))
                for h in H_GRID:
                    base = {
                        "device": sensor.device,
                        "family": sensor.family,
                        "site": sensor.site,
                        "N": n,
                        "H": h,
                        "calendar": seasonal,
                        "profile": norm[2] if norm is not None else "unsupported_reference",
                    }
                    if norm is None:
                        yield {**base, "pool": "none", "window": None, "q": None, "bank": None, "result": "no_fit"}
                        continue
                    maxima = ewma_maxima(standardize(*sensor.testing, norm), h)
                    for site in ("", sensor.site):
                        data = banks[(sensor.family, site, n, seasonal, h)]
                        for q in sorted({0.05, 0.05 * h / 720}):
                            cutoff = strict_threshold(data, q)
                            for block, maximum in enumerate(maxima):
                                if not np.isfinite(maximum):
                                    status, tail = "no_observations", None
                                elif not np.isfinite(cutoff):
                                    status, tail = "no_resolution", empirical_tail(data, maximum) if len(data) else None
                                else:
                                    status, tail = (
                                        ("alarm" if maximum > cutoff else "quiet"),
                                        empirical_tail(data, maximum),
                                    )
                                yield {
                                    **base,
                                    "pool": "site" if site else "family",
                                    "window": block,
                                    "q": q,
                                    "bank": len(data),
                                    "result": status,
                                    "tail": tail,
                                }


def main():
    data = [*meters(), *turbines()]
    fit, banks = calibrate(data)
    results = pd.DataFrame(evaluate(data, fit, banks))
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    results.to_csv(out / "real-horizons.csv", index=False)
    print("Sensors:", len(data), "fits:", len(fit), "rows:", len(results), flush=True)


if __name__ == "__main__":
    main()
