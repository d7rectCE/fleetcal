"""Summarize residuals on the reference and development years."""

import numpy as np
import pandas as pd

LAGS = (1, 6, 24, 72, 168, 336)


def safe_corr(left, right, min_pairs=50):
    pairs = np.isfinite(left) & np.isfinite(right)
    x, y = left[pairs], right[pairs]
    if len(x) < min_pairs or x.std() == 0 or y.std() == 0:
        return np.nan
    return float(np.corrcoef(x, y)[0, 1])


def describe_signal(series):
    values = series.to_numpy()
    finite = values[np.isfinite(values)]
    if len(finite) < 100:
        return {"n": len(finite)}
    q01, q05, median, q95, q99 = np.quantile(finite, [0.01, 0.05, 0.50, 0.95, 0.99])
    per_month = series.groupby(series.index.month).agg(["count", "std"])
    spread = per_month.loc[per_month["count"] >= 100, "std"].dropna()
    return {
        "n": len(finite),
        "mean": float(finite.mean()),
        "sd": float(finite.std(ddof=1)),
        "q01": q01,
        "q05": q05,
        "median": median,
        "q95": q95,
        "q99": q99,
        "outer_to_inner_span": (q99 - q01) / (q95 - q05) if q95 > q05 else np.nan,
        "month_sd_ratio": spread.max() / spread.min() if len(spread) and spread.min() > 0 else np.nan,
        **{f"acf_{lag}h": safe_corr(values[:-lag], values[lag:]) for lag in LAGS},
    }


def phase(index, period):
    hours = index.hour.to_numpy()
    return hours if period == 24 else hours + 24 * index.dayofweek.to_numpy()


def cycle_keys(index, period):
    cycle = index.normalize()
    if period == 168:
        cycle = cycle - pd.to_timedelta(index.dayofweek, unit="D")
    return cycle


def supported_cycles(series, period):
    cycle = cycle_keys(series.index, period)
    group = series.groupby(cycle).agg(["size", "count"])
    eligible = (group["size"] == period) & (group["count"] >= np.ceil(0.95 * period))
    return group.index[eligible]


def calendar_support(series, period):
    index = series.index
    cycles = supported_cycles(series, period)
    counts = series.groupby(phase(index, period)).count().reindex(range(period), fill_value=0)
    return len(cycles), int(counts.min())


def seasonal_scores(reference, develop):
    supports = {}
    rows = []
    baseline = reference.mean()
    for name, period in [("daily", 24), ("weekly", 168)]:
        cycles, min_phase = calendar_support(reference, period)
        supports[name] = {"cycles": cycles, "min_phase": min_phase}
        if cycles < 3 or min_phase < 3:
            continue
        fit = reference.groupby(phase(reference.index, period)).mean()
        predicted = fit.reindex(phase(develop.index, period)).to_numpy()
        for quarter in range(1, 5):
            segment = develop.loc[develop.index.quarter == quarter]
            validation = supported_cycles(segment, period)
            if len(validation) < 3:
                continue
            mask = cycle_keys(develop.index, period).isin(validation) & develop.notna()
            base = float(np.abs(develop.loc[mask] - baseline).mean())
            score = float(np.abs(develop.loc[mask] - predicted[mask]).mean())
            rows.append(
                {
                    "quarter": quarter,
                    "method": name,
                    "mae": score,
                    "constant_mae": base,
                    "improvement": (base - score) / base if base > 0 else np.nan,
                    "development_cycles": len(validation),
                    "n": int(mask.sum()),
                }
            )
    return supports, rows
