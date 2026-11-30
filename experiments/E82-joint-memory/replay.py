"""Test jointly calibrated short and long loss windows on each address."""

import argparse
import json
import runpy
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import beta

from fleetcal import JointScore, LossPathPolicy
from fleetcal.period import PeriodCalibration

HERE = Path(__file__).resolve().parent
E81 = runpy.run_path(str(HERE.parent / "E81-loss-memory-transfer" / "replay.py"))
HORIZON = 60
SEEDS = (78201, 78202)
NAMES = ("cumulative", "short", "long", "joint")
EFFECTS = {"short": (10, 2.4, 10), "long": (30, 1.25, 24)}


def policies(horizon, minimum):
    ticks = range(minimum, horizon + 1)
    return (
        LossPathPolicy(horizon, ticks, minimum_targets=minimum),
        LossPathPolicy(horizon, ticks, minimum_targets=minimum, window_ticks=max(minimum, horizon // 6)),
        LossPathPolicy(horizon, ticks, minimum_targets=minimum, window_ticks=horizon // 2),
    )


def components(losses, minimum, *, vectorize=False):
    if not vectorize:
        return np.stack([E81["score_paths"](losses, policy) for policy in policies(losses.shape[-1], minimum)])
    length = losses.shape[-1]
    ticks = np.arange(1, length + 1)
    summed = np.concatenate((np.zeros((*losses.shape[:-1], 1)), np.cumsum(losses, axis=-1)), axis=-1)
    memory = (length, max(minimum, length // 6), length // 2)
    scores = []
    for size in memory:
        from_tick = np.maximum(0, ticks - size)
        values = (summed[..., 1:] - summed[..., from_tick]) / (ticks - from_tick)
        values[..., : minimum - 1] = -np.inf
        scores.append(values)
    return np.stack(scores)


def normalized_joint(components_, training_maxima, *, check=False):
    center, upper = np.quantile(training_maxima, (0.5, 0.9), axis=-1)
    width = np.maximum(upper - center, np.maximum(0.1 * np.abs(center), 1e-12))
    pair = components_[1:]
    expand = (slice(None), slice(None)) + (None,) * (pair.ndim - 2)
    available = np.isfinite(pair).all(axis=0)
    normalized = ((pair - center[expand]) / width[expand]).max(axis=0)
    running = np.maximum.accumulate(np.where(available, normalized, -np.inf), axis=-1)
    combined = np.where(available, running, -np.inf)
    if check:
        for model in range(pair.shape[1]):
            rule = JointScore(training_maxima[:, model].T, aggregation="max")
            row = pair[:, model].reshape(2, -1, pair.shape[-1])[:, 0].T
            replayed = [rule.observe([x if np.isfinite(x) else None for x in scores]) for scores in row]
            direct = [x if x is not None else -np.inf for x in replayed]
            np.testing.assert_allclose(direct, combined[model].reshape(-1, pair.shape[-1])[0], rtol=1e-12)
    return np.concatenate((components_, combined[None]))


def generated(random, count, models):
    state = np.zeros((models, count))
    losses = np.empty((models, count, HORIZON))
    for t in range(-120, HORIZON):
        common = random.random(count) < 0.5
        shared = random.standard_t(4, size=count)
        innovation = random.standard_t(4, size=(models, count))
        state = 0.45 * state + np.where(common, shared, innovation)
        if t >= 0:
            losses[:, :, t] = np.abs(state)
    return losses


def calibrate(maxima, horizon, local):
    return PeriodCalibration(maxima, horizon=horizon, level=local).threshold


def thresholds(scores, local):
    maxima = scores.max(axis=-1)
    return np.array([[calibrate(row, scores.shape[-1], local) for row in method] for method in maxima])


def detection(scores, cutoffs):
    return E81["crossings"](scores, cutoffs[..., None, None])


def split_alerts(scores, cutoffs):
    first = detection(scores, cutoffs)
    combined = np.where(first > 0, first, scores.shape[-1] + 1).min(axis=0)
    return np.where(combined <= scores.shape[-1], combined, 0)


def lower(k, n, tail):
    return float(beta.ppf(tail, k, n - k + 1)) if k else 0.0


def upper(k, n, tail):
    return float(beta.ppf(1 - tail, k + 1, n - k)) if k < n else 1.0


def analytic_summary(alarms, changed, starts, deadline):
    n = alarms.shape[-1]
    healthy = np.flatnonzero(~changed)
    changed_models = np.flatnonzero(changed)
    false = (alarms[healthy] > 0).sum(axis=-1)
    healthy_bounds = [upper(value, n, 0.05 / len(healthy)) for value in false]
    hit = (alarms[changed_models] >= starts) & (alarms[changed_models] < starts + deadline)
    hits = hit.sum(axis=-1)
    trials = [
        {
            "model": int(model),
            "hit": int(count),
            "lower": lower(count, n, 0.05 / len(changed_models)),
            "preempted": int(((alarms[model] > 0) & (alarms[model] < starts)).sum()),
            "delay_median": float(np.median((alarms[model] - starts + 1)[mask])) if count else None,
        }
        for model, mask, count in zip(changed_models, hit, hits, strict=True)
    ]
    return {
        "periods": n,
        "healthy_indices": healthy.tolist(),
        "false": false.tolist(),
        "upper": healthy_bounds,
        "park_ev": int(false.sum()) / n,
        "park_upper": sum(healthy_bounds),
        "changed": trials,
    }


def simulated(seed, models, smoke, artifacts, *, compare_split=False):
    generator = np.random.default_rng(seed)
    fitting = components(generated(generator, 100 if smoke else 500, models), 6, vectorize=True)[1:].max(axis=-1)
    scores = components(generated(generator, 399 if smoke else 9999, models), 6, vectorize=True)
    null_bank = normalized_joint(scores, fitting, check=smoke)
    cutoffs = thresholds(null_bank, 0.036 / models)
    split_cutoffs = thresholds(scores[1:], 0.018 / models) if compare_split else None
    del scores, null_bank
    meta = {"seed": seed, "models": models, "cutoffs": cutoffs.tolist(), "cases": {}}
    key = f"sim_{seed}_{models}"
    if not smoke:
        artifacts[f"{key}_fit"] = fitting
        artifacts[f"{key}_thresholds"] = cutoffs
    if split_cutoffs is not None:
        meta["bonferroni_cutoffs"] = split_cutoffs.tolist()
    patterns = [("clean", np.zeros(models, dtype=bool), None, 24_000)]
    for effect in EFFECTS:
        patterns.append((f"{effect}_all", np.ones(models, dtype=bool), effect, 4000))
        for i, changed in enumerate(np.eye(models, dtype=bool)):
            patterns.append((f"{effect}_{i}", changed, effect, 2000))
    for condition, changed, effect, count in patterns:
        count = 60 if smoke else count
        normal = generated(generator, count, models)
        starts = generator.integers(16, 26, size=count) if effect else np.full(count, HORIZON + 1)
        length, magnitude, deadline = EFFECTS[effect] if effect else (0, 0.0, 0)
        ticks = np.arange(1, HORIZON + 1)
        transitory = (starts[:, None] <= ticks) & (ticks < starts[:, None] + length)
        losses = normal + magnitude * changed[:, None, None] * transitory
        batch = components(losses, 6, vectorize=True)
        if smoke:
            np.testing.assert_allclose(batch[:, :, :2], components(losses[:, :2], 6), rtol=1e-12)
        replay = normalized_joint(batch, fitting, check=smoke)
        alarms = detection(replay, cutoffs)
        if smoke and effect and not changed.all():
            control = detection(normalized_joint(components(normal, 6, vectorize=True), fitting), cutoffs)
            np.testing.assert_array_equal(alarms[:, ~changed], control[:, ~changed])
        meta["cases"][condition] = {
            name: analytic_summary(row, changed, starts, deadline) for name, row in zip(NAMES, alarms, strict=True)
        }
        if split_cutoffs is not None:
            split = split_alerts(batch[1:], split_cutoffs)
            meta["cases"][condition]["bonferroni"] = analytic_summary(split, changed, starts, deadline)
            artifacts[f"{key}_{condition}_bonferroni"] = split
        if not smoke:
            artifacts[f"{key}_{condition}_starts"] = starts
            artifacts[f"{key}_{condition}_alarms"] = alarms
    return meta


def measured_case(source, smoke, artifacts):
    folder, original = E81["source"](source)
    results = []
    values = original["load"]()[-1][:2]
    with np.load(folder / "results" / "paths.npz", allow_pickle=False) as saved:
        for seed in original["SEEDS"][:1] if smoke else original["SEEDS"]:
            training, indices = (saved[f"{key}_{seed}"] for key in ("fit", "targets"))
            forecast = saved[f"forecasts_{seed}" if source == "E69" else f"phase_{seed}"][:2]
            loss = np.abs(values - forecast[:, None, None, None, :])
            fit_component = components(loss[:, 0, 0, training], 10)
            fit_maxima = fit_component[1:].max(axis=-1)
            scores = normalized_joint(components(loss[:, :, :, indices], 10), fit_maxima, check=smoke)
            case = {"seed": seed, "methods": {}}
            role = np.arange(len(indices))
            keep = role[:3] if smoke else role
            full = loss[:, :, :, indices].mean(axis=-1)
            normal = full[:, :, 0]
            delta = np.ones(2) if source == "E69" else original["DELTA"][:2]
            goal = full[:, :, 1:] >= np.maximum(1.5 * normal, normal + delta[:, None, None])[:, :, None]
            old_alarm = saved[f"alarms_{seed}" if source == "E69" else f"alerts_{seed}_60_1"]
            for name, method in zip(NAMES, scores, strict=True):
                maxima = method[:, 0, 0].max(axis=-1)
                cutoffs = np.array([[calibrate(row[role != i], 60, 0.025) for i in keep] for row in maxima])
                alarms = E81["crossings"](method[:, :, :, keep], cutoffs[:, None, None, :, None])
                if name == "cumulative":
                    np.testing.assert_array_equal(alarms, old_alarm[:, :, :, keep])
                if not smoke:
                    artifacts[f"{source}_{seed}_{name}_alarms"] = alarms
                    artifacts[f"{source}_{seed}_{name}_thresholds"] = cutoffs
                case["methods"][name] = []
                for repeat in range(2):
                    false = (alarms[:, repeat, 0] > 0).sum(axis=1)
                    cases = [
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
                    case["methods"][name].append({"false": false.tolist(), "periods": len(keep), "effects": cases})
            results.append(case)
    return results


def bike(smoke, artifacts, *, compare_split=False):
    path, source = E81["source"]("E78")
    parameters = json.loads((path / "results" / "summary.json").read_text(encoding="utf-8"))
    with np.load(path / "results" / "paths.npz", allow_pickle=False) as archive:
        dates = pd.DatetimeIndex(archive["dates"])
        bank, test, roles = (archive[key] for key in ("bank", "test", "roles"))
        loss = archive["losses"].transpose(2, 0, 1)
        old = archive["live"].T
    observed = np.isfinite(loss).all(axis=0).sum(axis=1)
    fit = (dates.year == 2011) & (roles == "workday") & (observed >= 18)
    base = components(loss, 6)
    scaling = base[1:, :, fit].max(axis=-1)
    scores = normalized_joint(base, scaling, check=smoke)
    cutoff = thresholds(scores[:, :, bank], 0.025)
    checked = test[:3] if smoke else test
    alarms = detection(scores[:, :, checked], cutoff)
    np.testing.assert_array_equal(alarms[0], old[:, checked])
    if smoke:
        return {}
    output = {"fit": int(fit.sum())}
    mean = np.divide(np.nansum(loss, axis=-1), observed, where=observed > 0, out=np.full(loss.shape[:2], np.nan))
    goal = mean >= np.asarray(parameters["target"])[:, None]
    artifacts["bike_thresholds"] = cutoff
    artifacts["bike_alarms"] = alarms
    evaluated = list(zip(NAMES, alarms, strict=True))
    if compare_split:
        split_cutoff = thresholds(scores[1:3, :, bank], 0.0125)
        split = split_alerts(scores[1:3, :, checked], split_cutoff)
        evaluated.append(("bonferroni", split))
        artifacts["bike_bonferroni_thresholds"] = split_cutoff
        artifacts["bike_bonferroni"] = split
    for name, model in evaluated:
        alarm = np.zeros_like(old)
        alarm[:, checked] = model
        rows = {}
        for quarter in (3, 4):
            mask = (dates[checked].quarter == quarter) & (observed[checked] >= 18)
            clean = checked[mask & (roles[checked] == "workday")]
            alternative = checked[mask & (roles[checked] == "weekend")]
            false = (alarm[:, clean] > 0).sum(axis=1)
            rows[str(quarter)] = {
                "false": false.tolist(),
                "periods": len(clean),
                "bounds_descriptive": source["interval"](clean, alarm.T, dates),
                "effects": E81["summarize"](
                    len(clean), false, alarm[:, alternative], goal[:, alternative], (12, 24), 12, old[:, alternative]
                ),
            }
        output[name] = rows
    return output


def chart(result, output):
    fig, axes = plt.subplots(1, 2, figsize=(9.3, 3.55), layout="constrained")
    for i, method in enumerate(NAMES):
        for j, panel in enumerate(result["known"]):
            n = panel["models"]
            point = (0 if n == 2 else 1) + 0.14 * (i - 1.5)
            power = [row["lower"] for condition in panel["cases"].values() for row in condition[method]["changed"]]
            risk = [condition[method]["park_upper"] for condition in panel["cases"].values()]
            show = ("Накопленная", "Короткая", "Длинная", "Совместная")[i] if j == 0 else None
            axes[0].scatter(point, min(power), color=f"C{i}", label=show, alpha=0.75)
            axes[1].scatter(point, max(risk), color=f"C{i}", alpha=0.75)
    for axis, limit, text in zip(
        axes, (0.60, 0.05), ("Нижняя граница доли в срок", "Верхняя граница E[V]"), strict=True
    ):
        axis.axhline(limit, color="0.4", linestyle="--")
        axis.set_ylabel(text)
        axis.set_xticks([0, 1], ["2 модели", "4 модели"])
        axis.grid(alpha=0.2, axis="y")
    axes[0].legend(fontsize=8)
    axes[0].set_ylim(0, 1.05)
    fig.savefig(output, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--bonferroni-diagnostic", action="store_true")
    args = parser.parse_args()
    arrays = {}
    result = {
        "known": [
            simulated(seed, models, args.smoke, arrays, compare_split=args.bonferroni_diagnostic)
            for seed in (SEEDS[:1] if args.smoke else SEEDS)
            for models in (2, 4)
        ],
        "E69": measured_case("E69", args.smoke, arrays),
        "E70": measured_case("E70", args.smoke, arrays),
        "E78": bike(args.smoke, arrays, compare_split=args.bonferroni_diagnostic),
    }
    if args.bonferroni_diagnostic and not args.smoke:
        folder = HERE / "results"
        folder.mkdir(exist_ok=True)
        result["zema_diagnostic"] = {
            "periods": 39,
            "minimum_tail": 1 / 40,
            "window_level": 0.0125,
            "window_threshold_reachable": np.isfinite(calibrate(np.ones(39), 60, 0.0125)).item(),
        }
        (folder / "bonferroni.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        selected = {key: value for key, value in arrays.items() if "bonferroni" in key}
        np.savez_compressed(folder / "bonferroni.npz", **selected)
    elif not args.smoke:
        folder = HERE / "results"
        folder.mkdir(exist_ok=True)
        (folder / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        np.savez_compressed(folder / "paths.npz", **arrays)
        chart(result, folder / "comparison.png")
    print(json.dumps({"smoke": args.smoke, "cohorts": len(result["known"])}))


if __name__ == "__main__":
    main()
