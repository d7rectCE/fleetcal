"""Measure past-only recalibration of fixed bike-demand loss paths."""

import argparse
import json
import runpy
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from fleetcal import LossPathPolicy

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "E78-bike-sharing-chronological"
SOURCE = runpy.run_path(str(PREVIOUS / "replay.py"))
MODES = ("fixed", "recent60", "lag_temperature")
NAMES = SOURCE["NAMES"]
SEEDS = (78001, 78002)
MINIMUM = 18
LEVEL = 0.025


def lag_temperature(weather):
    usable = np.isfinite(weather).all(axis=2)
    values = np.where(usable, weather[:, :, 0], 0.0)
    count = usable.sum(axis=1)
    daily = np.divide(values.sum(axis=1), count, out=np.full(len(count), np.nan), where=count >= MINIMUM)
    return np.r_[np.nan, daily[:-1]]


def choices(initial, candidates, regime, index):
    past = candidates[candidates < index]
    return initial, past[-60:], past[regime[past] == regime[index]] if regime[index] >= 0 else np.array([], dtype=int)


def observe(calibration, path):
    monitor = calibration.start_period()
    for value in SOURCE["losses"](path):
        monitor.observe(value)
    return monitor.result().alarm_at or 0


def replay(abs_loss, initial, candidates, regime, test):
    periods = len(abs_loss)
    bank_sizes = np.zeros((len(MODES), periods), dtype=int)
    thresholds = np.full((len(MODES), periods, 2), np.nan)
    when = np.zeros((len(MODES), periods, 2), dtype=int)
    references = np.full((len(MODES), len(test), len(candidates)), -1, dtype=int)
    policy = LossPathPolicy(24, range(1, 25), minimum_targets=6)
    for i, day in enumerate(test):
        for method, bank in enumerate(choices(initial, candidates, regime, day)):
            assert (not len(bank)) or np.all(bank < day)
            bank_sizes[method, day] = len(bank)
            references[method, i, : len(bank)] = bank
            if len(bank) < 39:
                continue
            for model in range(2):
                reference = abs_loss[bank, :, model]
                calibration = policy.calibrate((SOURCE["losses"](row) for row in reference), level=LEVEL)
                thresholds[method, day, model] = calibration.period.threshold
                when[method, day, model] = observe(calibration, abs_loss[day, :, model])
    return bank_sizes, thresholds, when, references


def clustered(ticks, decisions, dates):
    if len(ticks) == 0:
        return []
    label = (dates[ticks] - dates[0]).days // 7
    panel = pd.DataFrame({"week": label, "v": (decisions[ticks] > 0).sum(axis=1)})
    n = panel.groupby("week").v.agg(["size", "sum"]).to_numpy()
    if len(n) < 4:
        return []
    quantiles = []
    for seed in SEEDS:
        sampled = np.random.default_rng(seed).integers(len(n), size=(4000, len(n)))
        count = n[sampled].sum(axis=1)
        quantiles.append(np.quantile(count[:, 1] / count[:, 0], (0.025, 0.975)).tolist())
    return quantiles


def report(dates, roles, covered, target, when, sizes, cutoffs, regime):
    records = {}
    for quarter in (3, 4):
        period = (dates.year == 2012) & (dates.quarter == quarter)
        normal = period & covered & (roles == "workday")
        target_days = period[:, None] & covered[:, None] & (roles == "weekend")[:, None] & target
        row = {}
        for i, name in enumerate(MODES):
            basis = sizes[i] >= 39
            common = normal & basis & (sizes[0] >= 39)
            own = normal & basis
            joint_false = np.count_nonzero(when[i, common] > 0, axis=0)
            own_false = np.count_nonzero(when[i, own] > 0, axis=0)
            fixed_false = np.count_nonzero(when[0, common] > 0, axis=0)
            opportunities = target_days.sum(axis=0)
            reachable = (target_days & basis[:, None]).sum(axis=0)
            timely = target_days & (when[i] > 0)
            hits = timely.sum(axis=0)
            shared_targets = target_days & (when[0] > 0) & (when[i] > 0)
            paired = [
                float(np.median(when[0, shared_targets[:, j], j] - when[i, shared_targets[:, j], j]))
                if shared_targets[:, j].any()
                else None
                for j in range(2)
            ]
            active = basis & period
            low = int(np.min(sizes[i, period]))
            high = int(np.max(sizes[i, period]))
            summary = {
                "normal_total": int(normal.sum()),
                "normal_common": int(common.sum()),
                "normal_own": int(own.sum()),
                "common_false": joint_false.tolist(),
                "own_false": own_false.tolist(),
                "fixed_on_common": fixed_false.tolist(),
                "targets": opportunities.tolist(),
                "targets_available": reachable.tolist(),
                "hits": hits.tolist(),
                "hit_times_median": [
                    float(np.median(when[i, timely[:, j], j])) if timely[:, j].any() else None for j in range(2)
                ],
                "common_hits": shared_targets.sum(axis=0).tolist(),
                "pair_median_gain_from_fixed": paired,
                "bank_min_max": [low, high],
                "threshold_range": (
                    [cutoffs[i, active].min(axis=0).tolist(), cutoffs[i, active].max(axis=0).tolist()]
                    if active.any()
                    else [None, None]
                ),
                "interval": clustered(np.flatnonzero(common), when[i], dates),
                "regimes": [],
            }
            for group in (0, 1, -1):
                selected = regime == group
                summary["regimes"].append(
                    {
                        "group": group,
                        "normal_all": int((normal & selected).sum()),
                        "normal_with_bank": int((own & selected).sum()),
                        "false": (when[i, own & selected] > 0).sum(axis=0).tolist(),
                        "targets": (target_days & selected[:, None]).sum(axis=0).tolist(),
                        "hits": (timely & selected[:, None]).sum(axis=0).tolist(),
                    }
                )
            summary["passes"] = bool(
                common.sum() >= 39
                and 10 * common.sum() >= 9 * normal.sum()
                and np.all(10 * reachable >= 9 * opportunities)
                and 20 * joint_false.sum() <= common.sum()
                and np.all(40 * joint_false <= common.sum())
                and np.all(opportunities >= 12)
                and np.all(5 * hits >= 3 * opportunities)
            )
            row[name] = summary
        records[str(quarter)] = row
    return records


def plot(result, filename):
    fig, axes = plt.subplots(1, 2, figsize=(9.1, 3.4), layout="constrained")
    for q, quarters in enumerate(result["quarters"].values()):
        for i, mode in enumerate(MODES):
            row = quarters[mode]
            pos = q + 0.18 * (i - 1)
            label = ("Фиксированный", "60 дней", "Температура")[i] if q == 0 else None
            found = [hits / n for hits, n in zip(row["hits"], row["targets"], strict=True) if n]
            if found:
                axes[0].scatter(pos, min(found), color=f"C{i}", label=label)
            if row["normal_common"]:
                axes[1].scatter(pos, sum(row["common_false"]) / row["normal_common"], color=f"C{i}")
    axes[0].set(ylabel="Худшая своевременная доля", ylim=(0, 1.04))
    axes[1].set_ylabel("Ложные адреса за рабочие сутки")
    for ax, limit in zip(axes, (0.6, 0.05), strict=True):
        ax.axhline(limit, color="0.4", linestyle="--")
        ax.set_xticks([0, 1], ["III квартал", "IV квартал"])
        ax.set_xlim(-0.45, 1.45)
        ax.grid(axis="y", alpha=0.2)
    axes[0].legend(loc="lower left")
    fig.savefig(filename, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    dates, calendar, _, weather = SOURCE["load"]()
    with np.load(PREVIOUS / "results" / "paths.npz", allow_pickle=False) as data:
        assert np.array_equal(dates.to_numpy(), data["dates"])
        losses, initial, test, roles, fixed = (data[key] for key in ("losses", "bank", "test", "roles", "live"))
    source_stats = json.loads((PREVIOUS / "results" / "summary.json").read_text(encoding="utf-8"))
    levels = np.asarray(source_stats["target"])
    present = np.isfinite(losses).all(axis=2).sum(axis=1)
    covered = present >= MINIMUM
    full = np.divide(
        np.nansum(losses, axis=1), present[:, None], out=np.full((len(dates), 2), np.nan), where=present[:, None] > 0
    )
    target = full >= levels
    temperature = lag_temperature(weather)
    split = float(np.median(temperature[initial]))
    regime = np.where(np.isfinite(temperature), (temperature >= split).astype(int), -1)
    candidates = np.flatnonzero(covered & calendar.workingday.eq(1).to_numpy() & (dates.year == 2012))
    tested = test[:3] if args.smoke else test
    sizes, thresholds, times, references = replay(losses, initial, candidates, regime, tested)
    np.testing.assert_array_equal(times[0, tested], fixed[tested])
    result = {"temperature_boundary": split, "initial_groups": np.bincount(regime[initial], minlength=2).tolist()}
    if not args.smoke:
        result["quarters"] = report(dates, roles, covered, target, times, sizes, thresholds, regime)
        output = HERE / "results"
        output.mkdir(exist_ok=True)
        (output / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        np.savez_compressed(
            output / "paths.npz",
            dates=dates.to_numpy(),
            test=test,
            regime=regime,
            temperature=temperature,
            bank_sizes=sizes,
            thresholds=thresholds,
            alarms=times,
            reference_indices=references,
        )
        plot(result, output / "comparison.png")
    print(
        json.dumps(
            {"temperature_boundary": split, "initial_group_sizes": result["initial_groups"], "test_days": len(tested)}
        )
    )


if __name__ == "__main__":
    main()
