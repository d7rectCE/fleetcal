"""Evaluate periodically updated power curves without future targets."""

import math
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "E03-scada-residuals" / "results"
HISTORY = 2000
TAU = 2000


def training_curve(history):
    available = history.loc[history["healthy_soft"], ["lag_wind", "target"]].dropna()
    groups = available.groupby(np.floor(available["lag_wind"]))["target"].agg(["size", "median"])
    fitted = groups.loc[groups["size"] >= 30]
    if len(fitted) < 2:
        return None
    return fitted.index.to_numpy() + 0.5, fitted["median"].to_numpy()


def evaluate(frame, start, stop, cadence):
    detected = frame["prediction_healthy_soft_curve"].to_numpy()[start:stop].copy()
    curve = None
    attempts, successes = 0, 0
    seconds = 0.0
    if cadence:
        for offset in range(cadence, stop - start, cadence):
            tick = start + offset
            start_fit = time.perf_counter()
            candidate = training_curve(frame.iloc[tick - HISTORY : tick])
            seconds += time.perf_counter() - start_fit
            attempts += 1
            if candidate is not None:
                curve = candidate
                successes += 1
            if curve is not None:
                next_tick = min(tick + cadence, stop)
                wind = frame["lag_wind"].iloc[tick:next_tick].to_numpy()
                detected[offset : offset + next_tick - tick] = np.clip(np.interp(wind, *curve), 0, 1.15)
    target = frame["target"].to_numpy()[start:stop]
    mask = frame["healthy_soft"].to_numpy()[start:stop]
    if not np.isfinite(detected[mask]).all() or not np.isfinite(target[mask]).all():
        raise ValueError("Missed a forecast or outcome on the common evaluation mask")
    total_loss = np.abs(target[mask] - detected[mask]).sum()
    return {
        "hours": int(mask.sum()),
        "attempts": attempts,
        "updates": successes,
        "total_loss": float(total_loss),
        "fit_seconds": seconds,
    }


def variants(frame, origin):
    count = len(frame) - origin
    position = np.arange(count) - TAU
    curves = {
        "proxy": np.zeros(count),
        "step": 0.15 * (position >= 0),
        "ramp": 0.15 * np.clip((position + 1) / 336, 0, 1),
    }
    for scene, reduction in curves.items():
        adjusted = frame.copy()
        adjusted["target"] = frame["power_pu"]
        column = adjusted.columns.get_loc("target")
        adjusted.iloc[origin:, column] = adjusted["target"].iloc[origin:].to_numpy() * (1 - reduction)
        yield scene, adjusted


def main():
    collected = []
    for source in sorted(DATA.glob("*.csv.gz")):
        turbine = source.name.removesuffix(".csv.gz")
        farm = turbine.split("_")[0]
        frame = pd.read_csv(
            source,
            usecols=["target_year", "healthy_soft", "power_pu", "lag_wind", "prediction_healthy_soft_curve"],
        )
        frame = frame.loc[frame["target_year"].isin([2020, 2021])].reset_index(drop=True)
        origin = int(frame["target_year"].eq(2020).sum())
        if origin != 8784 or len(frame) != 17544:
            raise ValueError(f"{source.name}: invalid chronological split")
        for scene, adjusted in variants(frame, origin):
            for cadence in (0, 168, 720):
                collected.append(
                    {
                        "turbine": turbine,
                        "farm": farm,
                        "scene": scene,
                        "cadence": cadence,
                        **evaluate(adjusted, origin, len(frame), cadence),
                    }
                )
    data = pd.DataFrame(collected)
    if data["turbine"].nunique() != 20:
        raise ValueError("Expected both complete parks")
    output = ROOT / "results"
    output.mkdir(exist_ok=True)
    data.to_csv(output / "periodic-retraining.csv", index=False)
    lines = [
        "# E05D. Сравнение с переобучением по расписанию",
        "",
        "| Парк | Сценарий | Расписание, ч | Обновления | MAE, п.е. | Экономия ошибки на успешную подгонку | Время fit, с |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for (farm, scene), group in data.groupby(["farm", "scene"]):
        baseline = group.loc[group["cadence"] == 0, "total_loss"].sum()
        for cadence, compare in group.groupby("cadence"):
            count = int(compare["updates"].sum())
            loss = compare["total_loss"].sum()
            payoff = (baseline - loss) / count if count else math.nan
            lines.append(
                f"| {farm} | {scene} | {cadence or 'фикс.'} | {count} | "
                f"{loss / compare['hours'].sum():.4f} | {payoff:.2f} | {compare['fit_seconds'].sum():.3f} |"
            )
    lines.extend(
        [
            "",
            "Ошибка измеряется в долях номинальной мощности. Экономия суммирует её по часам и турбинам, затем делит на число обновлений.",
            "Положительное значение задаёт порог окупаемости в этих единицах. Выводы относятся к маске разработки 2021 года.",
            "",
        ]
    )
    report = ROOT / "report"
    report.mkdir(exist_ok=True)
    (report / "PERIODIC-RETRAINING.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
