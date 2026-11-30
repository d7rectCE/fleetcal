"""Reconfirm the frozen CARE raw-max policy on Farm B."""

from pathlib import Path

import pandas as pd
from care_channels import evaluate

ROOT = Path(__file__).resolve().parent
FARM_B = ROOT / "input" / "care" / "Wind Farm B"
RAW_BY_CANONICAL = {
    "sensor_11_avg": "sensor_34_avg",
    "sensor_13_avg": "sensor_32_avg",
    "sensor_38_avg": "sensor_47_avg",
    "sensor_41_avg": "sensor_51_avg",
    "sensor_32_avg": "sensor_13_avg",
    "power_30_avg": "power_62_avg",
    "sensor_0_avg": "sensor_8_avg",
    "wind_speed_3_avg": "wind_speed_61_avg",
}


def main():
    labels = pd.read_csv(FARM_B / "event_info.csv", sep=";").sort_values("event_id")
    labels = labels.rename(columns={"asset_id": "asset"})
    assert labels.event_label.value_counts().to_dict() == {"normal": 9, "anomaly": 6}
    results = pd.DataFrame(
        row
        for episode in labels.itertuples()
        for row in evaluate(episode, data_dir=FARM_B, raw_by_canonical=RAW_BY_CANONICAL, frozen_only=True)
    )
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    results.to_csv(out / "care-transfer.csv", index=False)
    print(
        results.assign(alarm=results.status.eq("alarm"))
        .groupby(["q", "detector", "label"])
        .alarm.agg(["size", "sum"])
        .to_string()
    )


if __name__ == "__main__":
    main()
