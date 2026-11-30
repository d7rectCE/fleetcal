"""Assess lagged wind context for frozen forecast errors on two measured wind farms."""

import argparse
import hashlib
import json
import platform
import runpy
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zipfile import ZipFile

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
E108_ROOT = HERE.parent / "E108-scada-confirmed-path"
E108 = runpy.run_path(str(E108_ROOT / "replay.py"))
E88 = E108["E88"]
E107 = runpy.run_path(str(HERE.parent / "E107-scada-status-audit" / "audit.py"))
E03 = E107["E03"]
SCADA = runpy.run_path(str(E03 / "scada.py"))
PREDICTION = "prediction_healthy_soft_ridge_spline"
VARIABLES = ("lag_wind", "lag_change")
EDGES = np.array([4.0, 7.0, 10.0, 13.0])
SCORES = E108["SCORES"]
RULES = ("raw", "wind", "wind_change")


def read_late(archive, member, year, rated):
    grid = E107["grid_for"](year)
    keys = pd.Index(grid.strftime("%Y-%m-%d %H:%M:%S"))
    names = (SCADA["TIME"], SCADA["WIND"], SCADA["POWER"])
    values = np.full((len(grid), 2), np.nan)
    conflict = np.zeros_like(values, dtype=bool)
    previous, end = -1, -1
    blocks = []
    with archive.open(member) as stream:
        header = E107["header"](stream, member)
        columns = [header.index(name) for name in names]
        for batch in pd.read_csv(
            stream, header=None, usecols=columns, dtype={i: float for i in columns[1:]}, chunksize=100000
        ):
            positions = keys.get_indexer(batch[columns[0]])
            assert (positions >= 0).all()
            blocks.extend(E107["check_positions"](positions, previous).tolist())
            previous = int(positions[-1])
            end, later = E107["reconcile"](values, conflict, positions, batch[columns[1:]].to_numpy(), end)
            assert not later.any() and not conflict.any()
    blocks.append(previous + 1)
    assert len(blocks) > 1 and blocks == [*range(blocks[0], len(grid), blocks[0]), len(grid)]
    table = pd.DataFrame({names[0]: grid, names[1]: values[:, 0], names[2]: values[:, 1]})
    hourly, _ = SCADA["hourly_telemetry"](table, year, rated)
    intervals = pd.DataFrame(
        {
            key: pd.Series(dtype=dtype)
            for key, dtype in (
                ("start", "datetime64[ns, UTC]"),
                ("end", "datetime64[ns, UTC]"),
                ("soft", bool),
                ("warning", bool),
            )
        }
    )
    return SCADA["prepare_features"](hourly, intervals, rated)


def late_archive(task):
    farm, year, targets, path, size, expected = task
    assert path.stat().st_size == size
    with path.open("rb") as stream:
        assert hashlib.file_digest(stream, "md5").hexdigest() == expected
    output = {}
    with ZipFile(path) as archive:
        selected = [(m, int(match[1])) for m in archive.namelist() if (match := E107["MEMBER"].search(m))]
        for member, turbine in selected:
            if turbine not in targets:
                continue
            frame = read_late(archive, member, year, 2050)
            _, fit, _, _, _ = E88["load_frozen_forecast"](farm, turbine)
            forecast = SCADA["predict_ridge_spline"](frame, fit)
            output[farm, turbine, year] = frame, np.abs(frame.power_pu.to_numpy() - forecast)
            print(f"{farm} {year} turbine {turbine}: wind recovered", flush=True)
    return output


def read_weather(farm, members, smoke, late):
    context, check = [], []
    for turbine in members:
        name = E03 / "results" / f"{farm}_{turbine:02d}.csv.gz"
        columns = ["utc_hour", *VARIABLES, "power_pu", PREDICTION]
        base = pd.read_csv(name, usecols=columns, parse_dates=["utc_hour"], index_col="utc_hour").loc["2020":"2022"]
        assert base.index.equals(E88["hourly_index"](2020, 2023))
        early = np.abs(base.power_pu - base[PREDICTION]).to_numpy()
        remaining = [] if smoke else [late[farm, turbine, year] for year in (2023, 2024)]
        context.append(pd.concat([base, *[frame for frame, _ in remaining]])[list(VARIABLES)].to_numpy())
        check.append(np.concatenate([early, *[loss for _, loss in remaining]]))
    return np.stack(context), np.stack(check)


def estimate(values, selector, calendar, general, parent):
    count = int(selector.sum())
    days = len(np.unique(calendar[selector]))
    if count < 168 or days < 14:
        return parent, count, days
    sample = float(np.median(values[selector]))
    scale = parent + count / (count + 150) * (sample - parent)
    return max(general / 4, scale), count, days


def scales_for(loss, lag, fit, days):
    baseline = np.isfinite(loss) & fit
    assert int(baseline.sum()) >= 168
    general = max(float(np.median(loss[baseline])), 1e-6)
    wind, change = lag.T
    known, available_change = np.isfinite(wind), np.isfinite(change)
    wind_bin = np.searchsorted(EDGES, wind, side="right")
    scales = np.full((2, len(loss)), general)
    settings = []
    for group in range(len(EDGES) + 1):
        current = known & (wind_bin == group)
        scale, count, support = estimate(loss, current & baseline, days, general, general)
        scales[:, current] = scale
        detail = {"wind_bin": group, "scale": scale, "hours": count, "days": support, "subgroups": []}
        for fast in (False, True):
            cell = current & available_change & ((np.abs(change) >= 2) == fast)
            local, count, support = estimate(loss, cell & baseline, days, general, scale)
            scales[1, cell] = local
            detail["subgroups"].append({"fast": fast, "scale": local, "hours": count, "days": support})
        settings.append(detail)
    differences = np.divide(loss, scales)
    np.testing.assert_array_equal(np.isfinite(differences), np.broadcast_to(np.isfinite(loss), differences.shape))
    return differences, {"global": general, "bins": settings}


def diagnostics(calendar, loss, context, healthy, forced, main, results, members):
    mixed = forced.any(axis=0) & healthy.any(axis=0)
    common = healthy.all(axis=0)
    wind, gust = context[..., 0], abs(context[..., 1])
    dates, scope = {}, {}
    for year in (2023, 2024):
        scope[str(year)] = {}
        for group, eligible in (("common", common), ("mixed", mixed)):
            selection = np.flatnonzero(eligible & (calendar.year == year))
            records = []
            review_wind = []
            for j in selection:
                line = {"date": calendar[j].date().isoformat()}
                lag, change = wind[:, j], gust[:, j]
                line["median_lag_wind"] = float(np.nanmedian(lag)) if np.isfinite(lag).any() else None
                line["max_abs_lag_change"] = float(np.nanmax(change)) if np.isfinite(change).any() else None
                line["loss_coverage"] = float(np.isfinite(loss[:, j]).mean())
                false = (main[:, j] > 0) & healthy[:, j]
                line["historical_false"] = int(false.sum())
                line["current_false"] = {
                    name: int(((matrix[:, j] > 0) & healthy[:, j]).sum()) for name, matrix in results.items()
                }
                for i in np.flatnonzero(false):
                    time = int(main[i, j]) - 1
                    if np.isfinite(lag[i, time]) and np.isfinite(change[i, time]):
                        review_wind.append(bool(lag[i, time] >= 13 or change[i, time] >= 2))
                records.append(line)
                if group == "mixed" and false.any():
                    line["historical_first"] = {
                        str(member): int(main[i, j]) for i, member in enumerate(members) if false[i]
                    }
                    dates[line["date"]] = line
            fields = ("median_lag_wind", "max_abs_lag_change", "loss_coverage")
            scope[str(year)][group] = {
                "days": len(selection),
                "summary": {
                    key: np.quantile([r[key] for r in records if r[key] is not None], (0, 0.5, 0.9, 1)).tolist()
                    for key in fields
                },
                "weather_flagged_first": [sum(review_wind), len(review_wind)],
                "records": records,
            }
    return {"groups": scope, "e108_mixed_dates": dates}


def run_farm(farm, contract, losses, status, previous, late, smoke):
    members = contract["members"][:3] if smoke else contract["members"]
    calendar, loss, operational, healthy, forced = E108["restore"](farm, members, losses, status)
    E108["validate_roles"](calendar, healthy, forced, contract, not smoke)
    weather, reconstructed = read_weather(farm, members, smoke, late)
    if smoke:
        keep = calendar.year <= 2022
        calendar, loss, operational, healthy, forced = (
            calendar[keep],
            loss[:, keep],
            operational[:, keep],
            healthy[:, keep],
            forced[:, keep],
        )
    reconstructed = reconstructed.reshape(loss.shape)
    np.testing.assert_array_equal(np.isfinite(reconstructed), np.isfinite(loss))
    np.testing.assert_allclose(reconstructed, loss, rtol=0, atol=1e-7)
    weather = weather.reshape(*loss.shape, 2)
    fit_days = calendar.year == 2020
    day_ids = np.repeat(calendar.asi8, 24)
    altered = np.empty((2, *loss.shape))
    fits = []
    for j in range(len(loss)):
        fit = (operational[j] & (fit_days & healthy[j])[:, None]).ravel()
        ranked, estimated = scales_for(loss[j].ravel(), weather[j].reshape(-1, 2), fit, day_ids)
        altered[:, j] = ranked.reshape(2, *loss[j].shape)
        fits.append(estimated)
    if smoke:
        return {}, {}
    calibration = (calendar.year >= 2021) & (calendar.year <= 2022)
    assert not (fit_days & calibration).any()
    banks, comparison = {}, {}
    arrays = {"lagged_wind": weather, "calendar": calendar.asi8}
    for name, signal in zip(RULES, (loss, *altered), strict=True):
        recorded = {}
        scores = {label: E88["score"](signal, ticks, minimum)[1] for label, ticks, minimum in SCORES}
        banks[name] = E108["assess_bank"](
            calibration, calendar, scores, healthy, forced, contract, members, len(members), recorded
        )
        arrays.update({name + "_" + key: value for key, value in recorded.items()})
        comparison[name] = recorded["hourly_first"]
    args = (calendar, loss, weather, healthy, forced)
    base = previous[f"{farm}_2020-2022_hourly_first"]
    return {
        "members": members,
        "fit": fits,
        "banks": banks,
        "diagnostics": diagnostics(*args, base, comparison, members),
    }, arrays


def plot(results, output):
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.6), layout="constrained", sharey=True)
    x = np.arange(4)
    labels = ("MAE", "Масштаб по ветру", "По ветру и его изменению")
    for ax, (farm, record) in zip(axes, results.items(), strict=True):
        for j, (rule, label) in enumerate(zip(RULES, labels, strict=True)):
            results_by_year = record["banks"][rule]["schedules"]["hourly"]["years"]
            values = [r for year in results_by_year.values() for r in year["park_observed"]]
            ax.bar(x + 0.22 * (j - 1), values, width=0.2, label=label)
        ax.axhline(0.05, ls="--", color="0.4")
        ax.set_title(farm)
        ax.set_xticks(x, ("2023\nОбщий", "2023\nСмешанный", "2024\nОбщий", "2024\nСмешанный"), fontsize=8)
    axes[0].set_ylabel("Ложных адресов за сутки")
    axes[1].legend(fontsize=8)
    fig.savefig(output, dpi=145)
    plt.close(fig)


def small_checks():
    n = 500
    values = np.linspace(0, 10, n)
    lag = np.column_stack((np.tile([3.0, 6.0, np.nan, 15.0], 125), np.ones(n)))
    fit = np.arange(n) < 300
    dates = np.arange(n) // 10
    sample, estim = scales_for(values, lag, fit, dates)
    modified = values.copy()
    modified[300:] += 500
    changed, again = scales_for(modified, lag, fit, dates)
    assert estim == again
    np.testing.assert_array_equal(sample[:, :300], changed[:, :300])
    np.testing.assert_allclose(sample[:, 2], values[2] / estim["global"])
    assert estimate(np.ones(168), np.ones(168, dtype=bool), np.zeros(168), 3.0, 3.0) == (3.0, 168, 1)
    E108["small_checks"]()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    small_checks()
    home = E108["E107"]
    source = json.loads((home / "summary.json").read_text(encoding="utf-8"))["farms"]
    late = {}
    if not args.smoke:
        tasks = [task for task in E107["inputs"]() if task[1] >= 2023]
        with ThreadPoolExecutor(max_workers=4) as executor:
            for bundle in executor.map(late_archive, tasks):
                late.update(bundle)
    results, arrays = {}, {}
    with (
        np.load(E108["E88_ROOT"] / "results/paths.npz", allow_pickle=False) as loss,
        np.load(home / "status.npz", allow_pickle=False) as status,
        np.load(E108_ROOT / "results/paths.npz", allow_pickle=False) as previous,
    ):
        for farm, contract in source.items():
            results[farm], paths = run_farm(farm, contract, loss, status, previous, late, args.smoke)
            arrays.update({f"{farm}_{k}": v for k, v in paths.items()})
    if args.smoke:
        print("Passed training isolation, weather fallback, strict ranks and early loss agreement.")
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    record = {
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
        "farms": results,
    }
    (out / "summary.json").write_text(json.dumps(record, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    np.savez_compressed(out / "paths.npz", **arrays)
    plot(results, out / "comparison.png")


if __name__ == "__main__":
    main()
