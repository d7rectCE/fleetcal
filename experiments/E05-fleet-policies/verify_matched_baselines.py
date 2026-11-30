"""Check the two external benchmark statistics against the installed public APIs."""

import os
from pathlib import Path

import numpy as np
import pandas as pd
from external_replay import INPUT, WINDOW, N, signal_frames
from scipy.stats import wasserstein_distance

ROOT = Path(__file__).resolve().parent


def main():
    os.environ["DO_NOT_TRACK"] = "1"
    os.environ["NML_DISABLE_USAGE_LOGGING"] = "1"
    from evidently import DataDefinition, Dataset, Report
    from evidently.metrics import ValueDrift
    from nannyml import PerformanceCalculator

    schema = DataDefinition(numerical_columns=["loss"])
    evident = Report([ValueDrift(column="loss", method="wasserstein", threshold=0.1)])
    rows = []
    for turbine in ("Kelmarsh_01", "Kelmarsh_02", "Penmanshiel_11"):
        reference, stream = signal_frames(INPUT / f"{turbine}.csv.gz")
        assert len(reference) == N
        ref_loss = (reference["y"] - reference["prediction"]).abs().dropna()
        ref_data = Dataset.from_pandas(ref_loss.to_frame("loss"), data_definition=schema)
        model = PerformanceCalculator(
            y_pred="prediction", y_true="y", problem_type="regression", metrics=["mae"], chunk_size=WINDOW
        )
        model.fit(reference)
        chunk_count = 0
        for start in range(0, len(stream) - WINDOW + 1, WINDOW):
            window = stream.iloc[start : start + WINDOW].reset_index(drop=True)
            loss = (window["y"] - window["prediction"]).abs().dropna()
            if len(loss) < 135:
                continue
            cur_data = Dataset.from_pandas(loss.to_frame("loss"), data_definition=schema)
            wind = evident.run(cur_data, ref_data).dict()["metrics"][0]["value"]
            frame = model.calculate(window).filter(period="analysis").to_df()
            mae = float(frame[("mae", "value")].iloc[0])
            target_wind = wasserstein_distance(ref_loss, loss) / max(ref_loss.std(ddof=0), 0.001)
            assert np.isclose(wind, target_wind, atol=1e-12, rtol=0)
            assert np.isclose(mae, loss.mean(), atol=1e-12, rtol=0)
            rows.append(
                {"turbine": turbine, "start_2021": start, "available": len(loss), "mae": mae, "wasserstein": wind}
            )
            chunk_count += 1
            if chunk_count == 4:
                break
        assert chunk_count == 4
    pd.DataFrame(rows).to_csv(ROOT / "results" / "matched-baseline-api.csv", index=False)
    print(f"Native API equality on {len(rows)} paired windows")


if __name__ == "__main__":
    main()
