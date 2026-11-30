"""Compare past-session and same-day calibration banks on pinned SKAB runs."""

import argparse
import json
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E29-skab-transfer"))

import analyze as e29_analysis
import run_skab as skab
from repeat_rule import replay

EARLY = 4
LEVELS = (0.05, 0.10, 0.20)
DETECTORS = ("cusum", "ewma", "mean_6s")
SCOPES = {"group": slice(None), "Pressure": slice(skab.SENSORS.index("Pressure"), skab.SENSORS.index("Pressure") + 1)}
POLICIES = ("feb_all", "feb_four", "mar_four", "mar_phase", "mar_run_max")


def get_banks(peak, eligible, february, march):
    """Return banks as named lists of (source run, source phase, score)."""
    feb = [(e.run, j + 1, peak[i, j]) for i, e in enumerate(february) for j in range(skab.SLOTS) if eligible[i, j]]
    offset = len(february)
    mar = [
        (e.run, j + 1, peak[i + offset, j])
        for i, e in enumerate(march)
        for j in range(EARLY)
        if eligible[i + offset, j]
    ]
    run_peaks = [
        (e.run, "1–4", peak[i + offset, :EARLY].max())
        for i, e in enumerate(march)
        if eligible[i + offset, :EARLY].all()
    ]
    return {
        "feb_all": [feb] * skab.SLOTS,
        "feb_four": [[entry for entry in feb if entry[1] <= EARLY]] * skab.SLOTS,
        "mar_four": [mar] * skab.SLOTS,
        "mar_phase": [[entry for entry in mar if entry[1] == j + 1] for j in range(skab.SLOTS)],
        "mar_run_max": [run_peaks] * EARLY + [[]],
    }


def evaluate(paths, test, bank, policy, detector, scope, phase):
    scores = np.sort([entry[-1] for entry in bank])[None, :]
    observed = np.isfinite(paths).any(axis=-1)
    start = skab.H * phase
    end = start + skab.H
    tick = np.arange(start, end)
    for level in LEVELS:
        result = replay(paths[:, None], scores, 1, level, address=True)
        for i, e in enumerate(test):
            target = (tick >= e.onset) & (tick < e.onset + skab.H) & (e.labels[start:end] == 1)
            first = int(result.hour[i])
            timely = bool(first and target[first - 1])
            alarm = start + first - 1 if first else None
            yield {
                "case": e.case,
                "run": e.run,
                "start": e.start.isoformat(),
                "policy": policy,
                "detector": detector,
                "scope": scope,
                "slot": phase,
                "level": level,
                "bank": len(bank),
                "minimum_p": 1 / (len(bank) + 1),
                "tail": result.tail[i],
                "available": bool(result.available[i]),
                "matched_phase_support": phase <= EARLY or policy == "feb_all",
                "null_window": end <= e.onset,
                "event_window": bool(target.any()),
                "opportunity": bool(result.available[i] and (target & observed[i]).any()),
                "event_onset_s": e.onset,
                "flag_s": alarm,
                "timely": timely,
                "delay_s": alarm - e.onset if timely else None,
            }


def compare(frame):
    identity = ["case", "detector", "scope", "level", "run", "slot"]
    feb = frame[frame.policy.eq("feb_four")]
    mar = frame[frame.policy.eq("mar_four")]
    matched = feb.merge(mar, on=identity, suffixes=("_feb", "_mar"), validate="one_to_one")
    common = matched.available_feb & matched.available_mar
    null = common & matched.null_window_feb
    event = common & matched.opportunity_feb & matched.opportunity_mar
    paired = matched.assign(
        common_null_windows=null,
        feb_null_flag=null & matched.flag_s_feb.notna(),
        mar_null_flag=null & matched.flag_s_mar.notna(),
        common_event_runs=event,
        feb_timely_runs=event & matched.timely_feb,
        mar_timely_runs=event & matched.timely_mar,
    )
    null_windows = paired.groupby(identity[:4])[["common_null_windows", "feb_null_flag", "mar_null_flag"]].sum()
    events_by_run = paired.groupby(identity[:5])[["common_event_runs", "feb_timely_runs", "mar_timely_runs"]].any()
    return null_windows.join(events_by_run.groupby(level=identity[:4]).sum(), validate="one_to_one")


def plot(summary, output):
    plt = e29_analysis.plt
    source = summary[(summary.detector == "cusum") & (summary.scope == "group") & (summary.level == 0.05)]
    policies = POLICIES[:3]
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.9), sharey=True, layout="constrained")
    for ax, case in zip(axes, ("valve1", "valve2"), strict=True):
        data = source[source.case == case].set_index("policy").loc[list(policies)]
        for name, shift, label, color in (
            ("null_rate", -0.18, "Флаги до вмешательства", "#ac573b"),
            ("timely_rate", 0.18, "Своевременные запуски", "#257984"),
        ):
            ax.bar(np.arange(len(data)) + shift, data[name], width=0.34, label=label, color=color)
        ax.axhline(0.05, color=".4", linestyle="--", linewidth=1)
        ax.set_xticks(range(len(data)), ["Февраль\n5 окон", "Февраль\n4 окна", "Март\n4 окна"])
        ax.set_ylim(0, 1.03)
        ax.set_title(case)
    axes[0].set_ylabel("Доля при номинале 0,05")
    fig.legend(
        handles=axes[0].containers,
        labels=[item.get_label() for item in axes[0].containers],
        loc="outside upper center",
        ncols=2,
    )
    fig.savefig(output, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    output = ROOT / "results" / ("smoke" if args.smoke else "full")
    output.mkdir(parents=True, exist_ok=True)

    started = perf_counter()
    fit, episodes = skab.load_case(False)
    february = episodes[: skab.BANK_EPISODES]
    valve = episodes[skab.BANK_EPISODES + 2 :]
    march, test = valve[:8], valve[8:]
    if args.smoke:
        test = [test[0], test[1], test[-1]]
    if any(e.case != "valve1" or e.onset < skab.H * (EARLY + 1) for e in march):
        raise ValueError("a March calibration window contains a marked intervention")
    if march[-1].start + pd.Timedelta(seconds=skab.H * (EARLY + 1)) > test[0].start:
        raise ValueError("March reference and test periods overlap")
    windows = february + march + test
    data_loaded = perf_counter()

    center, scale, amplitude = skab.fit_profile(fit)
    values, _ = skab.normalize(windows, center, scale, "startup_median")
    tracks = skab.compute_scores(values, amplitude, require_consecutive=False)
    paths_built = perf_counter()
    size = len(february) + len(march)
    rows, bank_audit = [], []
    for detector in DETECTORS:
        for scope, channels in SCOPES.items():
            path = tracks[detector][:, :, channels].reshape(len(windows), skab.SLOTS, skab.H, -1)
            gate = np.isfinite(values[:, :, channels]).mean(axis=1).reshape(len(windows), skab.SLOTS, -1)
            peaks = path[:size].max(axis=2)
            ready = ((gate[:size] >= 0.60) & np.isfinite(peaks)).all(axis=-1)
            banks = get_banks(peaks.max(axis=-1), ready, february, march)
            for policy, phases in banks.items():
                for j, bank in enumerate(phases):
                    phase = j + 1
                    bank_audit.extend((detector, scope, policy, phase, *entry) for entry in bank)
                    rows.extend(evaluate(path[size:, j], test, bank, policy, detector, scope, phase))
    ranked = perf_counter()
    result = pd.DataFrame(rows)
    result.to_csv(output / "windows.csv", index=False)
    pd.DataFrame(
        bank_audit,
        columns=("detector", "scope", "policy", "test_phase", "reference_run", "reference_phase", "reference_max"),
    ).to_csv(output / "bank.csv", index=False)
    key = ("case", "detector", "scope", "level", "policy")
    summary = pd.DataFrame(
        [{**dict(zip(key, k, strict=True)), **e29_analysis.summarize(frame)} for k, frame in result.groupby(list(key))]
    )
    summary.to_csv(output / "summary.csv", index=False)
    compare(result).to_csv(output / "paired.csv")
    joint = result.assign(
        eligible_null=lambda x: x.null_window & x.available,
        null_flag=lambda x: x.null_window & x.available & x.flag_s.notna(),
    )
    joint.groupby([*key, "slot"])[["available", "eligible_null", "null_flag", "opportunity", "timely"]].sum().to_csv(
        output / "by_phase.csv"
    )
    plot(summary, output / "replay.png")
    stats = {
        "load_s": data_loaded - started,
        "paths_s": paths_built - data_loaded,
        "bank_and_ranks_s": ranked - paths_built,
    }
    (output / "timing.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    print(f"{len(result)} decisions · {len(bank_audit)} bank entries · {len(test)} tests")


if __name__ == "__main__":
    main()
