"""Replay the E75/E94 monitoring policies after causal regime scale adjustment."""

import argparse
import json
import platform
import runpy
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
E94_ROOT = EXPERIMENTS / "E94-care-site-transfer"
E75_ROOT = EXPERIMENTS / "E75-care-measured-forecast-loss"
E94 = runpy.run_path(str(E94_ROOT / "replay.py"))
E75 = E94["E75"]
E13 = E94["E13"]
WIND_EDGES = np.array([4.0, 7.0, 10.0, 13.0])
LOAD_QUANTILES = (0.2, 0.4, 0.6, 0.8)
TIMING = {"timely", "endpoint_timely", "delay", "endpoint_delay", "live_pattern", "endpoint_pattern"}


def scaled_losses(context, losses, fit_end):
    fitted = np.isfinite(losses[:fit_end]).all(axis=1)
    edges = (WIND_EDGES, np.quantile(context[:fit_end, 1][fitted], LOAD_QUANTILES))
    result = np.empty_like(losses)
    records = []
    for i, cuts in enumerate(edges):
        sample = losses[:fit_end, i][fitted]
        groups = np.searchsorted(cuts, context[:, i], side="right")
        fit_groups = groups[:fit_end][fitted]
        global_scale = max(float(np.median(sample)), 1e-6)
        scales = np.full(len(cuts) + 1, global_scale)
        counts = np.bincount(fit_groups, minlength=len(scales))
        for group, count in enumerate(counts):
            if count >= 24:
                local = np.median(sample[fit_groups == group])
                scales[group] = max(global_scale / 4, global_scale + count / (count + 150) * (local - global_scale))
        result[:, i] = losses[:, i] / scales[groups]
        records.append(
            {
                "breaks": cuts.tolist(),
                "fit_counts": counts.tolist(),
                "global_scale": global_scale,
                "scales": scales.tolist(),
            }
        )
    return result, records


def site_inputs(site):
    if site == "C":
        source = E13
        for meta in source["event_index"]().itertuples(index=False):
            hourly = source["load_hourly"](meta)
            frame, split, _, _ = hourly
            path = source["INPUT"] / f"{meta.event_id}.csv.gz"
            flags = E75["normal_hours"](path, {"timestamps": frame.index, "split": frame.index[split]})
            yield source, meta, hourly, flags, source["CHANNELS"], source["EXOGENOUS"]
        return
    directory = E94["DATA"] / f"Wind Farm {site}"
    index = (
        pd.read_csv(directory / "event_info.csv", sep=";").rename(columns={"asset": "asset_id"}).sort_values("event_id")
    )
    source = {"residuals": E94["FIT"], "FIT_HOURS": E13["FIT_HOURS"]}
    for meta in index.itertuples(index=False):
        path = directory / "datasets" / f"{meta.event_id}.csv"
        *hourly, flags = E94["load_episode"](path, meta, E94["RAW_FIELDS"][site])
        yield source, meta, hourly, flags, E94["CHANNELS"][:2], E94["CHANNELS"][2:]


def evaluate_episode(source, meta, hourly, flags, channels, exogenous, smoke):
    frame, split, _, _ = hourly
    context = E13["lagged_context"](frame, channels, exogenous)[:, [0, 2]]
    scales = []

    def transform(_, losses, fit_stop):
        scored, records = scaled_losses(context, losses, fit_stop)
        scales.extend(records)
        if smoke:
            first = split + 3
            changed = frame.copy()
            changed.iloc[first:] = changed.iloc[first:] + 3
            changed_context = E13["lagged_context"](changed, channels, exogenous)[:, [0, 2]]
            new_losses, _ = source["residuals"](changed, fit_stop)
            new_values, new_records = scaled_losses(changed_context, np.abs(new_losses["context"][:, :2]), fit_stop)
            assert records == new_records
            np.testing.assert_array_equal(scored[:first], new_values[:first])
        return scored

    old, old_days, bank = E75["episode"](source, meta, hourly=hourly, status_hours=flags)
    new, new_days, new_bank = E75["episode"](source, meta, hourly=hourly, status_hours=flags, score_losses=transform)
    assert bank == new_bank
    assert {k: v for k, v in old.items() if k not in TIMING} == {k: v for k, v in new.items() if k not in TIMING}
    assert all(row["end_exclusive"] <= frame.index[split] for row in bank)
    assert len(old_days) == len(new_days)
    for a, b in zip(old_days, new_days, strict=True):
        assert all(a[k] == b[k] for k in ("episode", "asset", "label", "start", "calendar_hours", "paired_hours"))
    if channels == E94["CHANNELS"][:2]:
        old["prediction_start"] = frame.index[split].isoformat()
        new["prediction_start"] = old["prediction_start"]
    return old, old_days, new, new_days, scales


def verify_original(site, cases, days):
    folder = (E75_ROOT if site == "C" else E94_ROOT) / "results"
    suffix = "" if site == "C" else f"-{site}"
    saved = json.loads((folder / f"episodes{suffix}.json").read_text(encoding="utf-8"))
    assert cases == saved
    expected = pd.read_csv(folder / f"decisions{suffix}.csv", parse_dates=["start"])
    pd.testing.assert_frame_equal(days, expected, check_dtype=False, rtol=1e-14, atol=1e-14)
    baseline = E75["summary"](cases, days)
    saved_summary = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
    record = saved_summary if site == "C" else saved_summary["sites"][site]
    assert baseline == {k: record[k] for k in baseline}
    return baseline


def paired(before, after):
    steady = before.label.eq("normal") & before.calendar_hours.eq(24) & before.paired_hours.ge(18)
    result = {}
    for mode in ("alert", "end"):
        for name in E75["ADDRESSES"]:
            column = f"{name}_{mode}"
            a, b = before.loc[steady, column].notna(), after.loc[steady, column].notna()
            result[column] = {
                "both": int((a & b).sum()),
                "raw_only": int((a & ~b).sum()),
                "scaled_only": int((~a & b).sum()),
            }
    return result


def screen(baseline, scaled):
    days = scaled["normal_scored_days"]
    before, after = baseline["models"], scaled["models"]
    return bool(
        days
        and all(40 * item["false"] <= days for item in after)
        and 20 * sum(item["false"] for item in after) <= days
        and all(current["hits"] >= original["hits"] for original, current in zip(before, after, strict=True))
    )


def evaluate(site, smoke):
    originals, original_days, scaled, scaled_days, settings = [], [], [], [], []
    for i, args in enumerate(site_inputs(site)):
        old, old_days, new, new_days, scales = evaluate_episode(*args, smoke=smoke)
        originals.append(old)
        original_days.extend(old_days)
        scaled.append(new)
        scaled_days.extend(new_days)
        if scales:
            settings.append({"episode": new["episode"], "asset": new["asset"], "scales": scales})
        if smoke and i == 2:
            break

    old_frame, new_frame = pd.DataFrame(original_days), pd.DataFrame(scaled_days)
    baseline = E75["summary"](originals, old_frame) if smoke else verify_original(site, originals, old_frame)
    improved = E75["summary"](scaled, new_frame)
    report = {
        "baseline": baseline,
        "scaled": improved,
        "paired_false": paired(old_frame, new_frame),
        "observed_screen": screen(baseline, improved),
    }
    return report, scaled, new_frame, settings


def chart(results, path):
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 3.7), layout="constrained")
    positions, labels = np.arange(6), []
    rates, timely = [[], []], [[], []]
    for site, result in results.items():
        labels.extend((f"{site}\nмощность", f"{site}\nмасло"))
        for i, mode in enumerate(("baseline", "scaled")):
            values = result[mode]
            for model in values["models"]:
                rates[i].append(model["false"] / values["normal_scored_days"])
                timely[i].append(model["hits"] / model["target"] if model["target"] else np.nan)
    for i, (axis, values) in enumerate(zip(axes, (rates, timely), strict=True)):
        for j, (numbers, label) in enumerate(zip(values, ("Исходный MAE", "С учётом режима"), strict=True)):
            axis.bar(positions + (j - 0.5) * 0.34, numbers, width=0.34, label=label)
        axis.axhline((0.025, 0.6)[i], color="0.4", ls="--")
        axis.set_xticks(positions, labels, fontsize=9)
    axes[0].set_ylabel("Ложных адресов на сутки")
    axes[1].set_ylabel("Доля целевых случаев в срок")
    axes[0].legend()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    summary = {"versions": {"python": platform.python_version(), "numpy": np.__version__}, "sites": {}}
    out = HERE / "results"
    if not args.smoke:
        out.mkdir(exist_ok=True)
    for site in "ABC":
        data, episodes, decisions, scales = evaluate(site, args.smoke)
        summary["sites"][site] = data
        if not args.smoke:
            for name, value in (("episodes", episodes), ("scales", scales)):
                (out / f"{name}-{site}.json").write_text(json.dumps(value, indent=2, allow_nan=False), encoding="utf-8")
            decisions.to_csv(out / f"decisions-{site}.csv", index=False)
    if args.smoke:
        print("Passed causal scaling, frozen target, and unchanged observation-mask checks.")
        return
    (out / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    chart(summary["sites"], out / "comparison.png")
    print({site: result["observed_screen"] for site, result in summary["sites"].items()})


if __name__ == "__main__":
    main()
