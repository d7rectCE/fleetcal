"""Test soft tails and a separately scaled peak inside one address monitor."""

import argparse
import json
import platform
import runpy
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import scipy

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
E83 = runpy.run_path(str(HERE.parent / "E83-robust-memory" / "replay.py"))
E82, E81 = E83["E82"], E83["E81"]
HORIZON = E82["HORIZON"]
METHODS = ("base", "hard", "soft", "parallel")
EFFECTS = E82["EFFECTS"] | {"spike": (1, 20.0, 3)}
SEEDS = (78401, 78402)
SLOPE = 0.125


def compress(loss, cap):
    limited = E83["cap_losses"](loss, cap)
    return limited + SLOPE * (loss - limited)


def windows(loss, minimum, vectorize):
    return E82["components"](loss, minimum, vectorize=vectorize)[1:]


def peak_score(loss, hard):
    return np.where(np.isfinite(hard) & np.isfinite(loss), loss, -np.inf)


def lane_fit(parts):
    center = np.full(parts.shape[:2], np.nan)
    upper = np.full(parts.shape[:2], np.nan)
    for i, maxima in enumerate(parts.max(axis=-1)):
        for model, values in enumerate(maxima):
            finite = values[np.isfinite(values)]
            if len(finite) >= 4:
                center[i, model], upper[i, model] = np.quantile(finite, (0.5, 0.99))
    return center, upper


def scaled_lanes(loss, hard, parameters):
    center, upper = parameters
    width = np.maximum(upper - center, np.maximum(0.1 * np.abs(center), 1e-12))
    slices = (slice(None), slice(None)) + (None,) * (loss.ndim - 1)
    values = (np.stack((hard, peak_score(loss, hard))) - center[slices]) / width[slices]
    return np.where(np.isfinite(values), values, -np.inf)


def fit(loss, minimum, *, vectorize):
    cap = np.nanquantile(loss, 0.95, axis=(1, 2))
    raw = windows(loss, minimum, vectorize)
    clipped = windows(E83["cap_losses"](loss, cap), minimum, vectorize)
    compressed = windows(compress(loss, cap), minimum, vectorize)
    scale = (E83["scales"](raw), E83["tick_scales"](clipped), E83["tick_scales"](compressed))
    hard = E83["normalize"](clipped, *scale[1])
    return cap, scale, lane_fit(np.stack((hard, peak_score(loss, hard))))


def replay(loss, minimum, fitted, *, vectorize):
    cap, scale, anchors = fitted
    paths = (loss, E83["cap_losses"](loss, cap), compress(loss, cap))
    base, hard, soft = [
        E83["normalize"](windows(path, minimum, vectorize), *rule) for path, rule in zip(paths, scale, strict=True)
    ]
    lanes = scaled_lanes(loss, hard, anchors)
    return np.stack((base, hard, soft, lanes.max(axis=0))), lanes


def channel_flags(lanes, limits, alerts):
    tick = np.maximum(alerts - 1, 0)[..., None]
    values = np.take_along_axis(lanes, tick[None], axis=-1)[..., 0]
    part = (values > limits[None]) & (alerts[None] > 0)
    return part[0].astype(np.uint8) + 2 * part[1].astype(np.uint8)


def flags_in_time(flags, alarms, changed, starts, deadline):
    timely = (alarms >= starts) & (alarms < starts + deadline)
    return {
        "healthy": [np.bincount(k, minlength=4)[1:].tolist() for k in flags[~changed]],
        "changed_in_time": [
            np.bincount(k[mask], minlength=4)[1:].tolist()
            for k, mask in zip(flags[changed], timely[changed], strict=True)
        ],
    }


def check_prefix(loss, minimum, fitted, cutoff, expected):
    exact, lanes = replay(loss, minimum, fitted, vectorize=False)
    np.testing.assert_allclose(exact, expected, atol=1e-11, rtol=1e-11)
    edited = loss.copy()
    split = min(20, loss.shape[-1] - 1)
    edited[..., split:] += 1e5
    edited_scores, _ = replay(edited, minimum, fitted, vectorize=False)
    np.testing.assert_array_equal(edited_scores[..., :split], exact[..., :split])
    individual = E82["detection"](lanes, np.broadcast_to(cutoff[-1], cutoff[:2].shape))
    horizon = loss.shape[-1]
    earliest = np.where(individual > 0, individual, horizon + 1).min(axis=0)
    np.testing.assert_array_equal(np.where(earliest <= horizon, earliest, 0), E82["detection"](exact, cutoff)[-1])
    missing = np.full_like(loss, np.nan)
    imitation_hard = np.zeros_like(loss)
    np.testing.assert_array_equal(scaled_lanes(missing, imitation_hard, fitted[2])[1], -np.inf)
    empty, _ = replay(missing, minimum, fitted, vectorize=False)
    np.testing.assert_array_equal(empty, -np.inf)


def synthetic(seed, models, smoke, artifacts):
    random = np.random.default_rng(seed)
    generated = E82["generated"]
    development = generated(random, 100 if smoke else 500, models)
    fitted = fit(development, 6, vectorize=True)
    bank_loss = generated(random, 399 if smoke else 9999, models)
    bank, lanes = replay(bank_loss, 6, fitted, vectorize=True)
    local = 0.032 / models
    cutoff = E82["thresholds"](bank, local)
    label = f"sim_{seed}_{models}"
    if smoke:
        check_prefix(bank_loss[:, :2], 6, fitted, cutoff, bank[:, :, :2])
        earlier_fit = E83["fit"](development, 6, vectorize=True)
        np.testing.assert_array_equal(E83["score"](bank_loss, 6, earlier_fit, vectorize=True)[[0, 3]], bank[:2])
    else:
        artifacts[f"{label}_maxima"] = bank.max(axis=-1)
        artifacts[f"{label}_cutoffs"] = cutoff
        artifacts[f"{label}_anchor"] = np.stack(fitted[2])
        artifacts[f"{label}_clip"] = fitted[0]
    del bank, lanes, bank_loss
    summary = {"seed": seed, "models": models, "cutoffs": cutoff.tolist(), "cases": {}}
    patterns = [("healthy", np.zeros(models, dtype=bool), None)]
    for name in EFFECTS:
        patterns.append((f"{name}_all", np.ones(models, dtype=bool), name))
        patterns.extend((f"{name}_{i}", changed, name) for i, changed in enumerate(np.eye(models, dtype=bool)))
    ticks = np.arange(1, HORIZON + 1)
    for case, changed, effect in patterns:
        n = 60 if smoke else (12_000 if effect else 32_000)
        normal = generated(random, n, models)
        starting = random.integers(16, 26, size=n) if effect else np.full(n, HORIZON + 1)
        length, impact, deadline = EFFECTS[effect] if effect else (0, 0.0, 0)
        active = (starting[:, None] <= ticks) & (ticks < starting[:, None] + length)
        loss = normal + impact * changed[:, None, None] * active
        scores, lanes = replay(loss, 6, fitted, vectorize=True)
        alarms = E82["detection"](scores, cutoff)
        flags = channel_flags(lanes, cutoff[-1, :, None], alarms[-1])
        np.testing.assert_array_equal(alarms[-1] > 0, flags > 0)
        if smoke and effect and not changed.all():
            unaltered, _ = replay(normal, 6, fitted, vectorize=True)
            np.testing.assert_array_equal(unaltered[:, ~changed], scores[:, ~changed])
        if not smoke:
            artifacts[f"{label}_{case}_starts"] = starting
            artifacts[f"{label}_{case}_alarms"] = alarms
            artifacts[f"{label}_{case}_channels"] = flags
        coverage = {
            name: E82["analytic_summary"](alarm, changed, starting, deadline)
            for name, alarm in zip(METHODS, alarms, strict=True)
        }
        coverage["parallel_channels"] = flags_in_time(flags, alarms[-1], changed, starting, deadline)
        summary["cases"][case] = coverage
    return summary


def zema(name, smoke, artifacts):
    folder, source = E81["source"](name)
    values = source["load"]()[-1][:2]
    rows = []
    with (
        np.load(folder / "results/paths.npz", allow_pickle=False) as archive,
        np.load(E83["HERE"] / "results/paths.npz", allow_pickle=False) as baseline,
    ):
        for seed in source["SEEDS"][:1] if smoke else source["SEEDS"]:
            training, targets = (archive[f"{key}_{seed}"] for key in ("fit", "targets"))
            forecast = archive[f"forecasts_{seed}" if name == "E69" else f"phase_{seed}"][:2]
            loss = np.abs(values - forecast[:, None, None, None, :])
            fitted = fit(loss[:, 0, 0, training], 10, vectorize=False)
            scores, lanes = replay(loss[:, :, :, targets], 10, fitted, vectorize=False)
            full = loss[:, :, :, targets].mean(axis=-1)
            delta = np.ones(2) if name == "E69" else source["DELTA"][:2]
            desired = np.maximum(1.5 * full[:, :, 0], full[:, :, 0] + delta[:, None, None])
            eligible = full[:, :, 1:] >= desired[:, :, None]
            old = archive[f"alarms_{seed}" if name == "E69" else f"alerts_{seed}_60_1"]
            role = np.arange(len(targets))
            keep = role[:3] if smoke else role
            result = {"seed": seed, "methods": {}, "clip": fitted[0].tolist()}
            for method, score in zip(METHODS, scores, strict=True):
                maxima = score[:, 0, 0].max(axis=-1)
                cutoff = np.array([[E82["calibrate"](row[role != j], 60, 0.025) for j in keep] for row in maxima])
                limits = cutoff[:, None, None, :]
                alarms = E81["crossings"](score[:, :, :, keep], limits[..., None])
                if method in ("base", "hard"):
                    prior_method = "base" if method == "base" else "both"
                    np.testing.assert_array_equal(alarms, baseline[f"{name}_{seed}_{prior_method}_alarms"][..., keep])
                if not smoke:
                    artifacts[f"{name}_{seed}_{method}_alarms"] = alarms
                    artifacts[f"{name}_{seed}_{method}_thresholds"] = cutoff
                    if method == "parallel":
                        flags = channel_flags(lanes[:, :, :, :, keep], limits, alarms)
                        artifacts[f"{name}_{seed}_channels"] = flags
                        result["parallel_channels"] = [
                            np.bincount(k[:, 1:, :].ravel(), minlength=4)[1:].tolist() for k in flags
                        ]
                result["methods"][method] = []
                for repeat in range(2):
                    false = (alarms[:, repeat, 0] > 0).sum(axis=1)
                    effects = [
                        E81["summarize"](
                            len(keep),
                            false,
                            alarms[:, repeat, level],
                            eligible[:, repeat, level - 1, keep],
                            (30, 60),
                            20,
                            old[:, repeat, level, keep],
                        )
                        for level in (1, 2)
                    ]
                    result["methods"][method].append(
                        {"false": false.tolist(), "periods": len(keep), "effects": effects}
                    )
            rows.append(result)
    return rows


def bike(smoke, artifacts):
    path, source = E81["source"]("E78")
    params = json.loads((path / "results/summary.json").read_text(encoding="utf-8"))
    with np.load(path / "results/paths.npz", allow_pickle=False) as archive:
        dates = pd.DatetimeIndex(archive["dates"])
        bank, test, roles = (archive[key] for key in ("bank", "test", "roles"))
        loss = archive["losses"].transpose(2, 0, 1)
        old = archive["live"].T
    observed = np.isfinite(loss).all(axis=0).sum(axis=1)
    training = (dates.year == 2011) & (roles == "workday") & (observed >= 18)
    fitted = fit(loss[:, training], 6, vectorize=False)
    scores, lanes = replay(loss, 6, fitted, vectorize=False)
    cutoff = E82["thresholds"](scores[:, :, bank], 0.025)
    checked = test[:3] if smoke else test
    alarms = E82["detection"](scores[:, :, checked], cutoff)
    with np.load(E83["HERE"] / "results/paths.npz", allow_pickle=False) as baseline:
        np.testing.assert_array_equal(alarms[:2], baseline["bike_alarms"][[0, 3], :, : len(checked)])
    if smoke:
        check_prefix(loss[:, checked], 6, fitted, cutoff, scores[:, :, checked])
        return {}
    flags = channel_flags(lanes[:, :, checked], cutoff[-1, :, None], alarms[-1])
    mean = np.divide(np.nansum(loss, axis=-1), observed, where=observed > 0, out=np.full(loss.shape[:2], np.nan))
    goal = mean >= np.asarray(params["target"])[:, None]
    artifacts["bike_thresholds"] = cutoff
    artifacts["bike_alarms"] = alarms
    artifacts["bike_channels"] = flags
    outcome = {"fit": int(training.sum()), "clip": fitted[0].tolist()}
    for name, replayed in zip(METHODS, alarms, strict=True):
        original_axis = np.zeros_like(old)
        original_axis[:, checked] = replayed
        outcome[name] = {}
        for quarter in (3, 4):
            mask = (dates[checked].quarter == quarter) & (observed[checked] >= 18)
            clean = checked[mask & (roles[checked] == "workday")]
            altered = checked[mask & (roles[checked] == "weekend")]
            false = (original_axis[:, clean] > 0).sum(axis=1)
            outcome[name][str(quarter)] = {
                "false": false.tolist(),
                "periods": len(clean),
                "bounds_descriptive": source["interval"](clean, original_axis.T, dates),
                "effects": E81["summarize"](
                    len(clean), false, original_axis[:, altered], goal[:, altered], (12, 24), 12, old[:, altered]
                ),
            }
    return outcome


def chart(result, output):
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.6), layout="constrained", sharey=True)
    labels = ("E82", "E83", "Мягкая", "Два канала")
    titles = ("Короткое", "Длительное", "Единичный пик")
    for method, (name, label) in enumerate(zip(METHODS, labels, strict=True)):
        for j, panel in enumerate(result["known"]):
            position = (panel["models"] == 4) + 0.14 * (method - 1.5)
            for effect, axis in zip(EFFECTS, axes, strict=True):
                power = min(
                    row["lower"]
                    for key, record in panel["cases"].items()
                    if key.startswith(effect)
                    for row in record[name]["changed"]
                )
                axis.scatter(position, power, color=f"C{method}", alpha=0.75, label=label if j == 0 else None)
    for axis, title in zip(axes, titles, strict=True):
        axis.axhline(0.60, color="0.4", linestyle="--")
        axis.set_title(title)
        axis.set_xticks([0, 1], ["2 модели", "4 модели"])
        axis.set_ylim(-0.025, 1.025)
        axis.grid(alpha=0.2, axis="y")
    axes[0].set_ylabel("Худшая нижняя граница доли в срок")
    axes[-1].legend(fontsize=8)
    fig.savefig(output, dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    arrays = {}
    result = {
        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scipy": scipy.__version__,
            "matplotlib": matplotlib.__version__,
        },
        "known": [
            synthetic(seed, models, args.smoke, arrays)
            for seed in (SEEDS[:1] if args.smoke else SEEDS)
            for models in (2, 4)
        ],
        "E69": zema("E69", args.smoke, arrays),
        "E70": zema("E70", args.smoke, arrays),
        "E78": bike(args.smoke, arrays),
    }
    if not args.smoke:
        folder = HERE / "results"
        folder.mkdir(exist_ok=True)
        (folder / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        np.savez_compressed(folder / "paths.npz", **arrays)
        chart(result, folder / "comparison.png")
    print(json.dumps({"smoke": args.smoke, "cohorts": len(result["known"])}))


if __name__ == "__main__":
    main()
