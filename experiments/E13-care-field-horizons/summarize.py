"""Describe fixed-horizon decisions and cluster uncertainty on CARE C."""

import json

import numpy as np
import pandas as pd
from prepare import ROOT, event_index
from run import VALID_DECISIONS

SEEDS = (202611221301, 202611221302)
REPEATS = 4000
POLICY = ["horizon", "history_days", "mode", "scope", "detector", "level"]
OUT = ROOT / "results"


def cluster_intervals(frame, assets, draws, count_column, *, conditional):
    numerator = frame.groupby("asset")[count_column].sum().reindex(assets, fill_value=0).to_numpy()
    denominator_series = frame.groupby("asset").available.sum() if conditional else frame.groupby("asset").size()
    denominator = denominator_series.reindex(assets, fill_value=0).to_numpy()
    estimates = []
    for batch in draws:
        count = numerator[batch].sum(axis=1)
        n = denominator[batch].sum(axis=1)
        keep = n > 0
        interval = np.quantile(count[keep] / n[keep], [0.025, 0.975]).tolist() if keep.any() else None
        estimates.append(interval)
    return estimates


def summarize(decisions, labels):
    normal_assets = sorted(labels.loc[labels.event_label.eq("normal"), "asset_id"].unique())
    draws = [
        np.random.default_rng(seed).integers(len(normal_assets), size=(REPEATS, len(normal_assets))) for seed in SEEDS
    ]
    normal = decisions[decisions.label.eq("normal")]
    output = []
    for key, group in decisions.groupby(POLICY):
        null = group[group.label.eq("normal")]
        changed = group[group.label.eq("anomaly")]
        detections = changed.loc[changed.during_event].groupby("episode").delay_hours.min()
        output.append(
            {
                **dict(zip(POLICY, key, strict=True)),
                "normal_blocks": len(null),
                "normal_available": int(null.available.sum()),
                "false_flags": int(null.flag.sum()),
                "false_assets": int(null.loc[null.flag, "asset"].nunique()),
                "cluster_interval_all": cluster_intervals(null, normal_assets, draws, "flag", conditional=False),
                "cluster_interval_available": cluster_intervals(null, normal_assets, draws, "flag", conditional=True),
                "anomaly_available_cases": int(changed.loc[changed.available, "episode"].nunique()),
                "detected_cases": detections.index.astype(int).tolist(),
                "median_hours_from_onset": float(detections.median()) if len(detections) else None,
                "early_blocks": int(changed.pre_event.sum()),
                "late_blocks": int(changed.post_event.sum()),
            }
        )
    local = normal[normal.scope.ne("joint_max") & np.isclose(normal.level, 0.05 / 3)].copy()
    block_keys = ["episode", "asset", "block_start"]
    fleet = []
    for key, group in local.groupby(["horizon", "history_days", "mode", "detector"]):
        blocks = group.groupby(block_keys, as_index=False).agg(available=("available", "all"), flags=("flag", "sum"))
        fleet.append(
            {
                **dict(zip(["horizon", "history_days", "mode", "detector"], key, strict=True)),
                "blocks": len(blocks),
                "fully_available": int(blocks.available.sum()),
                "false_local_flags": int(blocks["flags"].sum()),
                "cluster_interval_all": cluster_intervals(blocks, normal_assets, draws, "flags", conditional=False),
            }
        )
    primary = normal[
        normal.horizon.eq(168)
        & normal.history_days.eq(270)
        & normal.scope.eq("joint_max")
        & normal.detector.eq("rank_cusum")
        & normal.level.eq(0.05)
    ]
    pairs = primary.pivot(index=block_keys, columns="mode", values=["available", "flag"])
    covered = pairs["available"].astype(bool).all(axis=1)
    common_null = {
        "rows": int(covered.sum()),
        "flags": {mode: int(pairs.loc[covered, ("flag", mode)].sum()) for mode in ("overall", "context")},
    }
    return {
        "summary": output,
        "local_fleet": fleet,
        "primary_common_null": common_null,
        "seeds": SEEDS,
        "repeats": REPEATS,
    }


def main():
    decisions = pd.read_csv(OUT / "decisions.csv")
    decisions = decisions.assign(available=decisions.status.isin(VALID_DECISIONS), flag=decisions.status.eq("alarm"))
    result = summarize(decisions, event_index())
    (OUT / "summary.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["primary_common_null"]))


if __name__ == "__main__":
    main()
