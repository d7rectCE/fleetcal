"""Transfer the E69 cumulative error rule to hydraulic pump forecasts."""

import argparse
import hashlib
import json
import runpy
from itertools import product
from pathlib import Path
from zipfile import ZipFile

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from fleetcal.fleet import CappedFleetCalibration, CappedFleetMonitor
from fleetcal.period import PeriodCalibration

HERE = Path(__file__).resolve().parent
E69 = runpy.run_path(str(HERE.parent / "E69-hydraulic-forecast-fleet" / "replay.py"))
ARCHIVE, EXPECTED, setting_indices = (E69[name] for name in ("ARCHIVE", "EXPECTED", "setting_indices"))
SENSORS = ("PS1", "FS1", "TS1")
DELTA = np.array([0.5, 0.25, 1.0])
SEEDS = (77001, 77002)
LEVELS = (0, 2, 1)
POLICIES = ((60, 1), (60, 10), (30, 10))
CLOCK = np.arange(1, 61)
STATES = np.array(list(product((False, True), repeat=3)))


def load():
    with ARCHIVE.open("rb") as reader:
        if hashlib.file_digest(reader, "sha256").hexdigest() != EXPECTED:
            raise ValueError("Unexpected checksum")
    with ZipFile(ARCHIVE) as archive:
        labels = np.loadtxt(archive.open("profile.txt"), dtype=int)
        settings, rows = setting_indices(labels, 2, LEVELS)
        if len(settings) != 48:
            raise ValueError("Expected 48 equivalent pump settings")
        values = []
        for sensor in SENSORS:
            raw = np.loadtxt(archive.open(f"{sensor}.txt"))
            if raw.shape[0] != len(labels) or raw.shape[1] % len(CLOCK) or not np.isfinite(raw).all():
                raise ValueError(f"Unexpected measurements for {sensor}")
            values.append(raw[rows].reshape(*rows.shape, len(CLOCK), -1).mean(axis=-1))
    return settings, rows, np.stack(values)


def local_alerts(paths, clock, targets, evaluated, members):
    maxima = paths[:members, 0, 0].max(axis=-1)
    thresholds = np.empty((members, len(evaluated)))
    for position, target in enumerate(evaluated):
        reference = maxima[:, targets[targets != target]]
        for model, bank in enumerate(reference):
            thresholds[model, position] = PeriodCalibration(
                bank, level=0.05 / members, horizon=int(clock[-1]), minimum_observations=int(clock[0])
            ).threshold
    crossing = paths[:members, :, :, evaluated] > thresholds[:, None, None, :, None]
    return thresholds, np.where(crossing.any(axis=-1), clock[crossing.argmax(axis=-1)], 0)


def capped_alerts(paths, targets, evaluated, fit, smoke):
    clock = CLOCK[9:]
    paths = paths[..., 9:]
    bank = paths[:, 0, 0].max(axis=-1)
    scales = np.maximum(np.median(bank[:, fit], axis=1), 1e-9)
    standardized = paths / scales[:, None, None, None, None]
    maxima = bank / scales[:, None]
    thresholds = np.empty(len(evaluated))
    alarms = np.zeros((2, len(LEVELS) - 1, len(STATES), len(evaluated), len(SENSORS)), dtype=int)
    for position, target in enumerate(evaluated):
        reference = maxima[:, targets[targets != target]].T
        rule = CappedFleetCalibration(reference, budget=0.05, max_alerts=2)
        assert rule.ready and rule.threshold == reference.max()
        thresholds[position] = rule.threshold
        for repeat in range(2):
            healthy = standardized[:, repeat, 0, target]
            for index in range(len(LEVELS) - 1):
                changed = standardized[:, repeat, index + 1, target]
                monitor = CappedFleetMonitor(rule, horizon=len(clock))
                for scenario, mask in enumerate(STATES):
                    monitor.reset()
                    condition = np.where(mask[:, None], changed, healthy)
                    alerts = alarms[repeat, index, scenario, position]
                    for seconds, scores in zip(clock, condition.T, strict=True):
                        alerts[list(monitor.observe(scores))] = seconds
                    if smoke:
                        assert np.count_nonzero(alerts) <= 2
    return thresholds, scales, alarms


def local_outcomes(mae, alerts, endpoint):
    result = []
    for repeat in range(2):
        healthy = (alerts[:, repeat, 0] > 0).sum(axis=1)
        terminal = (endpoint[:, repeat, 0] > 0).sum(axis=1)
        cases = []
        for index, level in enumerate(LEVELS[1:], 1):
            normal = mae[:2, repeat, 0]
            eligible = mae[:2, repeat, index] >= np.maximum(1.5 * normal, normal + DELTA[:2, None])
            models = []
            for model in range(2):
                times = alerts[model, repeat, index]
                end_times = endpoint[model, repeat, index]
                timely = times[eligible[model] & (times > 0)]
                paired = eligible[model] & (times > 0) & (end_times > 0)
                models.append(
                    {
                        "eligible": int(eligible[model].sum()),
                        "hits": len(timely),
                        "physical_hits": int((times > 0).sum()),
                        "median_s": float(np.median(timely)) if timely.size else None,
                        "endpoint_hits": int((eligible[model] & (end_times > 0)).sum()),
                        "paired": int(paired.sum()),
                        "median_saved": float(np.median(end_times[paired] - times[paired])) if paired.any() else None,
                        "median_mae_normal": float(np.median(normal[model])),
                        "median_mae_changed": float(np.median(mae[model, repeat, index])),
                    }
                )
            cases.append({"level": level, "models": models})
        result.append({"healthy_by_model": healthy.tolist(), "end_by_model": terminal.tolist(), "cases": cases})
    return result


def capped_outcomes(mae, alerts):
    result = []
    for repeat in range(2):
        cases = []
        for index, level in enumerate(LEVELS[1:]):
            normal = mae[:, repeat, 0]
            eligible = (mae[:, repeat, index + 1] >= np.maximum(1.5 * normal, normal + DELTA[:, None])).T
            scenarios = []
            for scenario, changed in enumerate(STATES):
                alarms = alerts[repeat, index, scenario] > 0
                false_count = int(alarms[:, ~changed].sum())
                hits = (alarms & eligible).sum(axis=0)
                scenarios.append(
                    {
                        "changed": [name for name, mode in zip(SENSORS, changed, strict=True) if mode],
                        "false": false_count,
                        "hits": hits[changed].tolist(),
                        "eligible": eligible.sum(axis=0)[changed].tolist(),
                    }
                )
            cases.append({"level": level, "scenarios": scenarios})
        result.append(cases)
    return result


def plot(summary, target):
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 3.4), layout="constrained")
    for position, (_, stride) in enumerate(POLICIES):
        for split, record in enumerate(summary):
            first, last = record["policies"][position]["collections"]
            for model in range(2):
                offset = 0.14 * (2 * model + split - 1.5)
                label = SENSORS[model] if position == 0 and split == 0 else None
                entry = last["cases"][0]["models"][model]
                if entry["eligible"]:
                    axes[0].scatter(
                        position + offset, entry["hits"] / entry["eligible"], color=f"C{model}", label=label
                    )
            offset = 0.14 * (split - 0.5)
            axes[1].scatter(position + offset, sum(last["healthy_by_model"]) / 40, color="C3")
            axes[1].scatter(position + offset, sum(first["healthy_by_model"]) / 40, color="C2", marker="x")
    axes[0].axhline(0.60, color="0.4", linestyle="--")
    axes[0].set(ylabel="Доля в срок, поздние циклы", ylim=(0, 1.06))
    axes[0].legend()
    axes[1].axhline(0.05, color="0.4", linestyle="--")
    axes[1].set(ylabel="Ложные адреса за период", title="Кресты · первый пул, точки · поздний")
    for axis in axes:
        axis.set_xticks(range(len(POLICIES)), [f"{h} с · шаг {s} с" for h, s in POLICIES])
        axis.grid(alpha=0.2, axis="y")
    fig.savefig(target, dpi=165)
    plt.close(fig)


def run(smoke):
    settings, rows, values = load()
    summary = []
    artifacts = {"settings": settings, "rows": rows, "states": STATES, "levels": LEVELS}
    for seed in SEEDS[:1] if smoke else SEEDS:
        roles = np.random.default_rng(seed).permutation(len(settings))
        fit, targets = roles[:8], roles[8:]
        evaluated = targets[:3] if smoke else targets
        phase = np.median(values[:, 0, 0, fit], axis=-2)
        loss = np.abs(values - phase[:, None, None, None, :])
        paths = np.cumsum(loss, axis=-1) / CLOCK
        mae = paths[:, :, :, evaluated, -1]
        if smoke:
            assert np.array_equal(paths[..., :30], np.cumsum(loss[..., :30], axis=-1) / CLOCK[:30])
        for name, value in {"fit": fit, "targets": evaluated, "phase": phase, "mae": mae, "paths": paths}.items():
            artifacts[f"{name}_{seed}"] = value
        record = {"seed": seed, "roles": len(evaluated), "policies": []}
        for horizon, stride in POLICIES:
            clock = np.arange(10, horizon + 1, stride)
            threshold, alerts = local_alerts(paths[..., clock - 1], clock, targets, evaluated, 2)
            end_threshold, endpoint = local_alerts(paths[..., [horizon - 1]], clock[-1:], targets, evaluated, 2)
            record["policies"].append(
                {"horizon": horizon, "stride": stride, "collections": local_outcomes(mae, alerts, endpoint)}
            )
            key = f"{seed}_{horizon}_{stride}"
            artifacts.update(
                {
                    f"threshold_{key}": threshold,
                    f"alerts_{key}": alerts,
                    f"end_threshold_{key}": end_threshold,
                    f"endpoint_{key}": endpoint,
                }
            )
        full = CLOCK[9:]
        three_threshold, three_alerts = local_alerts(paths[..., 9:], full, targets, evaluated, 3)
        assert np.isinf(three_threshold).all() and not three_alerts.any()
        threshold, scale, capped = capped_alerts(paths, targets, evaluated, fit, smoke)
        record["capped"] = capped_outcomes(mae, capped)
        summary.append(record)
        artifacts.update({f"cap_threshold_{seed}": threshold, f"cap_scale_{seed}": scale, f"cap_alert_{seed}": capped})
    return summary, artifacts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    summary, artifacts = run(args.smoke)
    if not args.smoke:
        output = HERE / "results"
        output.mkdir(exist_ok=True)
        (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        np.savez_compressed(output / "paths.npz", **artifacts)
        plot(summary, output / "comparison.png")
    print(json.dumps([{"seed": record["seed"], "roles": record["roles"]} for record in summary]))


if __name__ == "__main__":
    main()
