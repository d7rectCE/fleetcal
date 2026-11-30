"""Transport the frozen SCADA monitoring rules to a different set of addresses."""

import argparse
import json
import platform
import runpy
from pathlib import Path
from zipfile import ZipFile

import matplotlib
import numpy as np
import pandas as pd
import scipy

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
E115 = runpy.run_path(str(HERE.parent / "E115-scada-joint-rank" / "replay.py"))
E114, E113, E110, E88 = (E115[k] for k in ("E114", "E113", "E110", "E88"))
E03, EVENTS = (E114[k] for k in ("E03", "EVENTS"))
E107 = E114["E111"]["SOURCE"]
FARM = "Penmanshiel"
POLICIES = E115["POLICIES"]
FOLDS = E114["FOLDS"]
CLOCKS = tuple(score for score in E110["SCORES"] if score[0] in ("hourly", "three_hours"))


def load_operational(metadata, members):
    parts = []
    for year in (2020, 2021, 2022):
        available = {}
        for name, _, _ in metadata["files"][str(year)]:
            with ZipFile(E03 / "data" / name) as archive:
                index = EVENTS["member_index"](archive, FARM)
                for turbine in members:
                    if (entry := index.get(("turbine_data", turbine))) is None:
                        continue
                    assert turbine not in available
                    measured = E107["load_status"](archive, entry, year, False)
                    available[turbine] = measured["strict"]
        assert set(available) == set(members)
        parts.append(np.stack([available[m].reshape(-1, 24, 6).all(axis=-1) for m in members]))
    return np.concatenate(parts, axis=1)


def inputs(metadata, members, smoke):
    archive_tables, verified = E114["load_journals"](metadata, {FARM: {"members": members}}, smoke)
    if smoke:
        operational = load_operational(metadata[FARM], members[:1])
        assert operational.shape == (1, 1096, 24)
        E88["load_frozen_forecast"](FARM, members[0])
        print("First forecast, archive journal and three annual status grids verified.", flush=True)
        return None
    grid = E88["hourly_index"](2020, 2023)
    calendar = grid[::24]
    values, stops, source_audit = [], [], {}
    for member in members:
        residual, _, center, scale, audit = E88["load_frozen_forecast"](FARM, member)
        np.testing.assert_array_equal(residual.index.as_unit("ns").asi8, grid.asi8)
        values.append(np.abs(residual.to_numpy() * scale + center).reshape(-1, 24))
        _, _, periods, _, journal = EVENTS["interpret"](archive_tables[FARM, member], grid.asi8)
        long = periods[(periods[:, 1] - periods[:, 0]) >= 6 * E114["HOUR"]]
        stops.append(EVENTS["hours_mask"](grid.asi8, long, False).reshape(-1, 24).any(axis=1))
        source_audit[str(member)] = {"forecast": audit, "journal": journal}
    values, forced = np.asarray(values), np.asarray(stops)
    operational = load_operational(metadata[FARM], members)
    healthy = ((operational & np.isfinite(values)).sum(axis=-1) >= 18) & ~forced
    baselines = [
        float(np.median(np.nanmean(np.where(mask, d, np.nan)[allow & (calendar.year == 2020)], axis=1)))
        for d, mask, allow in zip(values, operational, healthy, strict=True)
    ]
    assert np.isfinite(baselines).all()
    events = E114["early_events"](archive_tables, FARM, members, calendar, values, healthy, forced, baselines)
    origin = {"verified_archives": verified, "source_audit": source_audit, "baseline_mae": baselines, "events": events}
    return calendar, values, healthy, forced, origin


def compare(detection, outcomes, delta):
    def ids(policy, deadline):
        return {
            (row["turbine"], row["start"])
            for row in detection[policy]
            if row["kind"] == "forced"
            and row["target"]
            and row["delay"]["check"] is not None
            and row["delay"]["check"] <= deadline
        }

    retained = {str(h): sorted(ids("prefix", h) - ids("recent", h)) for h in (12, 24)}
    criteria = {policy: cell["risk"]["criteria"] for policy, cell in outcomes.items()}
    recent_ready = criteria["recent"]["attainable_ranks"] and criteria["recent"]["within_risk"]
    joint_ready = criteria["joint"]["attainable_ranks"] and criteria["joint"]["within_risk"]
    return {
        "recent_lost_prefix": retained,
        "recent_transfer": recent_ready and not any(retained.values()),
        "joint_transfer": joint_ready and all(not x["joint_lost"] for x in delta["forced"]["target"].values()),
    }


def evaluate(members, calendar, values, healthy, forced, events):
    results, arrays = {}, {"calendar": calendar.asi8, "losses": values, "healthy": healthy, "forced": forced}
    groups = E110["groups"](calendar)
    for clock, ticks, minimum in CLOCKS:
        paired, peaks = E115["rank_clock"](values, ticks, minimum)
        for fold, (end, years) in FOLDS.items():
            fit = calendar.year <= end
            assert not (fit & np.isin(calendar.year, years)).any()
            scored = [event for event in events if event["year"] in years]
            for name in ("all", "half"):
                release, available, held = E115["make_decisions"](
                    paired, peaks, healthy, fit, groups[name], ticks, 20 * len(members)
                )
                detection = E115["detect"](scored, members, calendar, release, years)
                policies = {}
                for key in POLICIES:
                    targets = E115["summarize"](detection[key], members)
                    threshold = np.where(available[key], 0.0, np.inf)
                    risk = E114["evaluate_risk"](
                        calendar, healthy, forced, release[key], threshold, targets, members, years
                    )
                    policies[key] = {"risk": risk, "targets": targets, "events": detection[key]}
                    arrays[f"{fold}_{clock}_{name}_{key}_first"] = release[key]
                differences = E115["differences"](detection)
                results.setdefault(fold, {}).setdefault(clock, {})[name] = {
                    "held": held,
                    "policies": policies,
                    "differences": differences,
                    "comparison": compare(detection, policies, differences),
                    "preemptions": E115["preemptions"](detection, release, calendar, members),
                }
    return results, arrays


def chart(data, target):
    _, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True, layout="constrained")
    for ax, info, title in zip(axes, data.values(), ("Опора 2020", "Опора 2020–2021"), strict=True):
        policies = info["three_hours"]["half"]["policies"]
        for i, (rule, label) in enumerate(
            zip(POLICIES, ("Накопленный", "Последние 6 ч", "Деление", "Совместный"), strict=True)
        ):
            summary = policies[rule]["targets"]["forced"]["summary"]
            rates = summary["policies"]["check"]["primary"] if summary["targets"] else {}
            values = [rates.get(h, {}).get("hits", 0) for h in ("12", "24")]
            bars = ax.bar(np.arange(2) + (i - 1.5) * 0.20, values, 0.19, label=label)
            ax.bar_label(bars, fontsize=8, padding=2)
        ax.set_xticks(np.arange(2), ("К 12 ч", "К 24 ч"))
        ax.set_title(title)
    axes[0].set_ylabel("Найденные аварийные ухудшения")
    axes[0].legend(fontsize=8)
    plt.savefig(target, dpi=160)
    plt.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    E115["check_small"]()
    metadata = E107["metadata"](E03 / "archives.json")
    members = [m for m in metadata[FARM]["turbines"] if m <= 10]
    assert members == [1, 2, 4, 5, 6, 7, 8, 9, 10]
    loaded = inputs(metadata, members, args.smoke)
    if args.smoke:
        return
    calendar, values, healthy, forced, source = loaded
    results, arrays = evaluate(members, calendar, values, healthy, forced, source["events"])
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    versions = {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "scipy": scipy.__version__,
    }
    record = {"versions": versions, "members": members, **source, "folds": results}
    (out / "summary.json").write_text(json.dumps(record, indent=2, allow_nan=False) + "\n", encoding="utf8")
    np.savez_compressed(out / "paths.npz", **arrays)
    chart(results, out / "discovery.png")


if __name__ == "__main__":
    main()
