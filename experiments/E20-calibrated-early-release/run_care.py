"""Replay the same early-release mechanism on labelled CARE C periods."""

import argparse
import json
import sys
from math import ceil
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from schedule import evaluate, paths

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E13-care-field-horizons"))
from paired import pairing
from prepare import event_index
from run import (
    DETECTORS,
    FIT_HOURS,
    HORIZONS,
    HOUR,
    MODES,
    SCOPES,
    cusum_limit,
    fit_norm,
    load_hourly,
    paths_for,
    residuals,
)
from summarize import REPEATS, SEEDS

SCALE_END = FIT_HOURS + 28 * 24
HISTORY = 270 * 24


def rank_limits(model, horizon):
    by_channel = np.array([[cusum_limit(norm, t) for t in range(1, horizon + 1)] for norm in model])
    return np.vstack((by_channel, by_channel.max(axis=0)))


def episode(meta):
    start = perf_counter()
    frame, split, onset, end = load_hourly(meta)
    reading = perf_counter() - start
    start = perf_counter()
    signals, _ = residuals(frame, FIT_HOURS) if split >= FIT_HOURS else (None, 0)
    models = {
        mode: [fit_norm(channel[:FIT_HOURS], np.zeros(FIT_HOURS, dtype=int), False) for channel in values.T]
        for mode, values in (signals or {}).items()
    }
    fitting = perf_counter() - start
    start = perf_counter()
    rows = []
    for horizon in HORIZONS:
        scale_starts = list(range(FIT_HOURS, min(SCALE_END, split) - horizon + 1, horizon))
        bank_starts = list(range(split - horizon, max(SCALE_END, split - HISTORY) - 1, -horizon))
        test_starts = list(range(split, len(frame) - horizon + 1, horizon))
        if not test_starts:
            continue
        starts = [*scale_starts, *bank_starts, *test_starts]
        training = slice(0, len(scale_starts))
        bank = slice(len(scale_starts), len(scale_starts) + len(bank_starts))
        testing = slice(bank.stop, len(starts))
        dates = frame.index[test_starts]
        for profile in MODES:
            if profile in models:
                model = models[profile]
                raw = np.stack([paths_for(model, signals[profile], time, horizon) for time in starts])
                limits = rank_limits(model, horizon)
            else:
                raw = np.full((len(starts), len(SCOPES), len(DETECTORS), horizon), np.nan)
                limits = None
            for i, channel in enumerate(SCOPES):
                for j, detector in enumerate(DETECTORS):
                    values = raw[:, i, j]
                    sequences, scale = paths(values, values[training], 0, ceil(0.60 * horizon), 0.60)
                    bounded = limits is not None and detector == "rank_cusum"
                    for policy, stream in sequences.items():
                        cap = float(limits[i, -1]) if bounded else None
                        finite_scale = np.isfinite(scale)
                        if bounded and policy == "phase" and finite_scale.any():
                            cap = float((limits[i, finite_scale] / scale[finite_scale]).max())
                        levels = (0.05,) if channel == "joint_max" else (0.05, 0.05 / 3)
                        for level in levels:
                            available, hour, cutoff, usable = evaluate(stream[bank], stream[testing], level, cap)
                            flag = hour > 0
                            issue = dates + hour * HOUR
                            during = flag & (meta.event_label == "anomaly") & (issue >= onset) & (issue <= end)
                            rows.append(
                                pd.DataFrame(
                                    {
                                        "episode": int(meta.event_id),
                                        "asset": int(meta.asset_id),
                                        "label": meta.event_label,
                                        "block_start": dates,
                                        "horizon": horizon,
                                        "profile": profile,
                                        "scope": channel,
                                        "detector": detector,
                                        "q": level,
                                        "policy": policy,
                                        "bank_slots": len(bank_starts),
                                        "bank_usable": usable,
                                        "cutoff": cutoff,
                                        "available": available,
                                        "flag": flag,
                                        "hour": hour,
                                        "during_event": during,
                                        "delay_hours": np.where(during, (issue - onset) / HOUR, np.nan),
                                        "early": flag & (meta.event_label == "anomaly") & (issue < onset),
                                    }
                                )
                            )
    return rows, reading, fitting, perf_counter() - start


def summary(data, metadata):
    result = []
    assets = sorted(metadata.loc[metadata.event_label.eq("normal"), "asset_id"].unique())
    draws = [np.random.default_rng(seed).integers(len(assets), size=(REPEATS, len(assets))) for seed in SEEDS]
    anomalies = int(metadata.event_label.eq("anomaly").sum())
    keys = ["horizon", "profile", "scope", "detector", "q"]
    for key, group in data.groupby(keys):
        for policy in ("prefix", "phase"):
            both = group[group.policy.isin(("full", policy))]
            modes = both.policy.map({"full": "overall", policy: "context"})
            answer = pairing(both.assign(mode=modes), assets, draws, anomalies)
            answer.pop("criteria")
            result.append({**dict(zip(keys, key, strict=True)), "policy": policy, **answer})
    return result


def fleet(data):
    local = data[np.isclose(data.q, 0.05 / 3) & data.label.eq("normal") & data.scope.ne("joint_max")]
    keys = ["horizon", "profile", "detector", "policy"]
    combined = local.groupby([*keys, "episode", "block_start"], as_index=False).agg(
        all_channels=("available", "all"), flags=("flag", "sum")
    )
    combined["joint_flags"] = combined["flags"].where(combined.all_channels, 0)
    return combined.groupby(keys, as_index=False).agg(
        windows=("episode", "size"),
        available=("all_channels", "sum"),
        false=("flags", "sum"),
        false_when_available=("joint_flags", "sum"),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    labels = event_index()
    attempted = labels.iloc[:3] if args.smoke else labels
    rows = []
    reading = fit = replay = 0.0
    for entry in attempted.itertuples(index=False):
        result, r, f, t = episode(entry)
        rows.extend(result)
        reading += r
        fit += f
        replay += t
    data = pd.concat(rows, ignore_index=True)
    pairs, budget = summary(data, labels), fleet(data)
    details = {"rows": len(data), "read_seconds": reading, "fit_seconds": fit, "replay_seconds": replay}
    if not args.smoke:
        destination = ROOT / "results" / "care"
        destination.mkdir(parents=True, exist_ok=True)
        data.to_csv(destination / "decisions.csv", index=False)
        (destination / "paired.json").write_text(json.dumps(pairs, indent=2) + "\n", encoding="utf-8")
        budget.to_csv(destination / "fleet.csv", index=False)
        (destination / "runtime.json").write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(details))


if __name__ == "__main__":
    main()
