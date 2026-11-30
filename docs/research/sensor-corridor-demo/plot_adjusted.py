"""Replay the corridor after causal adjustment for the slow temperature trend."""

import json

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from plot import HERE, REFERENCE_START, TEST_END, TEST_START, UNIT, VALUE, compare, temperatures
from scipy.stats import theilslopes

TREND_DAYS = 14
SPIKE_DAY = TEST_START - pd.Timedelta(days=1)


def adjusted_values(training, reference, test):
    frame = pd.concat([training, reference, test], ignore_index=True).sort_values("time")
    frame["hour_profile"] = frame.hour.map(training.groupby("hour")[VALUE].median())
    frame["hour_only"] = frame[VALUE] - frame.hour_profile
    day_medians = frame.groupby("day").hour_only.median()
    origin = day_medians.index[0]
    days = (day_medians.index - origin).days.to_numpy()
    slow = np.full(len(days), np.nan)
    for pos in range(TREND_DAYS, len(days)):
        past = slice(pos - TREND_DAYS, pos)
        offsets = days[past] - days[pos]
        values = day_medians.iloc[past].to_numpy()
        slope = theilslopes(values, offsets).slope
        slow[pos] = np.median(values - slope * offsets)
    frame["slow_trend"] = frame.day.map(pd.Series(slow, index=day_medians.index))
    frame["forecast"] = frame.hour_profile + frame.slow_trend
    frame["residual"] = frame[VALUE] - frame.forecast
    return frame[frame.day.ge(REFERENCE_START)].copy()


def assess(frame):
    reference = frame[frame.day.lt(TEST_START)]
    test = frame[frame.day.ge(TEST_START)].copy()
    day_max = frame.assign(distance=frame.residual.abs()).groupby("day").distance.max()
    hour_limits = reference.assign(distance=reference.residual.abs()).groupby("hour").distance.max()
    test["point_flag"] = test.residual.abs().gt(test.hour.map(hour_limits))
    test_days = day_max.loc[TEST_START:]
    bank = day_max.loc[day_max.index < TEST_START]
    day_limit = float(bank.max())
    spike_bank = bank.loc[bank.index < SPIKE_DAY]
    before_spike = reference[reference.day.lt(SPIKE_DAY)]
    prior_hour_limits = before_spike.assign(distance=before_spike.residual.abs()).groupby("hour").distance.max()
    prior_day_limit = float(spike_bank.max())
    spike_maximum = float(day_max.loc[SPIKE_DAY])
    spike_p = float((1 + spike_bank.ge(spike_maximum).sum()) / (len(spike_bank) + 1))
    spike_day = frame.loc[frame.day.eq(SPIKE_DAY)]
    spike = spike_day.loc[spike_day.residual.abs().idxmax()]
    first_cross = spike_day.loc[spike_day.residual.abs().gt(prior_day_limit), "time"].min()
    metrics = {
        "point_flags": int(test.point_flag.sum()),
        "test_points": len(test),
        "days_with_point_flag": int(test.groupby("day").point_flag.any().sum()),
        "day_flags": int(test_days.gt(day_limit).sum()),
        "test_days": len(test_days),
        "day_limit": day_limit,
        "point_flags_using_prespike_bank": int(test.residual.abs().gt(test.hour.map(prior_hour_limits)).sum()),
        "day_flags_using_prespike_bank": int(test_days.gt(prior_day_limit).sum()),
        "largest_test_residual": float(test_days.max()),
        "spike_at": str(spike.time),
        "first_spike_crossing": str(first_cross),
        "spike_temperature": float(spike[VALUE]),
        "spike_forecast": float(spike.forecast),
        "spike_residual": float(spike.residual),
        "spike_day_max_before_adjustment": float(frame.loc[frame.day.eq(SPIKE_DAY), "hour_only"].abs().max()),
        "spike_previous_bank": len(spike_bank),
        "spike_prior_limit": prior_day_limit,
        "spike_p": spike_p,
    }
    return day_max, day_limit, spike, metrics


def draw(frame, day_max, day_limit, spike, prior_day_limit):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False})
    fig, (raw, residual, days) = plt.subplots(
        3, 1, figsize=(12, 8.3), height_ratios=(1.05, 1.05, 0.8), sharex=True, layout="constrained"
    )
    fig.suptitle(f"{UNIT} · Суточный ход, медленный рост и короткий всплеск", fontsize=15, fontweight="bold")
    raw.set_title("А. Измеренная температура и прогноз по прошлым дням", loc="left", fontweight="bold")
    raw.plot(frame.time, frame[VALUE], color="#132f4a", lw=1.2, label="Измеренная температура")
    raw.plot(frame.time, frame.forecast, color="#09785e", lw=1.3, label="Прогноз с поправкой на час и медленный рост")
    raw.scatter(spike.time, spike[VALUE], color="#bf4436", s=27, zorder=4)
    raw.set_ylabel("Температура, °C")
    raw.legend(loc="upper left", frameon=False, ncols=2)

    residual.set_title("Б. Остаток после вычитания прогноза", loc="left", fontweight="bold")
    residual.axhline(0, color="#818a9a", lw=0.65)
    residual.plot(frame.time, frame.residual, color="#2e6b92", lw=1.0)
    residual.scatter(spike.time, spike.residual, color="#bf4436", s=27, zorder=4)
    residual.annotate(
        f"{spike.time:%d.%m %H:%M} · {spike.residual:+.2f} °C",
        (spike.time, spike.residual),
        xytext=(8, 13),
        textcoords="offset points",
        fontsize=9,
        color="#943529",
    )
    residual.set_ylabel("Остаток, °C")
    residual.set_ylim(min(-1.4, frame.residual.min() - 0.3), max(4.5, frame.residual.max() + 1.0))

    days.set_title("В. Максимум модуля остатка за сутки", loc="left", fontweight="bold")
    historical = day_max.loc[day_max.index < TEST_START]
    new = day_max.loc[TEST_START:]
    days.bar(historical.index + pd.Timedelta(hours=12), historical, color="#b6c2d1", width=0.78, label="Опора")
    days.bar(new.index + pd.Timedelta(hours=12), new, color="#599cc3", width=0.78, label="Проверка")
    days.bar(
        SPIKE_DAY + pd.Timedelta(hours=12), day_max.loc[SPIKE_DAY], color="#bf4436", width=0.78, label="Всплеск 01.06"
    )
    days.axhline(day_limit, color="#7a838d", ls="--", lw=1, label="Порог по 30 дням со всплеском")
    days.axhline(prior_day_limit, color="#a95c28", ls="--", lw=1.1, label="Порог по 29 дням до всплеска")
    days.set_ylabel("Максимум, °C")
    days.legend(loc="upper left", frameon=False, ncols=2, fontsize=8)
    days.xaxis.set_major_locator(mdates.DayLocator(interval=5))
    days.xaxis.set_major_formatter(mdates.DateFormatter("%d.%m"))
    days.set_xlim(REFERENCE_START, TEST_END)
    for axis in (raw, residual, days):
        axis.axvline(TEST_START, color="#818a9a", ls=":", lw=1)
        axis.grid(axis="y", alpha=0.20)
    fig.savefig(HERE / "sensor-corridor-adjusted.png", dpi=165, facecolor="white")
    plt.close(fig)


def main():
    training, reference, test = temperatures()
    adjusted = adjusted_values(training, reference, test)
    changed = reference.copy()
    changed.loc[changed.day.eq(SPIKE_DAY), VALUE] += 20
    perturbed = adjusted_values(training, changed, test)
    through_spike_day = adjusted.day.le(SPIKE_DAY)
    np.testing.assert_array_equal(adjusted.forecast[through_spike_day], perturbed.forecast[through_spike_day])
    day_max, day_limit, spike, metrics = assess(adjusted)
    _, day_test, _ = compare(training, reference, test)
    metrics["original_point_flags"] = int(test.point_flag.sum())
    metrics["original_day_flags"] = int(day_test.day_flag.sum())
    draw(adjusted, day_max, day_limit, spike, metrics["spike_prior_limit"])
    (HERE / "adjusted-metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
