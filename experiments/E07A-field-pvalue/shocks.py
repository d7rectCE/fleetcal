"""Compare post-storm recovery against earlier events with an external trigger."""

import argparse
import hashlib
import json
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from download import INPUT
from replay import source

from fleetcal.period import empirical_tail

ROOT = Path(__file__).resolve().parent
TRACKS = INPUT / "hurdat2-1851-2025-092326.txt"
TRACK_SHA256 = "75202780ce56c8458f16fbef5fb8a026b99b00878dbb95c458211b3e6ef125b4"
STATIONS = {"8518750": (40.70, -74.01), "8724580": (24.56, -81.81)}
H, STABLE = 168, 12


@dataclass(frozen=True)
class Exposure:
    identifier: str
    name: str
    start: pd.Timestamp
    end: pd.Timestamp
    nearest_km: float
    local_wind_kt: float


def coordinate(token):
    return float(token[:-1]) * (-1 if token[-1] in "SW" else 1)


def storms(first_year):
    systems = {}
    current = ""
    payload = TRACKS.read_bytes()
    if hashlib.sha256(payload).hexdigest() != TRACK_SHA256:
        raise ValueError("HURDAT2 bytes disagree with the pinned release")
    for line in payload.decode("ascii").splitlines():
        fields = [part.strip() for part in line.split(",")]
        if fields[0].startswith("AL"):
            current = fields[0]
            if int(current[-4:]) >= first_year:
                systems[current] = (fields[1], [])
        elif current in systems:
            date = pd.to_datetime(fields[0] + fields[1], format="%Y%m%d%H%M", utc=True)
            systems[current][1].append((date, coordinate(fields[4]), coordinate(fields[5]), int(fields[6])))
    return systems


def distance(origin, lat, lon):
    p0, p1 = map(math.radians, (origin[0], lat))
    difference = math.radians(lon - origin[1])
    h = math.sin((p1 - p0) / 2) ** 2 + math.cos(p0) * math.cos(p1) * math.sin(difference / 2) ** 2
    return 12742 * math.asin(math.sqrt(min(1.0, h)))


def exposures(origin, systems):
    result = []
    for identifier, (name, fixes) in systems.items():
        near = [(t, distance(origin, y, x), wind) for t, y, x, wind in fixes if wind >= 34]
        upcoming = [row for row in near if row[1] <= 350]
        if len(upcoming) >= 2:
            result.append(
                Exposure(
                    identifier,
                    name,
                    upcoming[0][0].floor("h"),
                    upcoming[-1][0].ceil("h") + pd.Timedelta(hours=6),
                    min(row[1] for row in upcoming),
                    max(row[2] for row in upcoming),
                )
            )
    return sorted(result, key=lambda s: s.start)


def span(signal, start, stop):
    ticks = pd.date_range(start, stop, freq="h", inclusive="left")
    return signal.reindex(ticks).to_numpy()


def metrics(post, baseline, sigma, peak):
    deviation = np.abs(post - baseline)
    complete = bool(np.isfinite(post).all())
    duration = None
    if complete:
        inside = (deviation <= 2 * sigma).astype(int)
        run = np.flatnonzero(np.convolve(inside, np.ones(STABLE, dtype=int), mode="valid") == STABLE)
        duration = int(run[0]) if run.size else H + 1
    return {
        "mean_sigma": float(np.nanmean(deviation) / sigma),
        "mean_to_peak": float(np.nanmean(deviation) / max(peak, 0.10)),
        "hours_until_return": duration,
        "fully_observed": complete,
        **{
            f"day_{i + 1}": float(value) for i, value in enumerate(np.nanmean(deviation.reshape(7, 24), axis=1) / sigma)
        },
    }


def analyze(station, events, first_year):
    ticks, observed, tide = source(station, first_year)
    residual = pd.Series(observed - tide, index=ticks)
    for storm in events:
        pre_start = storm.start - pd.Timedelta(days=10)
        post_end = storm.end + pd.Timedelta(hours=H)
        start = {
            "station": station,
            "id": storm.identifier,
            "name": storm.name,
            "start": storm.start,
            "end": storm.end,
            "wind": storm.local_wind_kt,
            "distance": storm.nearest_km,
        }
        overlap = any(
            other.identifier != storm.identifier and other.start < post_end and other.end > pre_start
            for other in events
        )
        pre = span(residual, pre_start, storm.start - pd.Timedelta(days=2))
        during = span(residual, storm.start, storm.end)
        post = span(residual, storm.end, post_end)
        coverage = min(np.isfinite(x).mean() for x in (pre, during, post))
        if overlap or coverage < 0.90:
            yield {**start, "status": "overlap" if overlap else "coverage", "coverage": coverage}
            continue
        center = float(np.nanmedian(pre))
        spread = max(0.03, 1.4826 * float(np.nanmedian(np.abs(pre - center))))
        peak = float(np.nanmax(np.abs(during - center)))
        count = float(np.isfinite(post).mean())
        for scenario, shift in (("historical", 0.0), ("persistent20cm", 0.20)):
            yield {
                **start,
                "status": "available",
                "coverage": coverage,
                "post_coverage": count,
                "scenario": scenario,
                "pre_level_m": center,
                "pre_scale_m": spread,
                "peak_m": peak,
                "visible_shock": peak >= max(0.1, 3 * spread),
                **metrics(post + shift, center, spread, peak),
            }


def fit_curves(events):
    daily = [f"day_{i}" for i in range(1, 8)]
    out = events.copy()
    completed = out.end + pd.Timedelta(hours=H)
    history = out.loc[out.status.eq("available") & completed.dt.year.lt(1993) & out.scenario.eq("historical")]
    for station, group in history.groupby("station"):
        if len(group) >= 3:
            profile = group[daily].median().to_numpy()
            use = out.station.eq(station) & out.status.eq("available")
            values = out.loc[use, daily].to_numpy()
            out.loc[use, "curve_excess"] = np.maximum(values - profile, 0).mean(axis=1)
    return out


def compare(events, extended):
    qualified = events.loc[events.status.eq("available")]
    completed = qualified.end + pd.Timedelta(hours=H)
    past = qualified.loc[completed.dt.year.lt(2016) & qualified.scenario.eq("historical")]
    test = qualified.loc[qualified.start.dt.year.ge(2016)]
    for record in test.itertuples():
        local = past.loc[past.station.eq(record.station)]
        match = local.loc[local.wind.ge(64).eq(record.wind >= 64)]
        variants = {"same_site": local, "wind_band": match}
        if extended:
            variants["same_site_since1993"] = local.loc[local.start.dt.year.ge(1993)]
        for variant, comparison in variants.items():
            scores = ["mean_sigma", "mean_to_peak", "hours_until_return"]
            if variant == "same_site_since1993" and "curve_excess" in comparison:
                scores.append("curve_excess")
            for score in scores:
                ref = np.sort(comparison[score].dropna().to_numpy())
                observed = getattr(record, score)
                tail = empirical_tail(ref, observed) if len(ref) and pd.notna(observed) else None
                for q in (0.05, 0.10):
                    resolution = 1 / (len(ref) + 1) <= q
                    ceiling = score == "hours_until_return" and empirical_tail(ref, H + 1) > q
                    resolved = bool(pd.notna(tail) and resolution and not ceiling)
                    yield {
                        "station": record.station,
                        "storm": record.id,
                        "name": record.name,
                        "scenario": record.scenario,
                        "strategy": variant,
                        "score": score,
                        "q": q,
                        "bank_size": len(ref),
                        "rank_resolution": resolution,
                        "censored_at_score_ceiling": ceiling,
                        "supported": resolved,
                        "tail": tail,
                        "crossing": resolved and tail <= q,
                    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extended", action="store_true")
    args = parser.parse_args()
    if args.extended and json.loads((INPUT / "manifest-early.json").read_text(encoding="utf8"))["errors"]:
        raise ValueError("Complete early NOAA data acquisition before the extended calculation")
    first_year = 1980 if args.extended else 2000
    systems = storms(first_year)
    assert len(systems) > 300
    rows = [
        row
        for station, location in STATIONS.items()
        for row in analyze(station, exposures(location, systems), first_year)
    ]
    events = pd.DataFrame(rows)
    suffix = "-extended" if args.extended else ""
    if args.extended:
        events = fit_curves(events)
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    events.to_csv(out / f"shock-recovery-events{suffix}.csv", index=False)
    comparisons = pd.DataFrame(compare(events, args.extended))
    comparisons.to_csv(out / f"shock-recovery-ranks{suffix}.csv", index=False)
    print(events.assign(year=events.start.dt.year).groupby(["station", "status"]).year.count().to_string())
    print(comparisons.groupby(["station", "strategy", "q"]).supported.mean().round(3).to_string())


if __name__ == "__main__":
    main()
