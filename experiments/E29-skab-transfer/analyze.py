"""Summarize the SKAB chronological comparison at its registered horizons."""

import argparse
import json
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from scipy.stats import beta

matplotlib.use("Agg")
from matplotlib import pyplot as plt

ROOT = Path(__file__).resolve().parent
SEEDS = (72900, 72901)
REPEATS = 4000
KEY = ["case", "profile", "detector", "scope", "unit", "level"]


def rate(k, n):
    return k / n if n else None


def intervals(pair):
    if len(pair) < 4 or not pair[:, 0].sum():
        return "[null, null]"
    output = []
    for seed in SEEDS:
        sampled = np.random.default_rng(seed).integers(len(pair), size=(REPEATS, len(pair)))
        sums = pair[sampled].sum(axis=1)
        sums = sums[sums[:, 0] > 0]
        output.append(np.quantile(sums[:, 1] / sums[:, 0], [0.025, 0.975]).tolist())
    return json.dumps(output)


def summarize(frame):
    flag = frame.flag_s.notna()
    proxy = frame.null_window & frame.available
    false = proxy & flag
    clusters = frame.assign(eligible_null=proxy, false=false).groupby("run")
    counts = clusters[["eligible_null", "false"]].sum().to_numpy(dtype=int)
    eligible, alarms = map(int, counts.sum(axis=0))
    run_event = clusters.event_window.any()
    run_opportunity = clusters.opportunity.any()
    hit = clusters.timely.any()
    first = frame.loc[flag].sort_values("slot").drop_duplicates("run").timely.sum()
    delay = frame[frame.timely].sort_values("flag_s").drop_duplicates("run").delay_s
    event_counts = pd.concat((run_event, hit), axis=1).to_numpy(dtype=int)
    n_events, hits = int(run_event.sum()), int(hit.sum())
    idealized = float(beta.ppf(0.95, alarms + 1, eligible - alarms)) if 0 <= alarms < eligible else 1.0
    return {
        "windows": len(frame),
        "available": int(frame.available.sum()),
        "runs": len(counts),
        "bank_min": int(frame.bank.min()),
        "bank_max": int(frame.bank.max()),
        "null_total": int(frame.null_window.sum()),
        "null_available": eligible,
        "null_flags": alarms,
        "null_rate": rate(alarms, eligible),
        "null_ci_by_run": intervals(counts),
        "iid_upper_idealized": idealized if eligible else None,
        "runs_with_prefault_flag": int((counts[:, 1] > 0).sum()),
        "events": n_events,
        "opportunities": int(run_opportunity.sum()),
        "timely": hits,
        "first_alarm_timely": int(first),
        "timely_rate": rate(hits, n_events),
        "timely_ci_by_run": intervals(event_counts),
        "median_delay_s": delay.median() if len(delay) else None,
    }


def paired(frame):
    columns = ["case", "run", "slot", "detector", "level"]
    park = frame[frame.scope.eq("group")]
    fixed = park[park.profile.eq("fixed")]
    other = park[~park.profile.eq("fixed")]
    match = other.merge(fixed, on=columns, suffixes=("", "_fixed"), validate="m:1")
    keys = ["case", "profile", "detector", "level"]
    rows = []
    for key, data in match.groupby(keys):
        shared = data.available & data.available_fixed
        null = shared & data.null_window & data.null_window_fixed
        f0 = null & data.flag_s_fixed.notna()
        f1 = null & data.flag_s.notna()
        event = shared & data.opportunity & data.opportunity_fixed
        rows.append(
            {
                **dict(zip(keys, key, strict=True)),
                "common_null": int(null.sum()),
                "fixed_false": int(f0.sum()),
                "candidate_false": int(f1.sum()),
                "added_false": int((f1 & ~f0).sum()),
                "removed_false": int((f0 & ~f1).sum()),
                "common_events": data.loc[event, "run"].nunique(),
                "fixed_hits": data.loc[event & data.timely_fixed, "run"].nunique(),
                "candidate_hits": data.loc[event & data.timely, "run"].nunique(),
            }
        )
    return pd.DataFrame(rows)


def phase_counts(frame):
    group = frame[frame.scope.eq("group")].assign(
        null_available=lambda x: x.available & x.null_window,
        null_flag=lambda x: x.available & x.null_window & x.flag_s.notna(),
    )
    keys = ["case", "profile", "detector", "level", "slot"]
    return (
        group.groupby(keys)[["null_window", "null_available", "null_flag", "timely", "opportunity"]].sum().reset_index()
    )


def plot(summary, path):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), sharex=True, sharey=True, layout="constrained")
    key = summary.scope.eq("group") & summary.level.eq(0.05)
    labels = {"fixed": "Фиксированный", "startup_median": "Медиана запуска", "startup_iqr": "Медиана и IQR запуска"}
    markers = {"cusum": "o", "ewma": "^", "mean_6s": "s", "ewma_scale": "D"}
    for i, case in enumerate(("valve1", "valve2")):
        ax = axes[i]
        target = summary[key & summary.case.eq(case)]
        for p, (profile, label) in enumerate(labels.items()):
            for j, (detector, marker) in enumerate(markers.items()):
                point = target[target.profile.eq(profile) & target.detector.eq(detector)]
                ax.scatter(
                    point.null_rate, point.timely_rate, marker=marker, color=f"C{p}", label=label if j == 0 else None
                )
        ax.axvline(0.05, color=".4", linestyle="--", lw=1)
        ax.axhline(0.50, color=".4", linestyle="--", lw=1)
        ax.set_title(f"{case} · 0,05 за 120 секунд")
        ax.set_xlabel("Доля флагов до вмешательства")
        ax.set_xlim(-0.03, 1.03)
        ax.set_ylim(-0.04, 1.04)
        ax.grid(alpha=0.22)
    axes[0].set_ylabel("Доля своевременно найденных вмешательств")
    axes[0].legend(frameon=False, loc="best")
    axes[1].text(
        0.30,
        0.48,
        "○ CUSUM  △ EWMA\n□ Среднее  ◇ EWMA модуля",
        ha="left",
        va="center",
        transform=axes[1].transAxes,
        bbox={"boxstyle": "round,pad=0.5", "facecolor": "white", "edgecolor": ".85", "alpha": 0.95},
    )
    fig.savefig(path, dpi=165)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--score-clock", choices=("consecutive", "observed"), default="consecutive")
    args = parser.parse_args()
    tag = "smoke" if args.smoke else "full"
    if args.score_clock == "observed":
        tag += "-observed"
    out = ROOT / "results" / tag
    rows = pd.read_csv(out / "windows.csv")
    a = rows[rows.case.ne("normal_audit")].assign(case="valves")
    both = pd.concat([rows, a], ignore_index=True)
    summary = pd.DataFrame([{**dict(zip(KEY, key, strict=True)), **summarize(g)} for key, g in both.groupby(KEY)])
    summary.to_csv(out / "summary.csv", index=False)
    paired(both).to_csv(out / "paired.csv", index=False)
    phase_counts(both).to_csv(out / "phase.csv", index=False)
    plot(summary, out / "replay.png")
    print(f"{len(summary)} SKAB summary rows")


if __name__ == "__main__":
    main()
