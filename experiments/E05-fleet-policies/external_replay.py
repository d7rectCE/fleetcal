"""Replay Evidently and NannyML on matched historical development windows."""

import argparse
import os
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
INPUT = ROOT.parent / "E03-scada-residuals" / "results"
H, WINDOW, TAU, N = 720, 168, 72, 2000
LAST = (H // WINDOW) * WINDOW


def signal_frames(path):
    fields = ["target_year", "healthy_soft", "power_pu", "prediction_healthy_soft_curve"]
    data = pd.read_csv(path, usecols=fields)
    y = data["power_pu"].where(data["healthy_soft"])
    prediction = data["prediction_healthy_soft_curve"].where(data["healthy_soft"])
    values = pd.DataFrame({"y": y, "prediction": prediction})
    ref = values.loc[data["target_year"] == 2020].iloc[:N].reset_index(drop=True)
    dev = values.loc[data["target_year"] == 2021].reset_index(drop=True)
    if len(ref) != N or len(dev) != 8760:
        raise ValueError(f"{path.name}: incomplete calendar grid")
    return ref, dev


def shifted_window(frame, offset):
    changed = frame.copy()
    target = changed["y"].to_numpy().copy()
    prediction = changed["prediction"].to_numpy()
    target[TAU:] = prediction[TAU:] + offset + 1.5 * (target[TAU:] - prediction[TAU:] - offset)
    changed["y"] = target
    return changed


def scores_nannyml(model, monitor, eligible):
    result = model.calculate(monitor.iloc[:LAST]).filter(period="analysis").to_df()
    values = np.asarray(result[("mae", "value")], dtype=float)
    thresholds = np.asarray(result[("mae", "upper_threshold")], dtype=float)
    if (
        len(values) != H // WINDOW
        or not np.isfinite(values[eligible]).all()
        or not np.isfinite(thresholds[eligible]).all()
    ):
        raise RuntimeError("The NannyML result does not cover the intended valid calendar windows")
    return (values > thresholds) & eligible


def scores_evidently(report, reference, monitor, eligible, prepare):
    alarms = np.zeros(len(eligible), dtype=bool)
    for i in np.flatnonzero(eligible):
        frame = monitor.iloc[i * WINDOW : (i + 1) * WINDOW]
        current = prepare(frame)
        snapshot = report.run(current, reference).dict()
        metric = snapshot["metrics"][0]["value"]
        if not np.isfinite(metric):
            raise RuntimeError("Evidently returned a nonfinite distance")
        alarms[i] = metric >= 0.1
    return alarms


def first_alarm(scores):
    indices = np.flatnonzero(scores)
    return int((indices[0] + 1) * WINDOW - 1) if len(indices) else H


def run(smoke):
    os.environ["DO_NOT_TRACK"] = "1"
    os.environ["NML_DISABLE_USAGE_LOGGING"] = "1"
    begin_imports = time.perf_counter()
    import evidently
    import nannyml
    from evidently import DataDefinition, Dataset, Report
    from evidently.metrics import ValueDrift

    import_seconds = time.perf_counter() - begin_imports
    columns = DataDefinition(numerical_columns=["loss"])

    def prepare(frame):
        loss = (frame["y"] - frame["prediction"]).abs().dropna()
        return Dataset.from_pandas(pd.DataFrame({"loss": loss}), data_definition=columns)

    selected = sorted(INPUT.glob("*.csv.gz"))
    if len(selected) != 20:
        raise ValueError("E03 must supply all 20 turbines")
    if smoke:
        selected = [INPUT / "Kelmarsh_01.csv.gz", INPUT / "Kelmarsh_02.csv.gz", INPUT / "Penmanshiel_11.csv.gz"]
    details = []
    fits = []
    for path in selected:
        turbine = path.name.partition(".")[0]
        farm = turbine.split("_")[0]
        reference, develop = signal_frames(path)
        mean = (reference["y"] - reference["prediction"]).mean()
        start = time.perf_counter()
        ref_dataset = prepare(reference)
        ev = Report([ValueDrift(column="loss", method="wasserstein", threshold=0.1)])
        fits.append({"turbine": turbine, "method": "Evidently", "seconds": time.perf_counter() - start})
        start = time.perf_counter()
        nml = nannyml.PerformanceCalculator(
            y_pred="prediction", y_true="y", problem_type="regression", metrics=["mae"], chunk_size=WINDOW
        )
        nml.fit(reference)
        fits.append({"turbine": turbine, "method": "NannyML", "seconds": time.perf_counter() - start})
        windows = range(2 if smoke else len(develop) // H)
        for i in windows:
            intact = develop.iloc[i * H : (i + 1) * H].reset_index(drop=True)
            eligible = intact["y"].iloc[:LAST].notna().to_numpy().reshape(-1, WINDOW).sum(axis=1) >= 135
            for mode, monitor in [("proxy", intact), ("scale", shifted_window(intact, mean))]:
                for name, evaluate, arguments in (
                    ("Evidently", scores_evidently, (ev, ref_dataset, monitor, eligible, prepare)),
                    ("NannyML", scores_nannyml, (nml, monitor, eligible)),
                ):
                    start = time.perf_counter()
                    alarm = first_alarm(evaluate(*arguments)) if eligible.any() else H
                    details.append(
                        {
                            "farm": farm,
                            "turbine": turbine,
                            "period": i,
                            "mode": mode,
                            "method": name,
                            "available_windows": int(eligible.sum()),
                            "alarm": alarm,
                            "seconds": time.perf_counter() - start,
                        }
                    )
        print(turbine, "processed", flush=True)
    print(f"Evidently {evidently.__version__}; NannyML {nannyml.__version__}; imports {import_seconds:.3f} s")
    return pd.DataFrame(details), pd.DataFrame(fits), import_seconds


def summarize(results, fits, imports):
    lines = [
        "# E05A. Внешние детекторы на SCADA-данных разработки",
        "",
        f"Импорт двух библиотек: {imports:.2f} с. Измерено настенное время на одном процессе.",
        "",
        "| Парк | Метод | Покрытие периодов | Первых флагов на парк в среднем | Найдено изменений | Медиана задержки, ч | Медиана исполнения периода, мс |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for (farm, method), rows in results.groupby(["farm", "method"]):
        proxy = rows.loc[rows["mode"] == "proxy"]
        change = rows.loc[rows["mode"] == "scale"]
        count = proxy["alarm"].lt(H).groupby(proxy["period"]).sum().mean()
        coverage = proxy["available_windows"].gt(0).mean()
        detected = change["alarm"].between(TAU, H - 1)
        delay = (change.loc[detected, "alarm"] - TAU).median()
        elapsed = proxy.loc[proxy["available_windows"].gt(0), "seconds"].median() * 1000
        lines.append(
            f"| {farm} | {method} | {coverage:.1%} | {count:.3f} | "
            f"{int(detected.sum())}/{len(change)} | {delay:.1f} | {elapsed:.2f} |"
        )
    lines.extend(["", "Медиана подготовки опоры по всем турбинам:", ""])
    for mode, group in fits.groupby("method"):
        lines.append(f"- {mode} — {group['seconds'].median() * 1000:.2f} мс.")
    lines.extend(
        [
            "",
            (
                "Оба метода получают одни и те же пригодные календарные окна. "
                "Флаги прокси-нуля считаются по целой панели и не являются подтверждёнными ложными тревогами. "
                "Wasserstein реагирует на изменение распределения, а выбранное правило NannyML — на рост MAE. "
                "2022 год удержан от сравнения."
            ),
            "",
        ]
    )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    destination = ROOT / ("smoke" if args.smoke else "results")
    destination.mkdir(exist_ok=True)
    results, fits, imports = run(args.smoke)
    results.to_csv(destination / "external-replay.csv", index=False)
    fits.to_csv(destination / "external-fit-cost.csv", index=False)
    report = destination if args.smoke else ROOT / "report"
    report.mkdir(exist_ok=True)
    (report / "EXTERNAL-REPLAY.md").write_text(summarize(results, fits, imports), encoding="utf-8")


if __name__ == "__main__":
    main()
