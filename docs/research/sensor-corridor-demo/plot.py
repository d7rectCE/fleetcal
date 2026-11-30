"""Draw the proposed 30-day sensor corridor on measured AHU temperatures."""

import json
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
INPUT = HERE.parents[2] / "experiments/E10-ahu-external/input/office.csv"
UNIT = "AHU-101"
VALUE = "Supply air temperature"
REFERENCE_START = pd.Timestamp("2024-05-03")
TEST_START = pd.Timestamp("2024-06-02")
TEST_END = pd.Timestamp("2024-06-20")


def temperatures():
    frame = pd.read_csv(INPUT, usecols=["AHU name", "Time", VALUE, "labeling"])
    frame = frame[frame["AHU name"].eq(UNIT)].copy()
    frame["time"] = pd.to_datetime(frame.Time, format="%Y-%m-%d %H")
    frame["day"] = frame.time.dt.normalize()
    frame["hour"] = frame.time.dt.hour
    if not frame.time.is_unique:
        raise ValueError("duplicate readings from the selected AHU")
    frame = frame.sort_values("time")
    frame["normal"] = frame.labeling.eq("Normal condition") & np.isfinite(frame[VALUE])
    counts = frame.groupby("day").normal.sum()
    complete = counts[counts.eq(24)].index
    training_days = complete[complete < REFERENCE_START][-30:]
    training = frame[frame.day.isin(training_days)]
    reference = frame[frame.day.ge(REFERENCE_START) & frame.day.lt(TEST_START)].copy()
    test = frame[frame.day.ge(TEST_START) & frame.day.lt(TEST_END)].copy()
    for data, days in ((training, 30), (reference, 30), (test, 18)):
        if len(data) != 24 * days or not data.normal.all():
            raise ValueError("the specified calendar does not have the required normal observations")
    return training, reference, test


def compare(training, reference, test):
    expected = training.groupby("hour")[VALUE].median()
    for frame in (reference, test):
        frame["expected"] = frame.hour.map(expected)
        frame["distance"] = (frame[VALUE] - frame.expected).abs()
    reference_ranges = reference.groupby("hour")[VALUE].agg(["min", "max"])
    distance_limit = reference.groupby("hour").distance.max()
    test["historical_min"] = test.hour.map(reference_ranges["min"])
    test["historical_max"] = test.hour.map(reference_ranges["max"])
    test["hour_limit"] = test.hour.map(distance_limit)
    test["lower"] = test.expected - test.hour_limit
    test["upper"] = test.expected + test.hour_limit
    test["point_flag"] = test.distance > test.hour_limit
    test["minmax_flag"] = test[VALUE].lt(test.historical_min) | test[VALUE].gt(test.historical_max)
    day_reference = reference.groupby("day").distance.max()
    day_test = test.groupby("day").agg(maximum=("distance", "max"), any_point_flag=("point_flag", "any"))
    day_limit = float(day_reference.max())
    day_test["day_flag"] = day_test.maximum > day_limit

    hourly_reference = reference.pivot(index="hour", columns="day", values="distance").to_numpy()
    hist_values = hourly_reference[test.hour.to_numpy()]
    test["point_p"] = ((hist_values >= test.distance.to_numpy()[:, None]).sum(axis=1) + 1) / 31
    day_test["day_p"] = ((day_reference.to_numpy() >= day_test.maximum.to_numpy()[:, None]).sum(axis=1) + 1) / 31
    assert np.array_equal(test.point_flag, test.point_p <= 0.05)
    assert np.array_equal(day_test.day_flag, day_test.day_p <= 0.05)
    return day_reference, day_test, day_limit


def draw(test, day_reference, day_test, day_limit):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False})
    figure, (sensor, days) = plt.subplots(2, 1, figsize=(12, 7.3), height_ratios=(1.45, 1), layout="constrained")
    figure.suptitle("Как работает коридор нормы на реальном датчике", fontsize=16, fontweight="bold")
    sensor.set_title(
        "А. Температура приточного воздуха AHU-101, проверка отдельных часов",
        loc="left",
        fontsize=11,
        fontweight="bold",
    )
    sensor.fill_between(
        test.time, test.lower, test.upper, color="#9dc9ee", alpha=0.45, label="Коридор для отдельного часа"
    )
    sensor.plot(
        test.time,
        test.historical_min,
        color="#727c88",
        linestyle="--",
        linewidth=0.8,
        label="Минимум и максимум в опоре",
    )
    sensor.plot(test.time, test.historical_max, color="#727c88", linestyle="--", linewidth=0.8)
    sensor.plot(test.time, test.expected, color="#3776a4", linewidth=1, label="Ожидаемая температура для этого часа")
    sensor.plot(test.time, test[VALUE], color="#182f4a", linewidth=1.1, label="Измеренная температура")
    flagged = test.loc[test.point_flag]
    sensor.scatter(flagged.time, flagged[VALUE], color="#bd3e32", s=18, zorder=4, label="Выход за коридор")
    sensor.set_ylabel("Температура, °C")
    sensor.xaxis.set_major_locator(mdates.DayLocator(interval=2))
    sensor.xaxis.set_major_formatter(mdates.DateFormatter("%d.%m"))
    sensor.set_xlim(test.time.min(), test.time.max())
    sensor.legend(loc="upper center", bbox_to_anchor=(0.5, -0.075), ncols=3, frameon=False, fontsize=8.5)
    sensor.grid(axis="y", alpha=0.23)

    days.set_title(
        "Б. Максимальное отклонение за сутки, проверка целых суток", loc="left", fontsize=11, fontweight="bold"
    )
    centers = day_reference.index + pd.Timedelta(hours=12)
    days.bar(centers, day_reference, width=0.78, color="#bfc8d5", label="30 опорных суток")
    centers = day_test.index + pd.Timedelta(hours=12)
    days.bar(centers, day_test.maximum, width=0.78, color="#5597c2", label="18 новых штатных суток")
    a = day_test[day_test.day_flag]
    if len(a):
        days.bar(a.index + pd.Timedelta(hours=12), a.maximum, width=0.78, color="#bd3e32", label="Суточная тревога")
    days.axvline(TEST_START, color="#747e89", linestyle=":", linewidth=1.2)
    days.axhline(
        day_limit, color="#a95516", linestyle="--", linewidth=1.2, label=f"Порог за сутки · {day_limit:.2f} °C"
    )
    days.set_ylabel("Отклонение, °C")
    days.xaxis.set_major_locator(mdates.DayLocator(interval=5))
    days.xaxis.set_major_formatter(mdates.DateFormatter("%d.%m"))
    days.set_xlim(REFERENCE_START, TEST_END)
    days.legend(loc="upper center", bbox_to_anchor=(0.5, -0.09), ncols=4, frameon=False, fontsize=8.5)
    days.grid(axis="y", alpha=0.23)
    figure.savefig(HERE / "sensor-corridor.png", dpi=170, facecolor="white")
    plt.close(figure)


def main():
    training, reference, test = temperatures()
    day_reference, day_test, day_limit = compare(training, reference, test)
    draw(test, day_reference, day_test, day_limit)
    metrics = {
        "unit": UNIT,
        "seasonal_first": str(training.day.min().date()),
        "seasonal_last": str(training.day.max().date()),
        "reference_days": len(day_reference),
        "test_days": len(day_test),
        "test_hours": len(test),
        "point_flags": int(test.point_flag.sum()),
        "minmax_flags": int(test.minmax_flag.sum()),
        "days_with_point_flag": int(day_test.any_point_flag.sum()),
        "day_flags": int(day_test.day_flag.sum()),
        "day_limit": day_limit,
    }
    (HERE / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
