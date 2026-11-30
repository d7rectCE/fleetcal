"""Replay frozen daily monitors on chronological UCI household energy records."""

import argparse
import hashlib
import json
import platform
import runpy
from pathlib import Path
from zipfile import ZipFile

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from fleetcal import LossPathPolicy

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE / "input/uci-235.zip"
SHA = "9f84b46ade8a2d8e1286ec4b2b6c2987a45a755c59f263be3b3b3d10dfbda3ff"
E84 = runpy.run_path(str(HERE.parent / "E84-tail-preservation/replay.py"))
E82, E81 = E84["E82"], E84["E81"]
METHODS = ("quarter", "closing", "annual", "parallel")
COLUMNS = ("Global_active_power", "Sub_metering_3")
MODELS = ("active_power", "sub_metering_3")
SEEDS = (78501, 78502)
LEVEL = 0.025
HORIZON = 24


def load():
    with ARCHIVE.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA:
            raise ValueError("Unexpected original UCI archive")
    with ZipFile(ARCHIVE) as archive, archive.open("household_power_consumption.txt") as stream:
        data = pd.read_csv(
            stream, sep=";", usecols=("Date", "Time", *COLUMNS), na_values="?", dtype={name: float for name in COLUMNS}
        )
    timestamp = pd.to_datetime(data["Date"] + " " + data["Time"], format="%d/%m/%Y %H:%M:%S")
    delta = timestamp.diff().iloc[1:]
    if len(timestamp) != 2_075_259 or not (delta == pd.Timedelta(minutes=1)).all():
        raise ValueError("Unexpected source rows or minute grid")
    dates = pd.date_range(timestamp.iloc[0].normalize(), timestamp.iloc[-1].normalize(), freq="D")
    hours = pd.date_range(dates[0], dates[-1] + pd.Timedelta(hours=23), freq="h")
    paired = data.loc[:, COLUMNS]
    paired = paired.where(paired.notna().all(axis=1))
    paired.index = timestamp
    group = paired.resample("h")
    counts = group.count().reindex(hours, fill_value=0).to_numpy()[:, 0]
    means = group.mean().reindex(hours).to_numpy() * np.array((1, 60))
    means[counts < 48] = np.nan
    return dates, means.reshape(-1, HORIZON, len(COLUMNS)), counts.reshape(-1, HORIZON)


def prepare(dates, values, counts):
    workday = dates.day_of_week < 5
    covered = (counts >= 48).sum(axis=1) >= 22
    by_year = {year: np.asarray((dates.year == year) & covered) for year in range(2007, 2011)}
    forecast_training = by_year[2007] & workday
    forecasts = np.stack(
        [np.nanmedian(values[forecast_training & (dates.month == month)], axis=0) for month in range(1, 13)]
    )
    if not np.isfinite(forecasts).all():
        raise ValueError("A monthly hourly forecast has no training support")
    losses = np.abs(values - forecasts[dates.month - 1]).transpose(2, 0, 1)
    bands = {
        "forecast_train": np.flatnonzero(forecast_training),
        "score_train": np.flatnonzero(by_year[2008] & workday),
        "bank": np.flatnonzero(by_year[2009] & workday),
        "test": np.flatnonzero(by_year[2010]),
    }
    complete = (counts >= 48).sum(axis=1)
    average = np.divide(
        np.nansum(losses, axis=-1),
        complete,
        out=np.full(losses.shape[:2], np.nan),
        where=complete > 0,
    )
    fit = bands["score_train"]
    target = np.stack([1.5 * np.nanmedian(average[:, fit[dates[fit].quarter == q]], axis=1) for q in range(1, 5)])
    eligible = (average >= target[dates.quarter - 1].T) & ~workday & covered
    return losses, workday, bands, target, eligible, forecasts


def monitor(dates, loss, bands, smoke):
    bank, test = bands["bank"], bands["test"]
    fitted = E84["fit"](loss[:, bands["score_train"]], 6, vectorize=False)
    main = LossPathPolicy(HORIZON, range(6, HORIZON + 1), minimum_targets=6)
    closing = LossPathPolicy(HORIZON, (HORIZON,), minimum_targets=6)
    mean_score = E81["score_paths"](loss, main)
    last_score = E81["score_paths"](loss, closing)
    variants, _ = E84["replay"](loss, 6, fitted, vectorize=False)
    scores = np.stack((mean_score, last_score, mean_score, variants[-1]))
    thresholds = np.empty((len(METHODS), len(MODELS), 4))
    bank_size = np.empty((len(METHODS), 4), dtype=int)
    for m, (method, path) in enumerate(zip(METHODS, scores, strict=True)):
        for i in range(4):
            relevant = bank if method == "annual" else bank[dates[bank].quarter == i + 1]
            bank_size[m, i] = len(relevant)
            null = path[:, relevant].max(axis=-1)
            thresholds[m, :, i] = [E82["calibrate"](row, HORIZON, LEVEL) for row in null]
    alarms = E81["crossings"](scores[:, :, test], thresholds[:, :, dates[test].quarter - 1, None])
    if smoke:
        check(dates, loss, bands, fitted, mean_score, variants, thresholds, alarms)
    return thresholds, bank_size, alarms, scores[0][:, test].max(axis=-1)


def check(dates, loss, bands, fitted, mean_score, variants, thresholds, alarms):
    for (key, idx), year in zip(bands.items(), range(2007, 2011), strict=True):
        assert len(idx) > 0 and set(dates[idx].year) == {year}, key
    for q in range(1, 5):
        relevant = bands["bank"][dates[bands["bank"]].quarter == q]
        rank = (len(relevant) + 1) // 40
        if rank:
            ordered = np.sort(mean_score[:, relevant].max(axis=-1), axis=-1)
            np.testing.assert_array_equal(ordered[:, -rank], thresholds[0, :, q - 1])
    np.testing.assert_array_equal((alarms[1] != 0) & (alarms[1] != 24), False)
    checks = bands["test"][:4]
    altered = loss[:, checks].copy()
    altered[:, :, 12:] += 1e5
    revised, _ = E84["replay"](altered, 6, fitted, vectorize=False)
    np.testing.assert_array_equal(revised[..., :12], variants[:, :, checks, :12])
    altered[0] += 1e5
    revised, _ = E84["replay"](altered, 6, fitted, vectorize=False)
    np.testing.assert_array_equal(revised[:, 1, :, :12], variants[:, 1, checks, :12])
    policy = LossPathPolicy(HORIZON, range(6, HORIZON + 1), minimum_targets=6)
    revised_mean = E81["score_paths"](altered, policy)
    np.testing.assert_array_equal(revised_mean[1, :, :12], mean_score[1, checks, :12])


def weekly(dates, numerator, denominator):
    weekly = dates.to_period("W-SUN")
    num = pd.DataFrame(numerator.T).groupby(weekly).sum().to_numpy()
    den = pd.DataFrame(denominator.T).groupby(weekly).sum().to_numpy()
    output = []
    for seed in SEEDS:
        random = np.random.default_rng(seed)
        chosen = random.integers(0, len(den), size=(4000, len(den)))
        bottom = den[chosen].sum(axis=1)
        top = num[chosen].sum(axis=1)
        ratio = np.divide(top, bottom, out=np.full_like(top, np.nan, dtype=float), where=bottom > 0)
        out = []
        for row in ratio.T:
            valid = row[np.isfinite(row)]
            out.append(np.quantile(valid, (0.05, 0.95)).tolist() if len(valid) else [None, None])
        output.append(out)
    return output


def summarize(dates, workday, bands, target, eligible, alarms, bank_size, smoke):
    test = bands["test"]
    weekdays = workday[test]
    known_target = eligible[:, test]
    output = {}
    for i, method in enumerate(METHODS):
        result = {}
        for q in (*range(1, 5), "year"):
            selected = np.ones(len(test), dtype=bool) if q == "year" else dates[test].quarter == q
            if smoke:
                selected = selected & np.isin(
                    test, np.r_[test[selected & weekdays][:2], test[selected & ~weekdays][:2]]
                )
            if not selected.any():
                continue
            chosen = weekdays[selected]
            alert = alarms[i][:, selected]
            wanted = known_target[:, selected]
            reference = int(chosen.sum())
            false = ((alert > 0) & chosen).sum(axis=1)
            clean = ((alert > 0) & chosen).astype(int)
            hit = (alert > 0) & wanted
            stamp = dates[test[selected]]
            park_count = clean.sum(axis=0)
            healthy = np.broadcast_to(chosen, clean.shape)
            mixed = false / reference if reference else (None, None)
            result[str(q)] = {
                "healthy_periods": reference,
                "bank": bank_size[i].tolist() if q == "year" else int(bank_size[i, q - 1]),
                "weekends": int((~chosen).sum()),
                "false": false.tolist(),
                "park_ev": float(false.sum() / reference) if reference else None,
                "mixed_healthy": list(mixed),
                "risk_weekly": weekly(stamp, np.vstack((clean, park_count)), np.vstack((healthy, chosen))),
                "target": target.tolist() if q == "year" else target[q - 1].tolist(),
                "effects": E81["summarize"](reference, false, alert, wanted, (12, 24), 12),
                "power_weekly": weekly(stamp, hit, wanted),
            }
        annual = result["year"]
        year_risk = annual["healthy_periods"] > 0 and (
            20 * sum(annual["false"]) <= annual["healthy_periods"]
            and all(40 * k <= annual["healthy_periods"] for k in annual["false"])
        )
        passes = [
            q
            for q in range(1, 5)
            if str(q) in result and result[str(q)]["bank"] >= 39 and result[str(q)]["effects"][-1]["passes"]
        ]
        output[method] = {"collections": result, "passes_quarters": passes, "year_risk_pass": year_risk}
    return output


def chart(result, path):
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.7), layout="constrained")
    labels = ("Квартальный", "Закрытие", "Годовой", "Два канала")
    for j, (method, label) in enumerate(zip(METHODS, labels, strict=True)):
        rows = result[method]["collections"]
        cohorts = [rows[str(q)] for q in range(1, 5)]
        x = np.arange(1, 5) + 0.16 * (j - 1.5)
        risks = [x["park_ev"] for x in cohorts]
        powers = [
            min(
                (h / n for h, n in zip(row["effects"][-1]["hit"], row["effects"][-1]["target"], strict=True) if n),
                default=np.nan,
            )
            for row in cohorts
        ]
        axes[0].scatter(x, risks, label=label)
        axes[1].scatter(x, powers)
    for axis, threshold, label in zip(
        axes, (0.05, 0.60), ("Ложных адресов за день", "Меньшая доля в срок"), strict=True
    ):
        axis.axhline(threshold, color="0.4", linestyle="--")
        axis.set_xticks(range(1, 5), ("I", "II", "III", "IV"))
        axis.set_xlabel("Квартал 2010")
        axis.set_ylabel(label)
        axis.grid(alpha=0.2, axis="y")
    axes[0].legend(fontsize=8)
    fig.savefig(path, dpi=170)
    plt.close(fig)


def test_frontier(dates, maxima, workday, eligible):
    """Describe the most permissive constant threshold satisfying observed local counts."""
    result = {}
    for quarter in range(1, 5):
        selected = dates.quarter == quarter
        clean = maxima[:, selected & workday]
        if clean.shape[1] == 0:
            continue
        permitted = clean.shape[1] // 40
        cutoff = np.sort(clean, axis=-1)[:, -(permitted + 1)]
        opportunities = eligible[:, selected]
        successes = (maxima[:, selected] > cutoff[:, None]) & opportunities
        result[str(quarter)] = {
            "threshold": cutoff.tolist(),
            "maximum_hits": successes.sum(axis=1).tolist(),
            "target": opportunities.sum(axis=1).tolist(),
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    dates, values, counts = load()
    losses, weekdays, bands, goals, eligible, forecasts = prepare(dates, values, counts)
    thresholds, bank_size, alarms, maxima = monitor(dates, losses, bands, args.smoke)
    output = summarize(dates, weekdays, bands, goals, eligible, alarms, bank_size, args.smoke)
    if not args.smoke:
        folder = HERE / "results"
        folder.mkdir(exist_ok=True)
        result = {
            "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
            "dates": [str(dates[0].date()), str(dates[-1].date())],
            "sizes": {name: len(value) for name, value in bands.items()},
            "models": MODELS,
            "methods": output,
            "test_frontier_diagnostic": test_frontier(
                dates[bands["test"]], maxima, weekdays[bands["test"]], eligible[:, bands["test"]]
            ),
        }
        (folder / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        np.savez_compressed(
            folder / "paths.npz",
            dates=dates.to_numpy(),
            values=values,
            counts=counts,
            losses=losses,
            eligible=eligible,
            thresholds=thresholds,
            bank_size=bank_size,
            forecasts=forecasts,
            alarms=alarms,
            **bands,
        )
        chart(output, folder / "comparison.png")
    print(json.dumps({"smoke": args.smoke, "sizes": {name: len(value) for name, value in bands.items()}}))


if __name__ == "__main__":
    main()
