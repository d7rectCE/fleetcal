"""Load forward SCADA releases with the fixed E03 predictor and E24 event rules."""

import argparse
import json
import sys
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

import numpy as np
import pandas as pd
from cumulative_export import reconstruct

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E24-wind-logged-windows"))
from events import COLUMNS, E03, collect

# isort: split
from download import digest
from scada import (
    POWER,
    POWER_FEATURES,
    TIME,
    WIND,
    fit_ridge_spline,
    hourly_telemetry,
    member_index,
    predict_ridge_spline,
    prepare_features,
    read_member,
    status_intervals,
)

PREDICTION = "prediction_healthy_soft_ridge_spline"


def load_manifest(folder):
    return json.loads((folder / "archives.json").read_text(encoding="utf-8"))


def hourly_index(year, end_year):
    return pd.date_range(
        pd.Timestamp(year, 1, 1, tz="UTC"),
        pd.Timestamp(end_year, 1, 1, tz="UTC"),
        freq="h",
        inclusive="left",
    ).as_unit("ns")


def load_frozen_forecast(farm, turbine):
    path = E03 / "results" / f"{farm}_{turbine:02d}.csv.gz"
    columns = ["utc_hour", "power_pu", PREDICTION, "healthy_soft", "healthy_strict", *POWER_FEATURES]
    raw = pd.read_csv(path, usecols=columns, parse_dates=["utc_hour"], index_col="utc_hour")
    if not raw.index.equals(hourly_index(2019, 2023)):
        raise ValueError(f"{path.name}: unexpected 2019–2022 hourly grid")
    training = raw.loc["2019"]
    fit = fit_ridge_spline(training.loc[training.healthy_soft])
    errors = {}
    for year in ("2019", "2022"):
        frame = raw.loc[year]
        reconstructed = predict_ridge_spline(frame, fit)
        saved = frame[PREDICTION].to_numpy()
        valid = np.isfinite(saved)
        if not valid.any() or not np.array_equal(valid, np.isfinite(reconstructed)):
            raise ValueError(f"{path.name} {year}: reconstructed forecast availability differs")
        errors[year] = float(np.max(np.abs(saved[valid] - reconstructed[valid])))
        if errors[year] > 1e-7:
            raise ValueError(f"{path.name} {year}: forecast discrepancy {errors[year]:.3g} pu")
    signed = raw.power_pu - raw[PREDICTION]
    strict = signed.loc["2019"].loc[training.healthy_strict].dropna()
    if len(strict) < 512:
        raise ValueError(f"{path.name}: fewer than 512 strict training observations")
    lo, hi = np.quantile(strict, [0.25, 0.75])
    center, scale = float(strict.median()), float(max(0.01, hi - lo))
    residual = (signed.loc["2020":"2022"] - center) / scale
    return residual, fit, center, scale, {"n_strict": len(strict), "forecast_max_error_pu": errors}


def load_forward_year(farm, turbines, year, rated_kw, entry, *, reconstruct_export):
    name, size, checksum = entry
    path = ROOT / "input" / name
    started = perf_counter()
    if not path.is_file() or path.stat().st_size != size or digest(path) != checksum:
        raise ValueError(f"{name}: verified input required; run acquire.py")
    verify_seconds = perf_counter() - started
    results = {}
    with ZipFile(path) as archive:
        members = member_index(archive, farm)
        for turbine in turbines:
            started = perf_counter()
            telemetry_member = members["turbine_data", turbine]
            if reconstruct_export:
                telemetry, export_audit = reconstruct(archive, telemetry_member, year)
            else:
                telemetry = read_member(archive, telemetry_member, TIME, [TIME, WIND, POWER])
                export_audit = {}
            events = read_member(archive, members["status", turbine], COLUMNS[0], COLUMNS)
            hourly, audit = hourly_telemetry(telemetry, year, rated_kw)
            # The feature function also prepares E03 health flags. Those flags
            # are intentionally excluded from the forward scoring input.
            intervals, event_audit = status_intervals(events)
            features = prepare_features(hourly, intervals, rated_kw)
            results[turbine] = (
                features,
                events,
                {
                    **audit,
                    **event_audit,
                    **export_audit,
                    "archive": name,
                    "archive_verification_seconds": verify_seconds,
                    "member_preparation_seconds": perf_counter() - started,
                },
            )
    return results


def load_farm(farm, spec, *, legacy=False, smoke=False, reconstruct_export=True):
    older = load_manifest(E03)[farm]
    turbines = spec["turbines"][:3] if smoke else spec["turbines"]
    recent = {
        int(year): load_forward_year(
            farm, turbines, int(year), older["rated_kw"], entry, reconstruct_export=reconstruct_export
        )
        for year, entry in spec["files"].items()
        if not legacy
    }
    for turbine in turbines:
        started = perf_counter()
        residual, fit, center, scale, audit = load_frozen_forecast(farm, turbine)
        audit["verify_frozen_forecast_seconds"] = perf_counter() - started
        old_events = collect(farm, turbine, older["files"])
        series, logs = [residual], [old_events]
        for year, by_turbine in sorted(recent.items()):
            features, events, checks = by_turbine[turbine]
            forecast = predict_ridge_spline(features, fit)
            series.append((features.power_pu - forecast - center) / scale)
            logs.append(events)
            audit[str(year)] = checks
        values = pd.concat(series, verify_integrity=True)
        if not values.index.equals(hourly_index(2020, 2023 if legacy else 2025)):
            raise ValueError(f"{farm} {turbine}: forward hourly grid is incomplete")
        yield turbine, values, old_events, pd.concat(logs, ignore_index=True).drop_duplicates(), audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--legacy", action="store_true")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    for farm, spec in load_manifest(ROOT).items():
        for turbine, values, old, all_events, audit in load_farm(farm, spec, legacy=args.legacy, smoke=args.smoke):
            print(farm, turbine, int(values.count()), len(old), len(all_events), audit, flush=True)


if __name__ == "__main__":
    main()
