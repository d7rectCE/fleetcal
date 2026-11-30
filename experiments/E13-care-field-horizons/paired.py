"""Evaluate context versus overall norms on the same CARE C blocks and events."""

import json

import numpy as np
import pandas as pd
from prepare import event_index
from run import VALID_DECISIONS
from summarize import OUT, POLICY, REPEATS, SEEDS

MODES = ("overall", "context")
BLOCK = ["episode", "asset", "label", "block_start"]


def paired_rates(null, assets, draws):
    counts = null.groupby("asset").size().reindex(assets, fill_value=0).to_numpy()
    delta = null["flag", "context"].astype(int) - null["flag", "overall"].astype(int)
    sums = delta.groupby(level="asset").sum().reindex(assets, fill_value=0).to_numpy()
    results = []
    for positions in draws:
        size = counts[positions].sum(axis=1)
        total = sums[positions].sum(axis=1)
        keep = size > 0
        results.append(np.quantile(total[keep] / size[keep], [0.025, 0.975]).tolist() if keep.any() else None)
    return results


def pairing(group, assets, draws, total_anomalies):
    rows = group.pivot(index=BLOCK, columns="mode", values=["available", "flag", "during_event", "delay_hours"])
    labels = rows.index.get_level_values("label")
    common = rows["available"].all(axis=1)
    null = rows.loc[common & (labels == "normal")]
    changed = rows.loc[common & (labels == "anomaly")]
    normal_total = int((labels == "normal").sum())
    normal_available = [int(rows.loc[labels == "normal", ("available", mode)].sum()) for mode in MODES]
    changed_available = [
        int(rows.loc[(labels == "anomaly") & rows["available", mode]].index.get_level_values("episode").nunique())
        for mode in MODES
    ]
    detected = [
        changed.loc[changed["during_event", mode], ("delay_hours", mode)].groupby(level="episode").min()
        for mode in MODES
    ]
    retained = detected[0].index.intersection(detected[1].index)
    delay_difference = detected[1].loc[retained] - detected[0].loc[retained]
    false = [int(null["flag", mode].sum()) for mode in MODES]
    return {
        "normal_total": normal_total,
        "normal_available": dict(zip(MODES, normal_available, strict=True)),
        "normal_common": len(null),
        "normal_false": dict(zip(MODES, false, strict=True)),
        "paired_false_change_ci95": paired_rates(null, assets, draws),
        "anomaly_total": total_anomalies,
        "anomaly_available": dict(zip(MODES, changed_available, strict=True)),
        "anomaly_common": int(changed.index.get_level_values("episode").nunique()),
        "anomaly_detected": {
            mode: series.index.astype(int).tolist() for mode, series in zip(MODES, detected, strict=True)
        },
        "anomaly_retained": retained.astype(int).tolist(),
        "median_paired_delay_change_hours": float(delay_difference.median()) if len(retained) else None,
        "criteria": {
            "at_most_5_percent_false": bool(len(null)) and false[1] / len(null) <= 0.05,
            "at_least_90_percent_normal_coverage_each": bool(normal_total)
            and min(normal_available) / normal_total >= 0.90,
            "at_least_90_percent_anomaly_coverage_each": min(changed_available) / total_anomalies >= 0.90,
            "at_least_80_percent_retained": bool(len(detected[0])) and len(retained) / len(detected[0]) >= 0.80,
            "at_least_half_found": len(detected[1]) / total_anomalies >= 0.50,
        },
    }


def compare(decisions, labels):
    assets = sorted(labels.loc[labels.event_label.eq("normal"), "asset_id"].unique())
    draws = [np.random.default_rng(seed).integers(len(assets), size=(REPEATS, len(assets))) for seed in SEEDS]
    anomaly_count = int(labels.event_label.eq("anomaly").sum())
    keys = [name for name in POLICY if name != "mode"]
    results = []
    for key, group in decisions.groupby(keys):
        specification = dict(zip(keys, key, strict=True))
        results.append({**specification, **pairing(group, assets, draws, anomaly_count)})
    return results


def main():
    frame = pd.read_csv(OUT / "decisions.csv")
    frame = frame.assign(available=frame.status.isin(VALID_DECISIONS), flag=frame.status.eq("alarm"))
    result = compare(frame, event_index())
    (OUT / "paired.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    primary = next(
        row
        for row in result
        if (row["horizon"], row["history_days"], row["scope"], row["detector"], row["level"])
        == (168, 270, "joint_max", "rank_cusum", 0.05)
    )
    print(json.dumps(primary))


if __name__ == "__main__":
    main()
