"""Replay compact context-conditioned percentile monitors on industrial forecast errors."""

import time
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "E03-scada-residuals" / "results"
METHODS = ("pooled", "wind", "wind_variability")
H, TAU = 720, 72
LEVELS = (0.025, 0.05, 0.10)
PERCENTILES = np.arange(1, 256) / 256


def train(raw, w, variability, periods):
    global_quantiles = np.quantile(raw, PERCENTILES)
    tables = np.tile(global_quantiles, (3, 10, 1))
    thresholds = np.array([np.median(variability[np.isfinite(variability)])] * 5)
    measured = np.zeros((3, 10), dtype=np.int8)
    for category in range(5):
        in_bin = w == category
        if in_bin.any():
            thresholds[category] = np.median(variability[in_bin])
        if in_bin.sum() >= 200 and len(np.unique(periods[in_bin])) >= 20:
            tables[1, 2 * category : 2 * category + 2] = np.quantile(raw[in_bin], PERCENTILES)
            measured[1, 2 * category : 2 * category + 2] = 1
        tables[2, 2 * category : 2 * category + 2] = tables[1, 2 * category : 2 * category + 2]
        measured[2, 2 * category : 2 * category + 2] = measured[1, 2 * category : 2 * category + 2]
        for sub, mask in enumerate((variability <= thresholds[category], variability > thresholds[category])):
            group = in_bin & mask
            if group.sum() >= 200 and len(np.unique(periods[group])) >= 20:
                tables[2, 2 * category + sub] = np.quantile(raw[group], PERCENTILES)
                measured[2, 2 * category + sub] = 2
    return tables, thresholds, measured


@nb.njit(cache=True)
def rank_series(losses, groups, quantiles):
    n = len(losses)
    result = np.full(n, np.nan)
    for i in range(n):
        value = losses[i]
        if np.isfinite(value):
            result[i] = np.searchsorted(quantiles[groups[i]], value, side="right") / 255
    return result


@nb.njit(cache=True)
def path(values, center, spread):
    result = np.empty(len(values))
    carry = 0.0
    for i, rank in enumerate(values):
        if np.isfinite(rank):
            carry = max(0.0, carry + (rank - center) / spread - 0.10)
        result[i] = carry
    return result


def alternation(residual, middle):
    result = residual.copy()
    result[TAU:] = middle + 1.5 * (result[TAU:] - middle)
    return result


def extremal_probability(values, lag):
    before, after = values[:-lag], values[lag:]
    measured = np.isfinite(before) & np.isfinite(after)
    high = before[measured] > 0.90
    return float((after[measured][high] > 0.90).mean()) if high.any() else None


def read_data(file):
    fields = ["target_year", "healthy_soft", "r_healthy_soft", "lag_wind", "lag_sd"]
    f = pd.read_csv(file, usecols=fields)
    wind = np.searchsorted([4.0, 7.0, 10.0, 13.0], f["lag_wind"].to_numpy(), side="right")
    variability = f["lag_sd"].to_numpy()
    available = f["healthy_soft"].to_numpy() & np.isfinite(f["lag_wind"]) & np.isfinite(variability)
    residual = np.where(available, f["r_healthy_soft"].to_numpy(), np.nan)
    return f["target_year"].to_numpy(), wind, variability, residual


def per_device(file):
    year, wind, var, signed = read_data(file)
    ref = (year == 2020) & np.isfinite(signed)
    positive = np.abs(signed[ref])
    begin = time.perf_counter_ns()
    tables, thresholds, support = train(positive, wind[ref], var[ref], np.flatnonzero(ref) // 24)
    fit_ms = (time.perf_counter_ns() - begin) / 1e6
    experiment = []
    caches = []
    middle = np.nanmedian(signed[ref])
    for method, name in enumerate(METHODS):
        groups = 2 * wind + (var > thresholds[wind])
        ranks = rank_series(positive, groups[ref], tables[method])
        center, spread = float(ranks.mean()), float(ranks.std())
        if spread <= 0:
            raise ValueError(f"Nonvarying rank reference: {file.name}, {name}")
        start = time.perf_counter_ns()
        ranks = rank_series(np.abs(signed[year == 2022]), groups[year == 2022], tables[method])
        _ = path(ranks, center, spread)
        wall_ms_annual = (time.perf_counter_ns() - start) / 1e6
        caches.append(
            {
                "turbine": file.name.removesuffix(".csv.gz"),
                "mode": name,
                "fit_ms_shared": fit_ms,
                "online_8760_ms": wall_ms_annual,
                "table_bytes": tables[method, : (1 if method == 0 else 10)].nbytes,
            }
        )
        for y in (2021, 2022):
            zz = signed[year == y]
            gg = groups[year == y]
            for period in range(len(zz) // H):
                part = slice(period * H, (period + 1) * H)
                original = zz[part]
                active = np.isfinite(original)
                treatment = (False, True) if y == 2022 else (False,)
                for alt in treatment:
                    samples = alternation(original, middle) if alt else original
                    ranks = rank_series(np.abs(samples), gg[part], tables[method])
                    score = path(ranks, center, spread)
                    experiment.append(
                        {
                            "farm": file.name.split("_")[0],
                            "turbine": file.name.removesuffix(".csv.gz"),
                            "method": name,
                            "year": y,
                            "period": period,
                            "altered": alt,
                            "score": score,
                            "maximum": score.max(),
                            "available": int(active.sum()),
                            "fallback": float((support[method, gg[part][active]] < method).mean())
                            if active.any()
                            else None,
                            "tail1": extremal_probability(ranks, 1),
                            "tail6": extremal_probability(ranks, 6),
                            "tail24": extremal_probability(ranks, 24),
                        }
                    )
    return experiment, caches


def score_thresholds(frame):
    development = frame[frame["year"] == 2021]
    rows = []
    for (farm, method), sample in development.groupby(["farm", "method"]):
        ordered = np.sort(sample["maximum"])
        for q in LEVELS:
            rank = int(np.floor((len(ordered) + 1) * q))
            if rank < 1:
                raise ValueError("Empirical level is unresolved in this farm")
            rows.append(
                {"farm": farm, "method": method, "q": q, "threshold": float(ordered[-rank]), "cases": len(ordered)}
            )
    return pd.DataFrame(rows)


def main():
    paths = sorted(DATA.glob("*.csv.gz"))
    assert len(paths) == 20
    # Warm both kernels once before any measurement.
    rank_series(np.array([0.2]), np.array([0]), np.ones((10, 255)))
    path(np.array([0.2]), 0.5, 0.3)
    records, timing = [], []
    for file in paths:
        observations, clocks = per_device(file)
        records.extend(observations)
        timing.extend(clocks)
    frame = pd.DataFrame(records)
    thresholds = score_thresholds(frame)
    comparison = frame.loc[frame["year"].eq(2022)].merge(thresholds, on=["farm", "method"], validate="many_to_many")
    comparison["first"] = [
        int(np.flatnonzero(row.score > row.threshold)[0]) if row.maximum > row.threshold else H
        for row in comparison.itertuples()
    ]
    out = ROOT / "results"
    comparison.drop(columns="score").to_csv(out / "context-rank-replay.csv", index=False)
    thresholds.to_csv(out / "context-rank-thresholds.csv", index=False)
    pd.DataFrame(timing).to_csv(out / "context-rank-runtime.csv", index=False)
    print(
        comparison.assign(found=lambda r: r["first"] < H)
        .groupby(["farm", "method", "q", "altered"])["found"]
        .sum()
        .to_string()
    )


if __name__ == "__main__":
    main()
