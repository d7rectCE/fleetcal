"""Replay four loss score policies with one whole-period threshold per address."""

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
E82 = runpy.run_path(str(HERE.parent / "E82-joint-memory" / "replay.py"))
E81 = E82["E81"]
HORIZON = E82["HORIZON"]
EFFECTS = E82["EFFECTS"]
SEEDS = (78301, 78302)
METHODS = ("base", "by_tick", "clip", "both")


def scales(components):
    center, upper = np.quantile(components.max(axis=-1), (0.5, 0.9), axis=-1)
    return center[..., None], upper[..., None]


def tick_scales(components):
    shape = (*components.shape[:2], components.shape[-1])
    center = np.full(shape, np.nan)
    upper = np.full(shape, np.nan)
    for window, model, tick in np.ndindex(shape):
        values = components[window, model, :, tick]
        finite = values[np.isfinite(values)]
        if len(finite) >= 4:
            center[window, model, tick], upper[window, model, tick] = np.quantile(finite, (0.5, 0.9))
    return center, upper


def cap_losses(losses, cap):
    return np.minimum(losses, cap.reshape((-1,) + (1,) * (losses.ndim - 1)))


def fit(losses, minimum, *, vectorize):
    cap = np.nanquantile(losses, 0.95, axis=(1, 2))
    raw = E82["components"](losses, minimum, vectorize=vectorize)[1:]
    clipped = E82["components"](cap_losses(losses, cap), minimum, vectorize=vectorize)[1:]
    return cap, (scales(raw), tick_scales(raw), scales(clipped), tick_scales(clipped))


def normalize(components, center, upper):
    width = np.maximum(upper - center, np.maximum(0.1 * np.abs(center), 1e-12))
    slots = (*center.shape[:2], *((1,) * (components.ndim - 3)), center.shape[-1])
    normalized = (components - center.reshape(slots)) / width.reshape(slots)
    return np.where(np.isfinite(normalized).all(axis=0), normalized.max(axis=0), -np.inf)


def score(losses, minimum, fitted, *, vectorize):
    cap, scale = fitted
    all_scores = []
    for i, source in enumerate((losses, cap_losses(losses, cap))):
        pair = E82["components"](source, minimum, vectorize=vectorize)[1:]
        all_scores.extend(normalize(pair, *args) for args in scale[2 * i : 2 * i + 2])
    return np.stack(all_scores)


def verify_replay(losses, minimum, fitted, scores, cutoff):
    cap, scale = fitted
    release = np.zeros(scores.shape[:2], dtype=int)
    for m, (center, upper) in enumerate(scale):
        used = losses if m < 2 else cap_losses(losses, cap)
        m_width = np.maximum(upper - center, np.maximum(0.1 * np.abs(center), 1e-12))
        for i, row in enumerate(used):
            single = E82["components"](row[None, None], minimum)[1:, 0, 0]
            for tick, path in enumerate(single.T):
                slot = tick if center.shape[-1] > 1 else 0
                standardized = (path - center[:, i, slot]) / m_width[:, i, slot]
                if np.isfinite(standardized).all() and standardized.max() > cutoff[m, i]:
                    release[m, i] = tick + 1
                    break
    np.testing.assert_array_equal(release, E82["detection"](scores[:, :, None], cutoff)[..., 0])
    prefix = min(20, losses.shape[-1])
    changed = losses.copy()
    changed[..., prefix:] = 1e6
    storm = score(changed[:, None], minimum, fitted, vectorize=np.isfinite(changed).all())[:, :, 0]
    np.testing.assert_allclose(scores[..., :prefix], storm[..., :prefix], atol=1e-11, rtol=1e-11)
    absent = np.full_like(single[:, None, None], -np.inf)
    np.testing.assert_array_equal(normalize(absent, center[:, :1], upper[:, :1]), absent[0])


def bank_diagnostic(scores, losses, cutoff, local):
    outputs = {}
    for name, policy, bound in zip(METHODS, scores, cutoff, strict=True):
        metrics = []
        for paths, raw, threshold in zip(policy, losses, bound, strict=True):
            maxima = paths.max(axis=-1)
            early = paths.argmax(axis=-1) < 10
            largest = np.argsort(-maxima, kind="stable")[: max(1, len(maxima) // 100)]
            exceed = maxima > threshold
            kept = paths[:, 10:].max(axis=-1)
            spikes = raw.max(axis=-1)
            metrics.append(
                {
                    "top_count": len(largest),
                    "early_peak": float(early.mean()),
                    "early_peak_top": float(early[largest].mean()),
                    "median_spike": float(np.median(spikes)),
                    "median_spike_top": float(np.median(spikes[largest])),
                    "bank_cross": int(exceed.sum()),
                    "only_early_cross": int((exceed & (kept <= threshold)).sum()),
                    "threshold_no_early": E82["calibrate"](kept, HORIZON, local),
                }
            )
        outputs[name] = metrics
    return outputs


def synthetic(seed, models, smoke, artifacts):
    random = np.random.default_rng(seed)
    generated = E82["generated"]
    fit_loss = generated(random, 100 if smoke else 500, models)
    fitted = fit(fit_loss, 6, vectorize=True)
    bank_loss = generated(random, 399 if smoke else 9999, models)
    bank_scores = score(bank_loss, 6, fitted, vectorize=True)
    local = 0.036 / models
    cutoff = E82["thresholds"](bank_scores, local)
    meta = {"seed": seed, "models": models, "cutoffs": cutoff.tolist(), "cases": {}}
    label = f"sim_{seed}_{models}"
    if not smoke:
        meta["diagnostic"] = bank_diagnostic(bank_scores, bank_loss, cutoff, local)
        artifacts[f"{label}_bank_maxima"] = bank_scores.max(axis=-1)
        artifacts[f"{label}_cutoffs"] = cutoff
        artifacts[f"{label}_clip"] = fitted[0]
        for name, (center, upper) in zip(METHODS, fitted[1], strict=True):
            artifacts[f"{label}_{name}_center"] = center
            artifacts[f"{label}_{name}_upper"] = upper
    else:
        base_fit = E82["components"](fit_loss, 6, vectorize=True)[1:].max(axis=-1)
        base = E82["normalized_joint"](E82["components"](bank_loss, 6, vectorize=True), base_fit)[-1]
        np.testing.assert_array_equal(base.max(axis=-1), bank_scores[0].max(axis=-1))
        verify_replay(bank_loss[:, 0], 6, fitted, bank_scores[:, :, 0], cutoff)
    del bank_scores, bank_loss

    cases = [("clean", np.zeros(models, dtype=bool), None)]
    for effect in EFFECTS:
        cases.append((f"{effect}_all", np.ones(models, dtype=bool), effect))
        cases.extend((f"{effect}_{i}", changed, effect) for i, changed in enumerate(np.eye(models, dtype=bool)))
    for name, changed, effect in cases:
        count = 60 if smoke else (6000 if effect else 24000)
        normal = generated(random, count, models)
        starts = random.integers(16, 26, size=count) if effect else np.full(count, HORIZON + 1)
        length, magnitude, deadline = EFFECTS[effect] if effect else (0, 0.0, 0)
        ticks = np.arange(1, HORIZON + 1)
        active = (starts[:, None] <= ticks) & (ticks < starts[:, None] + length)
        losses = normal + magnitude * changed[:, None, None] * active
        alarms = E82["detection"](score(losses, 6, fitted, vectorize=True), cutoff)
        if smoke and effect and not changed.all():
            healthy = E82["detection"](score(normal, 6, fitted, vectorize=True), cutoff)
            np.testing.assert_array_equal(alarms[:, ~changed], healthy[:, ~changed])
        elif not smoke:
            artifacts[f"{label}_{name}_starts"] = starts
            artifacts[f"{label}_{name}_alarms"] = alarms
        meta["cases"][name] = {
            method: E82["analytic_summary"](row, changed, starts, deadline)
            for method, row in zip(METHODS, alarms, strict=True)
        }
    return meta


def zema(source, smoke, artifacts):
    folder, original = E81["source"](source)
    values = original["load"]()[-1][:2]
    results = []
    with (
        np.load(folder / "results" / "paths.npz", allow_pickle=False) as prior,
        np.load(HERE.parent / "E82-joint-memory/results/paths.npz", allow_pickle=False) as baseline,
    ):
        for seed in original["SEEDS"][:1] if smoke else original["SEEDS"]:
            training, indices = (prior[f"{key}_{seed}"] for key in ("fit", "targets"))
            forecasts = prior[f"forecasts_{seed}" if source == "E69" else f"phase_{seed}"][:2]
            loss = np.abs(values - forecasts[:, None, None, None, :])
            fitted = fit(loss[:, 0, 0, training], 10, vectorize=False)
            scores = score(loss[:, :, :, indices], 10, fitted, vectorize=False)
            saturated = np.broadcast_to(fitted[0][:, None, None], (2, 1, loss.shape[-1]))
            ceilings = score(saturated, 10, fitted, vectorize=False)[2:, :, 0].max(axis=-1)
            full = loss[:, :, :, indices].mean(axis=-1)
            normal = full[:, :, 0]
            delta = np.ones(2) if source == "E69" else original["DELTA"][:2]
            goal = full[:, :, 1:] >= np.maximum(1.5 * normal, normal + delta[:, None, None])[:, :, None]
            old_alarm = prior[f"alarms_{seed}" if source == "E69" else f"alerts_{seed}_60_1"]
            role = np.arange(len(indices))
            keep = role[:3] if smoke else role
            case = {"seed": seed, "methods": {}, "clip": fitted[0].tolist(), "saturation": {}}
            for name, policy in zip(METHODS, scores, strict=True):
                maxima = policy[:, 0, 0].max(axis=-1)
                cutoff = np.array([[E82["calibrate"](row[role != i], 60, 0.025) for i in keep] for row in maxima])
                alarms = E81["crossings"](policy[:, :, :, keep], cutoff[:, None, None, :, None])
                if name == "base":
                    np.testing.assert_array_equal(alarms, baseline[f"{source}_{seed}_joint_alarms"][..., keep])
                if not smoke:
                    artifacts[f"{source}_{seed}_{name}_alarms"] = alarms
                    artifacts[f"{source}_{seed}_{name}_thresholds"] = cutoff
                if name in ("clip", "both"):
                    ceiling = ceilings[METHODS.index(name) - 2]
                    at_ceiling = policy[:, :, 1:, keep].max(axis=-1) == ceiling[:, None, None, None]
                    case["saturation"][name] = {
                        "ceiling": ceiling.tolist(),
                        "cutoffs_at_ceiling": (cutoff == ceiling[:, None]).sum(axis=1).tolist(),
                        "alternatives_at_ceiling": at_ceiling.sum(axis=(1, 2, 3)).tolist(),
                    }
                case["methods"][name] = []
                for repeat in range(2):
                    false = (alarms[:, repeat, 0] > 0).sum(axis=1)
                    effects = [
                        E81["summarize"](
                            len(keep),
                            false,
                            alarms[:, repeat, level],
                            goal[:, repeat, level - 1, keep],
                            (30, 60),
                            20,
                            old_alarm[:, repeat, level, keep],
                        )
                        for level in (1, 2)
                    ]
                    case["methods"][name].append({"false": false.tolist(), "periods": len(keep), "effects": effects})
            results.append(case)
    return results


def bike(smoke, artifacts):
    path, source = E81["source"]("E78")
    params = json.loads((path / "results" / "summary.json").read_text(encoding="utf-8"))
    with np.load(path / "results" / "paths.npz", allow_pickle=False) as archive:
        dates = pd.DatetimeIndex(archive["dates"])
        bank, test, roles = (archive[key] for key in ("bank", "test", "roles"))
        loss = archive["losses"].transpose(2, 0, 1)
        old = archive["live"].T
    observed = np.isfinite(loss).all(axis=0).sum(axis=1)
    training = (dates.year == 2011) & (roles == "workday") & (observed >= 18)
    fitted = fit(loss[:, training], 6, vectorize=False)
    scores = score(loss, 6, fitted, vectorize=False)
    cutoff = E82["thresholds"](scores[:, :, bank], 0.025)
    checked = test[:3] if smoke else test
    alarms = E82["detection"](scores[:, :, checked], cutoff)
    with np.load(HERE.parent / "E82-joint-memory/results/paths.npz", allow_pickle=False) as baseline:
        np.testing.assert_array_equal(alarms[0], baseline["bike_alarms"][-1, :, : len(checked)])
    if smoke:
        verify_replay(loss[:, checked[0]], 6, fitted, scores[:, :, checked[0]], cutoff)
        return {}
    mean = np.divide(np.nansum(loss, axis=-1), observed, where=observed > 0, out=np.full(loss.shape[:2], np.nan))
    goal = mean >= np.asarray(params["target"])[:, None]
    artifacts["bike_thresholds"] = cutoff
    artifacts["bike_alarms"] = alarms
    output = {"fit": int(training.sum()), "clip_values": fitted[0].tolist()}
    for name, model in zip(METHODS, alarms, strict=True):
        alarm = np.zeros_like(old)
        alarm[:, checked] = model
        endpoints = {}
        for quarter in (3, 4):
            mask = (dates[checked].quarter == quarter) & (observed[checked] >= 18)
            clean = checked[mask & (roles[checked] == "workday")]
            alternative = checked[mask & (roles[checked] == "weekend")]
            false = (alarm[:, clean] > 0).sum(axis=1)
            endpoints[str(quarter)] = {
                "false": false.tolist(),
                "periods": len(clean),
                "bounds_descriptive": source["interval"](clean, alarm.T, dates),
                "effects": E81["summarize"](
                    len(clean), false, alarm[:, alternative], goal[:, alternative], (12, 24), 12, old[:, alternative]
                ),
            }
        output[name] = endpoints
    return output


def chart(result, path):
    names = ("E82", "По такту", "Ограничение", "Обе обработки")
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.9), layout="constrained")
    for i, (label, method) in enumerate(zip(names, METHODS, strict=True)):
        for j, panel in enumerate(result["known"]):
            point = (0 if panel["models"] == 2 else 1) + 0.14 * (i - 1.5)
            cases = panel["cases"]
            for k, prefix in enumerate(("short", "long")):
                power = [
                    row["lower"]
                    for condition, entries in cases.items()
                    if condition.startswith(prefix)
                    for row in entries[method]["changed"]
                ]
                axes[k].scatter(point, min(power), color=f"C{i}", label=label if j == 0 else None, alpha=0.8)
    for axis, title in zip(axes, ("Короткое ухудшение", "Длинное ухудшение"), strict=True):
        axis.axhline(0.60, color="0.4", linestyle="--")
        axis.set_title(title)
        axis.set_xticks([0, 1], ["2 модели", "4 модели"])
        axis.set_ylim(-0.025, 1.025)
        axis.grid(alpha=0.2, axis="y")
    axes[0].set_ylabel("Худшая нижняя граница доли в срок")
    axes[1].legend(fontsize=8)
    fig.savefig(path, dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    arrays = {}
    result = {
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "pandas": pd.__version__,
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
