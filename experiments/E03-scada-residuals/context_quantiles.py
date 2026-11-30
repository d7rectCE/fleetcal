"""Test frozen conditional quantile profiles on the SCADA development year."""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
MODES = ("overall", "wind", "clock", "joint")
QUANTILES = np.array([0.5, 0.9])


def groups_for(frame):
    wind = np.searchsorted([4, 7, 10, 13], frame["lag_wind"], side="right")
    phase = frame["time"].dt.hour.to_numpy() // 6
    return {"wind": wind, "clock": phase, "joint": 4 * wind + phase}


def estimate(target, dates, labels, fallback, size):
    table = fallback.copy()
    for group in range(size):
        use = labels == group
        n = int(use.sum())
        if n >= 80 and len(np.unique(dates[use])) >= 20:
            weight = n / (n + 150)
            table[group] = weight * np.quantile(target[use], QUANTILES) + (1 - weight) * fallback[group]
    return table


def read_data(path):
    columns = pd.read_csv(path, nrows=0).columns
    time_column = columns[0]
    selection = [time_column, "target_year", "healthy_soft", "lag_wind", "loss_healthy_soft"]
    frame = pd.read_csv(path, usecols=selection).rename(columns={time_column: "time"})
    frame = frame.loc[frame["target_year"].isin([2020, 2021]) & frame["healthy_soft"]].dropna().copy()
    frame["time"] = pd.to_datetime(frame["time"], utc=True)
    return frame.loc[frame["target_year"].eq(2020)], frame.loc[frame["target_year"].eq(2021)]


def evaluate(path):
    reference, development = read_data(path)
    ref_groups = groups_for(reference)
    dev_groups = groups_for(development)
    ref_loss = reference["loss_healthy_soft"].to_numpy()
    dates = reference["time"].dt.normalize().to_numpy()
    overall = np.quantile(ref_loss, QUANTILES)
    wind = estimate(ref_loss, dates, ref_groups["wind"], np.tile(overall, (5, 1)), 5)
    clock = estimate(ref_loss, dates, ref_groups["clock"], np.tile(overall, (4, 1)), 4)
    joint = estimate(ref_loss, dates, ref_groups["joint"], np.repeat(wind, 4, axis=0), 20)
    predictions = {
        "overall": np.tile(overall, (len(development), 1)),
        "wind": wind[dev_groups["wind"]],
        "clock": clock[dev_groups["clock"]],
        "joint": joint[dev_groups["joint"]],
    }
    loss = development["loss_healthy_soft"].to_numpy()
    quarters = development["time"].dt.quarter.to_numpy()
    calendar = pd.date_range("2021-01-01", "2022-01-01", freq="h", inclusive="left", tz="UTC")
    calendar_counts = np.bincount(calendar.quarter)
    turbine = path.name.removesuffix(".csv.gz")
    for quarter in range(1, 5):
        select = quarters == quarter
        hours = int(select.sum())
        if not hours:
            raise ValueError(f"{turbine} has no eligible development hours in quarter {quarter}")
        for mode, prediction in predictions.items():
            eligible = prediction[select]
            residual = loss[select, None] - eligible
            score = np.maximum(QUANTILES * residual, (QUANTILES - 1) * residual).mean(axis=0)
            coverage = (residual <= 0).mean(axis=0)
            yield {
                "farm": turbine.split("_")[0],
                "turbine": turbine,
                "quarter": quarter,
                "mode": mode,
                "hours": hours,
                "calendar_fraction": hours / calendar_counts[quarter],
                "score50": score[0],
                "score90": score[1],
                "coverage90": coverage[1],
            }


def summary(data):
    index = ["farm", "turbine", "quarter"]
    reference = data.loc[data["mode"].eq("overall")].set_index(index)
    wind = data.loc[data["mode"].eq("wind")].set_index(index)
    comparison = data.set_index(index)
    for item in ("score50", "score90"):
        comparison[f"gain{item[-2:]}"] = 1 - comparison[item] / reference[item]
        comparison[f"gain_wind{item[-2:]}"] = 1 - comparison[item] / wind[item]
    comparison["coverage_error"] = abs(comparison["coverage90"] - 0.9)
    grouped = comparison.groupby(["farm", "quarter", "mode"], sort=True)[
        ["gain50", "gain90", "coverage_error", "gain_wind50", "gain_wind90", "calendar_fraction"]
    ].median()
    return grouped.reset_index()


def main():
    results = ROOT / "results"
    files = sorted(results.glob("*.csv.gz"))
    if len(files) != 20:
        raise ValueError("Expected all 20 staged E03 residual series")
    data = pd.DataFrame(record for path in files for record in evaluate(path))
    if not data.groupby(["turbine", "quarter"])["hours"].nunique().eq(1).all():
        raise ValueError("Inconsistent hours across profiles")
    table = summary(data)
    data.to_csv(results / "context-quantiles.csv", index=False)
    table.to_csv(results / "context-quantiles-summary.csv", index=False)
    lines = [
        "# E03A. Квантили ошибки по лаговому ветру и фазе UTC",
        "",
        "Медианы по турбинам на общей маске 2021 года. Положительное улучшение соответствует снижению pinball loss.",
        "",
        "| Парк | Квартал | Профиль | Выигрыш q50 | Выигрыш q90 | Отклонение покрытия q90 | Выигрыш q50 / q90 к ветру | Часы покрытия |",
        "|---|---:|---|---:|---:|---:|---:|---:|",
    ]
    for row in table.itertuples():
        lines.append(
            f"| {row.farm} | {row.quarter} | {row.mode} | {row.gain50:+.2%} | "
            f"{row.gain90:+.2%} | {row.coverage_error:.2%} | {row.gain_wind50:+.2%} / {row.gain_wind90:+.2%} | {row.calendar_fraction:.2%} |"
        )
    lines.append("")
    (ROOT / "report" / "CONTEXT-QUANTILES.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
