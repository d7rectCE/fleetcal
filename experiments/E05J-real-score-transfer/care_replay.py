"""Evaluate the common score wrapper on true CARE-to-Compare Farm A events."""

import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from replay import DETECTORS, fit_norm, score, strict_threshold, tail_rank

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "input" / "care" / "Wind Farm A"
H, N = 168, 2160
LEVELS = (0.005, 0.05, 0.10)
TARGETS = {
    "sensor_11_avg": "gearbox_bearing",
    "sensor_13_avg": "generator_bearing",
    "sensor_38_avg": "transformer_temp",
    "sensor_41_avg": "hydraulic_oil",
    "sensor_32_avg": "line_voltage",
    "power_30_avg": "active_power",
}
COVARIATES = ("sensor_0_avg", "wind_speed_3_avg", "power_30_avg")
MODES = ("median", "regime")


@dataclass(frozen=True)
class Episode:
    identifier: int
    asset: int
    label: str
    description: str
    mode: str
    cal: np.ndarray
    event: np.ndarray
    sensors: str
    hours: int
    telemetry_hours: int
    production_hours: int
    event_hours: float


def hourly(data, start, features, *, historical):
    measured = data[features]
    if historical:
        measured = measured.where(data["status_type_id"].eq(0), axis=0)
    group = measured.resample("h", origin=start)
    return group.mean().where(group.count().ge(3))


def residuals(frame, variable, mode):
    voltage = variable == "sensor_32_avg"
    target = frame[variable].to_numpy()
    ref = np.isfinite(target[:N])
    if ref.mean() < 0.60:
        return None
    if mode == "median":
        return target - np.median(target[:N][ref])
    if variable == "power_30_avg":
        wind = frame["wind_speed_3_avg"].to_numpy()
        valid = ref & np.isfinite(wind[:N])
        if valid.mean() < 0.60:
            return None
        edges = np.unique(np.quantile(wind[:N][valid], np.arange(1, 8) / 8))
        groups = np.searchsorted(edges, wind)
        center = np.full(len(edges) + 1, np.median(target[:N][valid]))
        for group in range(len(center)):
            mask = valid & (groups[:N] == group)
            if mask.sum() >= 12:
                center[group] = np.median(target[:N][mask])
        return np.where(np.isfinite(wind), target - center[groups], np.nan)
    columns = ["power_30_avg"] if voltage else ["power_30_avg", "sensor_0_avg"]
    factors = frame[columns].to_numpy()
    valid = ref & np.isfinite(factors[:N]).all(axis=1)
    if valid.mean() < 0.60:
        return None
    observed = factors[:N][valid]
    z = (factors - observed.mean(axis=0)) / np.maximum(observed.std(axis=0), 1e-12)
    design = np.column_stack((np.ones(len(z)), z))
    x = design[:N][valid]
    penalty = np.diag([0.0] + [1.0] * len(columns))
    beta = np.linalg.solve(x.T @ x + penalty, x.T @ target[:N][valid])
    return target - design @ beta


def episode_data(meta, data_dir=DATA, raw_by_canonical=None):
    path = data_dir / "datasets" / f"{meta.event_id}.csv"
    features = list(dict.fromkeys((*TARGETS, *COVARIATES)))
    sources = raw_by_canonical or dict(zip(features, features, strict=True))
    data = (
        pd.read_csv(
            path,
            sep=";",
            usecols=[*sources.values(), "id", "time_stamp", "train_test", "status_type_id", "asset_id"],
            parse_dates=["time_stamp"],
        )
        .rename(columns={raw: canonical for canonical, raw in sources.items()})
        .set_index("time_stamp")
    )
    if not data.index.is_monotonic_increasing or not data.index.is_unique:
        raise ValueError(f"Nonunique time grid: CARE episode {meta.event_id}")
    if data["asset_id"].nunique() != 1 or int(data["asset_id"].iloc[0]) != meta.asset:
        raise ValueError(f"CARE asset mismatch: event {meta.event_id}")
    official = pd.Timestamp(meta.event_start)
    end = pd.Timestamp(meta.event_end)
    split = data.index[data["train_test"].eq("prediction")][0]
    if official < split:
        raise ValueError(f"CARE event {meta.event_id} precedes provided prediction")
    start_probe = data.loc[official:end]
    if start_probe.iloc[0]["id"] != meta.event_start_id or start_probe.iloc[-1]["id"] != meta.event_end_id:
        raise ValueError(f"CARE event ids do not match timestamps: {meta.event_id}")
    learn = hourly(data.loc[data["train_test"].eq("train")], official, features, historical=True)
    learn = learn.loc[learn.index + pd.Timedelta(hours=1) <= split]
    horizon = pd.date_range(official, periods=H, freq="h")
    observed = hourly(start_probe, official, features, historical=False).reindex(horizon)
    event_grid = start_probe.resample("h", origin=official)
    telemetry_hours = int(event_grid.size().reindex(horizon).ge(3).sum())
    production_hours = int(
        start_probe["status_type_id"].eq(0).resample("h", origin=official).sum().reindex(horizon).ge(3).sum()
    )
    event_hours = (end - official + pd.Timedelta(minutes=10)).total_seconds() / 3600
    return learn, observed, telemetry_hours, production_hours, event_hours


def prepare(meta):
    learn, observed, telemetry_hours, production_hours, event_hours = episode_data(meta)
    forecast = pd.concat((learn, observed), ignore_index=True)
    for mode in MODES:
        prepared = {}
        for variable, label in TARGETS.items():
            values = residuals(forecast, variable, mode)
            if values is not None and np.isfinite(values[:N]).mean() >= 0.60 and np.nanstd(values[:N]) > 1e-8:
                hours = np.zeros(N, dtype=int)
                prepared[label] = (fit_norm(values[:N], hours, False), values)
        block_cal = []
        if len(prepared) >= 3:
            for start in range(N, len(learn) - H + 1, H):
                paths, coverage = evaluate(prepared, slice(start, start + H))
                if coverage >= 0.60 * H:
                    block_cal.append(paths.max(axis=1))
            paths, coverage = evaluate(prepared, slice(len(learn), len(forecast)))
        else:
            paths, coverage = np.full((len(DETECTORS), H), -np.inf), 0
        yield Episode(
            meta.event_id,
            meta.asset,
            meta.event_label,
            meta.event_description,
            mode,
            np.asarray(block_cal).reshape(-1, len(DETECTORS)),
            paths,
            "+".join(prepared),
            coverage,
            telemetry_hours,
            production_hours,
            event_hours,
        )


def evaluate(prepared, interval):
    samples = [values[interval] for _, values in prepared.values()]
    enough = np.isfinite(samples).sum(axis=0) >= 3
    hours = np.zeros(len(enough), dtype=int)
    trajectories = [
        score(norm, np.where(enough, values, np.nan), hours)
        for (norm, _), values in zip(prepared.values(), samples, strict=True)
    ]
    return np.max(trajectories, axis=0), int(enough.sum())


def decisions(results):
    representative = {}
    for ep in sorted(results, key=lambda value: value.identifier):
        if len(ep.cal):
            representative.setdefault((ep.asset, ep.mode), ep.cal)
    for ep in results:
        donors = [pool for (asset, mode), pool in representative.items() if asset != ep.asset and mode == ep.mode]
        external = np.concatenate(donors) if donors else np.empty((0, len(DETECTORS)))
        for label, calibration in (("own", ep.cal), ("other_assets", external)):
            for idx, detector in enumerate(DETECTORS):
                path = ep.event[idx]
                maxima = np.sort(calibration[:, idx])
                for q in LEVELS:
                    threshold = strict_threshold(maxima, q)
                    identified = bool(np.isfinite(threshold))
                    p = tail_rank(maxima, float(path.max())) if ep.hours and len(maxima) else None
                    crossings = np.flatnonzero(path > threshold)
                    first = int(crossings[0]) if crossings.size else None
                    if identified and p is not None:
                        assert (first is not None) == (p <= q)
                    qualified = ep.hours >= H * 0.60
                    yield {
                        "episode": ep.identifier,
                        "asset": ep.asset,
                        "label": ep.label,
                        "description": ep.description,
                        "mode": ep.mode,
                        "pool": label,
                        "detector": detector,
                        "q": q,
                        "blocks": len(maxima),
                        "identified": identified,
                        "p": p,
                        "first": first,
                        "available": ep.hours,
                        "telemetry_hours": ep.telemetry_hours,
                        "production_hours": ep.production_hours,
                        "length": ep.event_hours,
                        "qualified": qualified,
                        "action": identified and qualified and first is not None,
                        "sensors": ep.sensors,
                    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    events = pd.read_csv(DATA / "event_info.csv", sep=";").sort_values("event_id")
    inputs = [row for row in events.itertuples() if (DATA / "datasets" / f"{row.event_id}.csv").exists()]
    if not args.smoke and len(inputs) != 22:
        raise FileNotFoundError(f"CARE Farm A downloaded events: {len(inputs)}/22")
    results = [episode for meta in inputs for episode in prepare(meta)]
    if not results:
        raise FileNotFoundError("Download CARE Farm A members before replay")
    frame = pd.DataFrame(decisions(results))
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    tag = "smoke-" if args.smoke else ""
    frame.to_csv(out / f"{tag}care.csv", index=False)
    print("CARE episodes", len(inputs), "output rows", len(frame), flush=True)


if __name__ == "__main__":
    main()
