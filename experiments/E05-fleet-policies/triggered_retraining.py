"""Compare one alarm-triggered model update to the predeclared periodic policy."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from periodic_retraining import DATA, HISTORY, evaluate, training_curve, variants

ROOT = Path(__file__).resolve().parent
E04H = ROOT.parent / "E04H-scenario-envelope"
sys.path.insert(0, str(E04H))
from envelope import H, N, observed_paths


def evaluate_triggered(frame, origin, limit):
    baseline = frame["prediction_healthy_soft_curve"].to_numpy()
    gauge = frame["target"].to_numpy() - baseline
    healthy = frame["healthy_soft"].to_numpy(dtype=bool)
    gauge = np.where(healthy, gauge, np.nan)
    observed = np.sort(np.abs(gauge[:N][np.isfinite(gauge[:N])]))
    n = len(frame)
    first = n
    for start in range(origin, n, H):
        end = min(n, start + H)
        if end - start != H:
            break
        score = observed_paths(observed, gauge[start:end])[:, 0]
        crossing = np.flatnonzero(score > limit)
        if len(crossing):
            first = start + int(crossing[0])
            break
    predictions = baseline.copy()
    attempt = int(first + 1 < n)
    successful = 0
    if attempt:
        trigger = first + 1
        curve = training_curve(frame.iloc[trigger - HISTORY : trigger])
        if curve is not None:
            predictions[trigger:] = np.clip(np.interp(frame["lag_wind"].to_numpy()[trigger:], *curve), 0, 1.15)
            successful = 1
    validate = healthy & (np.arange(n) >= origin)
    position = first - origin if first < n else None
    return {
        "first": position,
        "attempts": attempt,
        "updates": successful,
        "hours": int(validate.sum()),
        "total_loss": float(np.abs(frame["target"].to_numpy()[validate] - predictions[validate]).sum()),
    }


def main():
    thresholds = pd.read_csv(E04H / "results" / "envelope" / "thresholds.csv")
    threshold = float(thresholds.loc[np.isclose(thresholds["q"], 0.005, rtol=0, atol=1e-15), "rank"].iloc[0])
    fields = ["target_year", "healthy_soft", "power_pu", "lag_wind", "prediction_healthy_soft_curve"]
    all_rows = []
    for source in sorted(DATA.glob("*.csv.gz")):
        turbine = source.name.removesuffix(".csv.gz")
        frame = pd.read_csv(source, usecols=fields)
        frame = frame.loc[frame["target_year"].isin([2020, 2021])].reset_index(drop=True)
        origin = int(frame["target_year"].eq(2020).sum())
        for scene, adjusted in variants(frame, origin):
            truth = evaluate(adjusted, origin, len(adjusted), cadence=0)
            found = evaluate_triggered(adjusted, origin, threshold)
            if found["hours"] != truth["hours"]:
                raise ValueError("Evaluation supports differ")
            all_rows.append(
                {
                    "turbine": turbine,
                    "site": turbine.split("_")[0],
                    "mode": scene,
                    "baseline": truth["total_loss"],
                    **found,
                }
            )
    data = pd.DataFrame(all_rows)
    assert len(data) == 60
    out = ROOT / "results" / "triggered-retraining.csv"
    data.to_csv(out, index=False)
    print(
        data.groupby(["site", "mode"])
        .agg(
            attempts=("attempts", "sum"),
            updates=("updates", "sum"),
            total=("total_loss", "sum"),
            baseline=("baseline", "sum"),
            hours=("hours", "sum"),
        )
        .round(3)
        .to_string()
    )


if __name__ == "__main__":
    main()
