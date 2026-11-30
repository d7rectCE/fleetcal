"""Calibrate address-level alarms for frozen cycle-phase temperature forecasts."""

import argparse
import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from fleetcal.period import PeriodCalibration

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E37-hydraulic-weak-faults"))
from replay_weak_faults import ARCHIVE, EXPECTED, setting_indices

H = 60
MINIMUM = 10
LOCAL_LEVEL = 0.025
SEEDS = (76901, 76902)
SENSORS = ("TS1", "TS2")
LEVELS = (100, 3, 20)
TIMES = np.arange(MINIMUM, H + 1)


def load():
    with ARCHIVE.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != EXPECTED:
            raise ValueError("The hydraulic archive checksum differs")
    with ZipFile(ARCHIVE) as source:
        labels = np.loadtxt(source.open("profile.txt"), dtype=int)
        settings, rows = setting_indices(labels, 0, LEVELS)
        if len(settings) != 48:
            raise ValueError("Expected 48 matched equipment settings")
        values = []
        for sensor in SENSORS:
            raw = np.loadtxt(source.open(f"{sensor}.txt"))
            if raw.shape[0] != len(labels) or raw.shape[1] % H or not np.isfinite(raw).all():
                raise ValueError(f"Inconsistent samples in {sensor}")
            values.append(raw[rows].reshape(*rows.shape, H, -1).mean(axis=-1))
    return settings, rows, np.stack(values)


def apply(paths, targets, evaluated, minimum):
    maxima = paths[:, 0, 0].max(axis=-1)
    thresholds = np.empty((len(SENSORS), len(evaluated)))
    for position, target in enumerate(evaluated):
        bank = maxima[:, targets[targets != target]]
        for model, bank_row in enumerate(bank):
            rule = PeriodCalibration(
                bank_row,
                horizon=H,
                minimum_observations=minimum,
                level=LOCAL_LEVEL,
            )
            assert rule.threshold == bank_row.max()
            thresholds[model, position] = rule.threshold
    crossed = paths[:, :, :, evaluated] > thresholds[:, None, None, :, None]
    alarms = np.where(crossed.any(axis=-1), minimum + crossed.argmax(axis=-1), 0)
    return thresholds, alarms


def summarize(mae, alarms):
    result = []
    for repeat, name in enumerate(("first", "last")):
        healthy = (alarms[:, repeat, 0] > 0).sum(axis=-1)
        total = mae.shape[-1]
        cases = []
        for level_index, level in enumerate(LEVELS[1:], 1):
            models = []
            for model, sensor in enumerate(SENSORS):
                normal = mae[model, repeat, 0]
                worse = mae[model, repeat, level_index]
                eligible = worse >= np.maximum(1.5 * normal, normal + 1.0)
                detections = alarms[model, repeat, level_index]
                timely = detections[eligible & (detections > 0)]
                models.append(
                    {
                        "sensor": sensor,
                        "eligible": int(eligible.sum()),
                        "timely": len(timely),
                        "all_physical": int((detections > 0).sum()),
                        "median_s": float(np.median(timely)) if timely.size else None,
                        "min_s": int(timely.min()) if timely.size else None,
                        "max_s": int(timely.max()) if timely.size else None,
                        "typical_mae_normal": float(np.median(normal)),
                        "typical_mae_changed": float(np.median(worse)),
                        "passes": bool(eligible.sum() >= 20 and 5 * len(timely) >= 3 * eligible.sum()),
                    }
                )
            cases.append({"cooling": level, "models": models})
        result.append(
            {
                "repeat": name,
                "total": total,
                "healthy_by_model": healthy.tolist(),
                "global_ev": float(healthy.sum() / total),
                "mixed_ev": (healthy / total).tolist(),
                "risk_passes": bool(healthy.sum() / total <= 0.05 and np.all(healthy / total <= 0.025)),
                "cases": cases,
            }
        )
    return result


def compare(mae, monitoring, endpoint):
    comparison = []
    for repeat, name in enumerate(("first", "last")):
        for model, sensor in enumerate(SENSORS):
            normal = mae[model, repeat, 0]
            worse = mae[model, repeat, 1]
            eligible = worse >= np.maximum(1.5 * normal, normal + 1.0)
            monitor_time = monitoring[model, repeat, 1]
            end_time = endpoint[model, repeat, 1]
            common = eligible & (monitor_time > 0) & (end_time > 0)
            comparison.append(
                {
                    "repeat": name,
                    "sensor": sensor,
                    "common": int(common.sum()),
                    "median_seconds_saved": float(np.median(end_time[common] - monitor_time[common]))
                    if common.any()
                    else None,
                }
            )
    return comparison


def plot(summary, target):
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.5), layout="constrained")
    colors = ("#23715d", "#2978ae")
    for i, sample in enumerate(summary):
        for j, repeat in enumerate(sample["sequential"]):
            models = repeat["cases"][0]["models"]
            baseline = sample["end_only"][j]["cases"][0]["models"]
            position = i * 3 + j
            for k, model in enumerate(models):
                pulse = position + (-0.13 if k == 0 else 0.13)
                label = model["sensor"] if position == 0 else None
                axes[0].scatter(pulse, model["timely"] / model["eligible"], color=colors[k], label=label)
                if model["median_s"] is not None:
                    axes[1].scatter(pulse, model["median_s"], color=colors[k])
                if baseline[k]["median_s"] is not None:
                    axes[1].scatter(pulse, baseline[k]["median_s"], edgecolors=colors[k], facecolors="none")
    axes[0].axhline(0.60, linestyle="--", color="0.4", linewidth=1)
    axes[0].set(ylim=(0, 1.06), ylabel="Доля своевременных тревог")
    axes[1].axhline(60, linestyle="--", color="0.4", linewidth=1)
    axes[1].set(ylim=(7, 64), ylabel="Медиана времени выпуска, с")
    for axis in axes:
        axis.set_xticks([0, 1, 3, 4], ["первый", "последний", "первый", "последний"])
        axis.set_xlabel("Цикл в разбиении 76901 и 76902")
        axis.grid(axis="y", alpha=0.22)
    axes[0].legend(loc="lower left", ncols=2)
    axes[1].set_title("Закрашено · проверка с 10-й секунды")
    fig.savefig(target, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    settings, rows, values = load()
    summary = []
    artifacts = {"settings": settings, "source_rows": rows, "levels": LEVELS, "seconds": TIMES}
    for seed in SEEDS[:1] if args.smoke else SEEDS:
        roles = np.random.default_rng(seed).permutation(len(settings))
        fit, targets = roles[:8], roles[8:]
        evaluated = targets[:3] if args.smoke else targets
        phase = np.median(values[:, 0, 0, fit], axis=-2)
        losses = np.abs(values - phase[:, None, None, None, :])
        cumulative = np.cumsum(losses, axis=-1)[..., MINIMUM - 1 :] / TIMES
        threshold, alarms = apply(cumulative, targets, evaluated, MINIMUM)
        if args.smoke:
            changed_tail = losses.copy()
            changed_tail[..., 33:] += 250
            fresh_scores = np.cumsum(changed_tail, axis=-1)[..., MINIMUM - 1 :] / TIMES
            assert np.array_equal(fresh_scores[..., TIMES <= 33], cumulative[..., TIMES <= 33])
            assert np.all((alarms == 0) | ((alarms >= MINIMUM) & (alarms <= H)))
        end_threshold, end_alarms = apply(cumulative[..., -1:], targets, evaluated, H)
        mae = cumulative[:, :, :, evaluated, -1]
        summaries = {
            "seed": seed,
            "sequential": summarize(mae, alarms),
            "end_only": summarize(mae, end_alarms),
            "paired_vs_end": compare(mae, alarms, end_alarms),
        }
        summary.append(summaries)
        for name, value in {
            "fit": fit,
            "targets": evaluated,
            "forecasts": phase,
            "thresholds": threshold,
            "end_thresholds": end_threshold,
            "mae": mae,
            "scores": cumulative[:, :, :, evaluated],
            "alarms": alarms,
            "end_alarms": end_alarms,
        }.items():
            artifacts[f"{name}_{seed}"] = value
    if not args.smoke:
        output = ROOT / "results"
        output.mkdir(exist_ok=True)
        (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        np.savez_compressed(output / "paths.npz", **artifacts)
        plot(summary, output / "comparison.png")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
