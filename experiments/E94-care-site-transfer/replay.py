"""Transfer the frozen E75 two-address loss monitor to existing CARE A and B."""

import argparse
import json
import platform
import runpy
from functools import partial
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
DATA = EXPERIMENTS / "E05J-real-score-transfer" / "input" / "care"
E75 = runpy.run_path(str(EXPERIMENTS / "E75-care-measured-forecast-loss" / "replay.py"))
E13 = E75["load_existing"]()
HOUR = E75["HOUR"]
TICK = pd.Timedelta(minutes=10)
CHANNELS = ("power", "gearbox_oil", "wind", "ambient")
RAW_FIELDS = {
    "A": ("power_30_avg", "sensor_12_avg", "wind_speed_3_avg", "sensor_0_avg"),
    "B": ("power_62_avg", "sensor_39_avg", "wind_speed_61_avg", "sensor_8_avg"),
}
FIT = partial(E13["residuals"], channels=CHANNELS[:2], exogenous=CHANNELS[2:])


def load_episode(path, meta, fields):
    projected = pd.read_csv(
        path,
        sep=";",
        usecols=[*fields, "time_stamp", "id", "asset_id", "train_test", "status_type_id"],
        parse_dates=["time_stamp"],
    ).set_index("time_stamp")
    if not (projected.index.is_unique and projected.index.is_monotonic_increasing):
        raise ValueError(f"{path}: duplicate or unordered timestamps")
    if not projected.asset_id.eq(meta.asset_id).all():
        raise ValueError(f"{path}: wrong asset ID")

    onset, end = pd.Timestamp(meta.event_start), pd.Timestamp(meta.event_end)
    for time, row in ((onset, meta.event_start_id), (end, meta.event_end_id)):
        if time not in projected.index or projected.at[time, "id"] != row:
            raise ValueError(f"{path}: event timestamp disagrees with row ID")
    prediction = projected.train_test.eq("prediction")
    start = projected.index[prediction][0]
    if not (projected.loc[projected.index < start, "train_test"].eq("train").all() and prediction.loc[start:].all()):
        raise ValueError(f"{path}: overlapping or unrecognized split")
    if ((projected.index - start) % TICK != pd.Timedelta(0)).any():
        raise ValueError(f"{path}: off-grid measurements")

    values = projected.loc[:, list(fields)].where(prediction | projected.status_type_id.eq(0), axis=0)
    values.columns = CHANNELS
    hourly = values.resample("h", origin=start)
    hourly = hourly.mean().where(hourly.count().ge(3))
    beginning = start - HOUR * ((start - projected.index[0]) // HOUR)
    prediction_hours = (projected.index[-1] + TICK - start) // HOUR
    clock = pd.date_range(beginning, start + prediction_hours * HOUR, freq="h", inclusive="left")
    split = int((start - beginning) // HOUR)
    flags = E75["historical_status_hours"](projected.status_type_id, {"timestamps": clock, "split": start})
    return hourly.reindex(clock), split, onset, end, flags


def check_prefix(frame, split):
    fit_stop = E13["FIT_HOURS"]
    if split < fit_stop:
        return
    base, count = FIT(frame, fit_stop)
    if base is None:
        return
    first_changed = split + 3
    altered = frame.copy()
    altered.iloc[first_changed:] = altered.iloc[first_changed:] + 3.0
    rerun, altered_count = FIT(altered, fit_stop)
    assert altered_count == count
    np.testing.assert_array_equal(base["context"][:first_changed], rerun["context"][:first_changed])


def evaluate(site, *, smoke):
    directory = DATA / f"Wind Farm {site}"
    index = pd.read_csv(directory / "event_info.csv", sep=";").rename(columns={"asset": "asset_id"})
    index = index.sort_values("event_id")
    expected = {"A": {"normal": 10, "anomaly": 12}, "B": {"normal": 9, "anomaly": 6}}[site]
    assert index.event_label.value_counts().to_dict() == expected
    assert index.event_id.is_unique
    if smoke:
        index = index.head(3)

    episodes, decisions, references = [], [], []
    source = {"residuals": FIT, "FIT_HOURS": E13["FIT_HOURS"]}
    for meta in index.itertuples(index=False):
        path = directory / "datasets" / f"{meta.event_id}.csv"
        frame, split, onset, end, flags = load_episode(path, meta, RAW_FIELDS[site])
        if smoke:
            check_prefix(frame, split)

        outcome, alerts, bank = E75["episode"](source, meta, hourly=(frame, split, onset, end), status_hours=flags)
        start = frame.index[split]
        assert all(row["end_exclusive"] <= start for row in bank)
        assert all(row["start"] >= start for row in alerts)
        outcome["prediction_start"] = start.isoformat()
        episodes.append(outcome)
        decisions.extend(alerts)
        references.extend(bank)

    decisions = pd.DataFrame(decisions)
    summary = E75["summary"](episodes, decisions)
    summary["assets"] = len({row["asset"] for row in episodes})
    summary["bank_range"] = [min(row["bank"] for row in episodes), max(row["bank"] for row in episodes)]
    summary["fit_count"] = sum(row["fit_pairs"] >= 1296 for row in episodes)
    summary["rank_count"] = sum(row["available"] for row in episodes)
    return summary, episodes, decisions, pd.DataFrame(references)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    summary = {
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
        "sites": {},
    }
    folder = HERE / "results"
    if not args.smoke:
        folder.mkdir(exist_ok=True)
    for site in RAW_FIELDS:
        report, episodes, decisions, bank = evaluate(site, smoke=args.smoke)
        summary["sites"][site] = report
        if not args.smoke:
            (folder / f"episodes-{site}.json").write_text(
                json.dumps(episodes, indent=2, allow_nan=False) + "\n", encoding="utf-8"
            )
            decisions.to_csv(folder / f"decisions-{site}.csv", index=False)
            bank.to_csv(folder / f"reference-{site}.csv", index=False)
            E75["chart"](report, folder / f"comparison-{site}.png")
    if args.smoke:
        print("Passed split, metadata, causality, and first-three-episode checks on both sites.")
    else:
        (folder / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        print(
            json.dumps(
                {
                    site: {key: result[key] for key in ("fit_count", "rank_count", "anomalous_measured", "pass")}
                    for site, result in summary["sites"].items()
                }
            )
        )


if __name__ == "__main__":
    main()
