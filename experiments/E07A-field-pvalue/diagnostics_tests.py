"""Check whether common stationarity tests select a useful fixed trend."""

import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from download import STATIONS
from replay import source, standardizer
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.stattools import adfuller, kpss

ROOT = Path(__file__).resolve().parent
Q = 0.05


def daily_contiguous(ticks, data):
    observations = pd.Series(data, index=ticks)
    summaries = observations.resample("D")
    daily = summaries.median().where(summaries.count().ge(18))
    indices = np.flatnonzero(daily.notna())
    runs = np.split(indices, np.flatnonzero(np.diff(indices) != 1) + 1)
    span = max(runs, key=len)
    if len(span) < 365:
        raise ValueError("Need at least one year of continuous valid daily medians")
    return daily.iloc[span]


def tests(x):
    values = np.asarray(x)
    with warnings.catch_warnings(record=True) as advisory:
        warnings.simplefilter("always")
        level = kpss(values, regression="c", nlags="auto")
        trend = kpss(values, regression="ct", nlags="auto")
    unit = adfuller(values, regression="ct", autolag="AIC")
    serial = acorr_ljungbox(values - values.mean(), lags=[7, 30], return_df=True)
    return {
        "days": len(x),
        "start": x.index[0],
        "end": x.index[-1],
        "kpss_level": level[1],
        "kpss_trend": trend[1],
        "adf_trend": unit[1],
        "ljung_box_7": serial.loc[7, "lb_pvalue"],
        "ljung_box_30": serial.loc[30, "lb_pvalue"],
        "kpss_bounds_warning": bool(advisory),
        "trend_candidate": level[1] < Q <= trend[1] and unit[1] < Q,
    }


def evaluate(station):
    ticks, water, tide = source(station)
    years, months = ticks.year.to_numpy(), ticks.month.to_numpy()
    training = years <= 2006
    err = water - tide
    center, scale, _ = standardizer(err, months, years, training, True, False)
    for profile, full_signal in (("raw", water), ("tidal", err), ("calendar", (err - center) / scale)):
        daily = daily_contiguous(ticks[training], full_signal[training])
        yield {"station": station, "profile": profile, **tests(daily)}


def compare(diagnostics):
    data = pd.read_csv(ROOT / "results" / "field-replay.csv", dtype={"station": str})
    data = data.loc[data.q.eq(Q) & data.scenario.eq("historical") & data.method.eq("whole")]
    data = data.assign(flag=data["first"].lt(720))
    out = []
    for station in STATIONS:
        row = diagnostics.loc[diagnostics.station.eq(station) & diagnostics.profile.eq("calendar")].iloc[0]
        chosen = "calendar_trend" if row.trend_candidate else "calendar"
        for detector in sorted(data.detector.unique()):
            relevant = data.loc[data.station.eq(station) & data.detector.eq(detector)]
            fractions = relevant.groupby("profile").flag.mean()
            out.append(
                {
                    "station": station,
                    "detector": detector,
                    "chosen": chosen,
                    "chosen_flags": fractions[chosen],
                    "calendar_flags": fractions["calendar"],
                    "calendar_trend_flags": fractions["calendar_trend"],
                }
            )
    return pd.DataFrame(out)


def main():
    diagnostics = pd.DataFrame(row for station in STATIONS for row in evaluate(station))
    comp = compare(diagnostics)
    diagnostics.to_csv(ROOT / "results" / "stationarity-tests.csv", index=False)
    comp.to_csv(ROOT / "results" / "test-driven-selection.csv", index=False)
    print(comp.to_string(index=False))


if __name__ == "__main__":
    main()
