"""Chronological rolling banks and their response to persistent shifts in real gauge data."""

from pathlib import Path

import numpy as np
import pandas as pd
from download import STATIONS
from replay import H, blocks, paths, robust, source, standardizer, warm

from fleetcal.period import empirical_tail, strict_threshold

ROOT = Path(__file__).resolve().parent
Q = 0.05
BEGIN = pd.Timestamp("2019-01-01", tz="UTC")
AFTER_24_MONTHS = pd.Timestamp("2021-01-01", tz="UTC")


def series(station):
    ticks, water, tides = source(station)
    years, months = ticks.year.to_numpy(), ticks.month.to_numpy()
    residual = water - tides
    location, scale, _ = standardizer(residual, months, years, years <= 2006, True, False)
    frozen = (residual - location) / scale
    _, iqr = robust(residual[years <= 2006])
    history = (years >= 2007) & (years < 2016)
    test = years >= 2016
    trajectory = [(date, paths(block).max(axis=1)[:2]) for date, block in blocks(frozen[history], ticks[history])]
    scale_test = scale[test]
    days = (ticks[test] - BEGIN).total_seconds().to_numpy() / 86400
    base = frozen[test]
    deltas = {
        "historical": np.zeros(len(days)),
        "step_persistent": 0.75 * iqr * (days >= 0),
        "ramp_persistent": 0.75 * iqr * np.clip(days / (AFTER_24_MONTHS - BEGIN).days, 0, 1),
    }
    for label, delta in deltas.items():
        yield (
            label,
            (
                trajectory,
                [
                    (date, paths(block).max(axis=1)[:2])
                    for date, block in blocks(base + delta / scale_test, ticks[test])
                ],
            ),
        )


def evaluate(station):
    for scenario, (training, future) in series(station):
        bank = np.sort(np.array([row for _, row in training]), axis=0)
        grown = list(training)
        for anchor, maximum in future:
            if anchor < BEGIN:
                relative = "overlap_start" if anchor + pd.Timedelta(hours=H) > BEGIN else "before"
            elif anchor < BEGIN + pd.DateOffset(years=1):
                relative = "first_12m"
            elif anchor < AFTER_24_MONTHS:
                relative = "second_12m"
            else:
                relative = "later"
            minimum_age = pd.Timedelta(hours=2 * H)
            eligible = [(d, x) for d, x in grown if anchor - d >= minimum_age]
            phased = [x for d, x in eligible if warm(d.month) == warm(anchor.month)]
            candidates = {
                "fixed": bank,
                "recent24": np.sort(np.array([x for _, x in eligible[-24:]]).reshape(-1, 2), axis=0),
                "recent60": np.sort(np.array([x for _, x in eligible[-60:]]).reshape(-1, 2), axis=0),
                "recent_phase24": np.sort(np.array(phased[-24:]).reshape(-1, 2), axis=0),
            }
            for name, reference in candidates.items():
                for i, detector in enumerate(("cusum", "ewma")):
                    ref = reference[:, i]
                    p = empirical_tail(ref, maximum[i])
                    cutoff = strict_threshold(ref, Q)
                    yield {
                        "station": station,
                        "anchor": anchor,
                        "scenario": scenario,
                        "strategy": name,
                        "detector": detector,
                        "bank": len(ref),
                        "tail": p,
                        "alarm": p <= Q,
                        "supported": bool(np.isfinite(cutoff)),
                        "year_after_change": relative,
                        "period_after_change": "before"
                        if anchor < BEGIN
                        else ("first_24m" if anchor < AFTER_24_MONTHS else "later"),
                    }
            grown.append((anchor, maximum))


def main():
    results = pd.DataFrame(row for station in STATIONS for row in evaluate(station))
    results.to_csv(ROOT / "results" / "rolling-bank.csv", index=False)
    print(
        results.groupby(["detector", "strategy", "scenario", "period_after_change"]).alarm.mean().round(4).to_string()
    )


if __name__ == "__main__":
    main()
