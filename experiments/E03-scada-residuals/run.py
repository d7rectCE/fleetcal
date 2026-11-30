"""Fit fixed one-hour SCADA forecasts and build the E03 residual passport."""

import argparse
import hashlib
import json
import platform
import re
import time
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from diagnostics import LAGS, describe_signal, safe_corr, seasonal_scores
from scada import (
    POWER,
    TIME,
    WIND,
    count_windows,
    fit_ridge_spline,
    hourly_telemetry,
    member_index,
    predict_ridge_spline,
    prepare_features,
    read_member,
    status_intervals,
)

ROOT = Path(__file__).resolve().parent
TRAIN, REFERENCE, DEVELOPER, HOLDOUT = 2019, 2020, 2021, 2022
YEARS = (TRAIN, REFERENCE, DEVELOPER, HOLDOUT)
MASKS = ("healthy_soft", "healthy_strict")
SELECTION_GAIN = 0.02
EVENT_COLUMNS = ["Timestamp start", "Timestamp end", "Status", "Message", "IEC category"]


def read_turbine(name, farm, turbine):
    events = []
    frames = {}
    audit = []
    for year in YEARS:
        matches = []
        for archive_name, size, _ in farm["files"][str(year)]:
            assigned = re.search(r"_WT(\d+)-(\d+)_", archive_name)
            if assigned and not int(assigned[1]) <= turbine <= int(assigned[2]):
                continue
            path = ROOT / "data" / archive_name
            if not path.is_file() or path.stat().st_size != size:
                raise FileNotFoundError(f"Verified input missing: {path}. Run download.py.")
            with zipfile.ZipFile(path) as archive:
                members = member_index(archive, name)
                key = ("turbine_data", turbine)
                event_key = ("status", turbine)
                if key in members:
                    raw = read_member(archive, members[key], TIME, [TIME, WIND, POWER])
                    frame, telemetry_audit = hourly_telemetry(raw, year, farm["rated_kw"])
                    raw_events = read_member(archive, members[event_key], "Timestamp start", EVENT_COLUMNS)
                    intervals, event_audit = status_intervals(raw_events)
                    matches.append((frame, intervals, {**telemetry_audit, **event_audit, "archive": archive_name}))
        if len(matches) != 1:
            raise ValueError(f"{name} {turbine} {year}: expected exactly one export, found {len(matches)}")
        frame, intervals, counts = matches[0]
        frames[year] = frame
        begins_in_export = intervals["start"].dt.year.eq(year)
        counts["events_start_outside_export_year"] = int((~begins_in_export).sum())
        events.append(intervals.loc[begins_in_export])
        audit.append({"year": year, **counts})
    return {
        year: prepare_features(frames[year], pd.concat(events[: index + 1], ignore_index=True), farm["rated_kw"])
        for index, year in enumerate(YEARS)
    }, audit


def forecast_against_train(frames, mask):
    train = frames[TRAIN].loc[frames[TRAIN][mask]]
    if len(train) < 1000:
        raise ValueError(f"Only {len(train)} training hours for {mask}")
    groups = train.groupby(np.floor(train["lag_wind"]))["power_pu"].agg(["size", "median"])
    groups = groups.loc[groups["size"] >= 30]
    if len(groups) < 2:
        raise ValueError(f"Too few populated wind bins for {mask}")

    fit = fit_ridge_spline(train)

    predictions = {}
    for year, frame in frames.items():
        wind = frame["lag_wind"].to_numpy()
        curve = np.interp(wind, groups.index.to_numpy() + 0.5, groups["median"].to_numpy())
        predictions[year] = pd.DataFrame(
            {
                "curve": curve.clip(0, 1.15),
                "ridge_spline": predict_ridge_spline(frame, fit),
                "persistence": frame["lag_power_pu"],
            },
            index=frame.index,
        )
    loss = predictions[DEVELOPER].sub(frames[DEVELOPER]["power_pu"], axis=0).abs()
    compare = loss.loc[frames[DEVELOPER][mask]].dropna()
    if len(compare) < 100:
        raise ValueError(f"Only {len(compare)} comparison hours for {mask}")
    mae = compare.mean()
    winner = "ridge_spline" if mae["ridge_spline"] <= (1 - SELECTION_GAIN) * mae["curve"] else "curve"
    return predictions, winner, {**mae.to_dict(), "selected": winner, "n_develop": len(compare)}


def model_turbine(frames):
    models = {}
    selections = []
    for mask in MASKS:
        try:
            predictions, winner, summary = forecast_against_train(frames, mask)
        except ValueError as error:
            selections.append({"mask": mask, "selected": "ineligible", "reason": str(error)})
            continue
        models[mask] = (predictions, winner)
        selections.append({"mask": mask, **summary})
    return models, selections


def coverage_for(frames, mask):
    counts = {}
    for year in YEARS:
        series = frames[year][mask].to_numpy()
        near, full = count_windows(series)
        counts[year] = {"hours": int(series.sum()), "windows_95": near, "windows_complete": full}
    eligible = (
        counts[TRAIN]["hours"] >= 1000
        and counts[REFERENCE]["hours"] >= 2000
        and all(counts[year]["windows_95"] >= 3 for year in [REFERENCE, DEVELOPER])
    )
    return eligible, counts


def save_residuals(frames, models, selections, directory, identifier):
    frame_rows = []
    for year, frame in frames.items():
        output = frame.copy()
        output["target_year"] = year
        output["forecast_nominal_utc"] = output.index
        output["fact_nominal_utc"] = output.index + pd.Timedelta(hours=1)
        for mask, (forecasts, winner) in models.items():
            for method in forecasts[year].columns:
                output[f"prediction_{mask}_{method}"] = forecasts[year][method]
            output[f"r_{mask}"] = output["power_pu"] - forecasts[year][winner]
            output[f"loss_{mask}"] = output[f"r_{mask}"].abs()
        frame_rows.append(output)
    combined = pd.concat(frame_rows)
    destination = directory / f"{identifier}.csv.gz"
    temporary = destination.with_suffix(".tmp.gz")
    combined.to_csv(temporary, compression={"method": "gzip", "mtime": 1}, float_format="%.9g")
    temporary.replace(destination)

    coverage = []
    descriptors = []
    seasonal = []
    for selection in selections:
        mask = selection["mask"]
        eligible, counts = coverage_for(frames, mask)
        eligible = eligible and mask in models
        coverage.extend({"mask": mask, "year": year, "eligible": eligible, **value} for year, value in counts.items())
        if mask not in models:
            continue
        for year in (REFERENCE, DEVELOPER):
            valid = frame_rows[YEARS.index(year)][mask]
            for signal, column in [("signed", f"r_{mask}"), ("absolute", f"loss_{mask}")]:
                values = frame_rows[YEARS.index(year)][column].where(valid)
                descriptors.append({"mask": mask, "year": year, "signal": signal, **describe_signal(values)})
        reference = frame_rows[YEARS.index(REFERENCE)]
        develop = frame_rows[YEARS.index(DEVELOPER)]
        support, scores = seasonal_scores(
            reference[f"loss_{mask}"].where(reference[mask]), develop[f"loss_{mask}"].where(develop[mask])
        )
        for score in scores:
            seasonal.append({"mask": mask, "eligible": eligible, **support.get(score["method"], {}), **score})
    return coverage, descriptors, seasonal, combined


def save_table(rows, directory, name):
    columns = None
    if not rows and name == "seasonality":
        columns = ["farm", "turbine", "mask", "eligible", "method", "quarter", "improvement"]
    if not rows and name == "residual_summary":
        columns = ["farm", "turbine", "mask", "year", "signal"]
    pd.DataFrame(rows, columns=columns).to_csv(directory / f"{name}.csv", index=False, float_format="%.9g")


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def panel_summary(residuals):
    rows = []
    for farm, panel in residuals.items():
        for year in (REFERENCE, DEVELOPER):
            for column in ("r_healthy_soft", "loss_healthy_soft"):
                parts = {
                    turbine: data.loc[data["target_year"] == year, column].where(
                        data.loc[data["target_year"] == year, "healthy_soft"]
                    )
                    for turbine, data in panel.items()
                    if column in data
                }
                for ix, left in enumerate(parts):
                    for right in list(parts)[ix + 1 :]:
                        a, b = parts[left].to_numpy(), parts[right].to_numpy()
                        rows.append(
                            {
                                "farm": farm,
                                "year": year,
                                "signal": column,
                                "left": left,
                                "right": right,
                                "pairs": int((np.isfinite(a) & np.isfinite(b)).sum()),
                                "correlation": safe_corr(a, b),
                            }
                        )
    return rows


def create_report(directory, report_dir, turbine_count, elapsed):
    coverage = pd.read_csv(directory / "coverage.csv")
    scores = pd.read_csv(directory / "seasonality.csv")
    summary = pd.read_csv(directory / "residual_summary.csv")
    selections = pd.read_csv(directory / "forecast_selection.csv")
    lines = [
        "# E03. Прогнозы SCADA и паспорт ошибки",
        "",
        f"Обработано турбин: {turbine_count}. Время расчёта без выгрузки: {elapsed:.1f} с.",
        "",
        "Начало и конец часа обозначают номинальную доступность прогноза и факта. Задержки публикации не известны.",
        "Маска здоровья ретроспективная. Остатки 2022 сформированы, статистики ошибок этого года не открывались.",
        "",
        "## Покрытие",
        "",
        "| Парк | Маска | Пригодно турбин | Полные 720 ч в опоре | ≥95% в опоре | ≥95% в разработке | ≥95% в удержанном году |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for (farm, mask), group in coverage.groupby(["farm", "mask"]):
        ref = group.loc[group["year"] == REFERENCE]
        dev = group.loc[group["year"] == DEVELOPER]
        test = group.loc[group["year"] == HOLDOUT]
        lines.append(
            f"| {farm} | {mask} | {int(ref['eligible'].sum())}/{len(ref)} | {ref['windows_complete'].sum()} | "
            f"{ref['windows_95'].sum()} | {dev['windows_95'].sum()} | {test['windows_95'].sum()} |"
        )
    site_pass = (
        coverage.loc[(coverage["year"] == REFERENCE) & (coverage["mask"] == "healthy_soft")]
        .groupby("farm")["eligible"]
        .any()
    )
    lines.extend(
        [
            "",
            "H03a по основной маске: "
            + ("прошла." if len(site_pass) == 2 and site_pass.all() else "условие двух парков не установлено."),
            "",
        ]
    )
    lines.extend(
        [
            "## Сезонность на данных разработки",
            "",
            "Числа — медианное относительное изменение MAE прогноза потери по пригодным турбинам, в процентах.",
            "",
            "| Парк | Профиль | Турбин | I кв. | II кв. | III кв. | IV кв. | Проходит 2% в трёх кварталах |",
            "|---|---|---:|---:|---:|---:|---:|---|",
        ]
    )
    eligible = scores.loc[scores["mask"].eq("healthy_soft")]
    for farm in coverage["farm"].unique():
        for method in ("daily", "weekly"):
            group = eligible.loc[eligible["farm"].eq(farm) & eligible["method"].eq(method)]
            group = group.loc[group.groupby("turbine")["quarter"].transform("nunique") == 4]
            if group.empty:
                lines.append(f"| {farm} | {method} | 0 | — | — | — | — | недостаточно пригодных циклов |")
                continue
            values = 100 * group.groupby("quarter")["improvement"].median().reindex(range(1, 5))
            passed = int(values.ge(2).sum()) >= 3
            lines.append(
                f"| {farm} | {method} | {group['turbine'].nunique()} | "
                + " | ".join(f"{number:.2f}" for number in values)
                + f" | {'да' if passed else 'нет'} |"
            )
    lines.extend(
        [
            "",
            "## Диагностика остатков",
            "",
            "Основная маска, опора 2020 г. В таблице медианы по турбинам.",
            "",
            "| Парк | Сигнал | ACF 1 ч | ACF 24 ч | ACF 168 ч | Хвостовое отношение | Месячный max/min SD |",
            "|---|---|---:|---:|---:|---:|---:|",
        ]
    )
    subset = summary.loc[(summary["year"] == REFERENCE) & (summary["mask"] == "healthy_soft")]
    for (farm, name), group in subset.groupby(["farm", "signal"]):
        metrics = group[["acf_1h", "acf_24h", "acf_168h", "outer_to_inner_span", "month_sd_ratio"]].median()
        lines.append(f"| {farm} | {name} | " + " | ".join(f"{number:.3f}" for number in metrics) + " |")
    lines.extend(
        [
            "",
            "## Прогнозы на данных разработки",
            "",
            "| Парк | Кривая MAE | Ridge MAE | Постоянство MAE | Выбрано ridge |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    for farm, selection in selections.loc[selections["mask"].eq("healthy_soft")].groupby("farm"):
        errors = selection.reindex(columns=["curve", "ridge_spline", "persistence"]).median()
        lines.append(
            f"| {farm} | "
            + " | ".join(f"{number:.4f}" for number in errors)
            + f" | {int(selection['selected'].eq('ridge_spline').sum())}/{len(selection)} |"
        )
    report_dir.mkdir(exist_ok=True)
    if not subset.empty and {"acf_1h", "acf_24h", "acf_168h"}.issubset(subset.columns):
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        from matplotlib.figure import Figure

        fig = Figure(figsize=(7.4, 4), layout="constrained")
        FigureCanvasAgg(fig)
        ax = fig.subplots()
        for (farm, signal), group in subset.groupby(["farm", "signal"]):
            curve = group[[f"acf_{lag}h" for lag in LAGS]].median()
            ax.plot(LAGS, curve, marker="o", label=f"{farm} · {signal}")
        ax.set(xscale="log", xlabel="Лаг, ч", ylabel="Медианная корреляция")
        ax.axhline(0, color="#999999", linewidth=0.8)
        ax.legend()
        fig.savefig(report_dir / "residual-acf.png", dpi=150)
        lines.extend(["", "![Автокорреляция ошибок по паркам](residual-acf.png)"])
    lines.extend(["", "Числовые CSV и полные часовые сетки с масками находятся в выходном каталоге.", ""])
    (report_dir / "REPORT.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    start = time.perf_counter()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    directory = ROOT / ("smoke" if args.smoke else "results")
    directory.mkdir(exist_ok=True)
    archives = json.loads((ROOT / "archives.json").read_text(encoding="utf-8"))
    output = {
        key: [] for key in ["telemetry_audit", "forecast_selection", "coverage", "residual_summary", "seasonality"]
    }
    residuals = {}
    smoke_units = {"Kelmarsh": [1], "Penmanshiel": [1, 11]}
    for name, farm in archives.items():
        panel = residuals.setdefault(name, {})
        for turbine in smoke_units[name] if args.smoke else farm["turbines"]:
            frames, audit = read_turbine(name, farm, turbine)
            models, selections = model_turbine(frames)
            stats, descriptors, seasons, combined = save_residuals(
                frames, models, selections, directory, f"{name}_{turbine:02}"
            )
            panel[turbine] = combined
            for key, rows in zip(output, (audit, selections, stats, descriptors, seasons), strict=True):
                output[key].extend({"farm": name, "turbine": turbine, **row} for row in rows)
            print(f"{name} {turbine:02}: {len(combined)} calendar hours", flush=True)
    for key, rows in output.items():
        save_table(rows, directory, key)
    save_table(panel_summary(residuals), directory, "panel")
    elapsed = time.perf_counter() - start
    count = sum(map(len, residuals.values()))
    create_report(directory, directory if args.smoke else ROOT / "report", count, elapsed)
    manifest = {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "split": dict(zip(["train", "reference", "develop", "holdout"], YEARS, strict=True)),
        "inputs_sha256": sha256(ROOT / "archives.json"),
        "turbines": count,
        "elapsed_seconds": elapsed,
        "sources_sha256": {source: sha256(ROOT / source) for source in ["scada.py", "diagnostics.py", "run.py"]},
        "results_sha256": {
            path.name: sha256(path) for path in sorted(directory.iterdir()) if path.suffix in {".gz", ".csv"}
        },
    }
    (directory / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
