"""Allocate channel sensitivity on development data, then calibrate whole paths."""

import argparse
import json
import platform
import runpy
from decimal import Decimal
from pathlib import Path

import matplotlib
import numpy as np
import scipy
from scipy.stats import binom

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
E84 = runpy.run_path(str(HERE.parent / "E84-tail-preservation" / "replay.py"))
E83, E82, E81 = (E84[name] for name in ("E83", "E82", "E81"))
EFFECTS = E84["EFFECTS"]
HORIZON = E84["HORIZON"]
METHODS = ("hard", "e84", "split", "selected")
SCHEDULES = (1, 2)
SHARES = np.array((0.05, 0.10, 0.20, 0.30, 0.40, 0.50))
SEEDS = (78601, 78602)


def fit_window(losses):
    cap = np.quantile(losses, 0.95, axis=(1, 2))
    clipped = E83["cap_losses"](losses, cap)
    features = E84["windows"](clipped, 6, vectorize=True)
    return cap, E83["tick_scales"](features)


def channels(losses, fit, *, vectorize=True):
    cap, parameters = fit
    windows = E84["windows"](E83["cap_losses"](losses, cap), 6, vectorize)
    hard = E83["normalize"](windows, *parameters)
    peak = E84["peak_score"](losses, hard)
    return np.stack((hard, peak))


def schedule(path, step):
    if step == 1:
        return path
    allowed = np.arange(1, HORIZON + 1) % step == 0
    dense = path[..., allowed]
    dense[1] = np.maximum(dense[1], path[1][..., ~allowed])
    result = np.full_like(path, -np.inf)
    result[..., allowed] = dense
    return result


def levels(local, shares):
    q = Decimal(str(local))
    peak = [q * Decimal(str(share)) for share in shares]
    return np.array(([float(q - part) for part in peak], [float(part) for part in peak]))


def quantile_anchors(bank, q):
    return np.array(
        [
            [E82["calibrate"](row, HORIZON, level) for row, level in zip(path, qs, strict=True)]
            for path, qs in zip(bank, q, strict=True)
        ]
    )


def first_or(path, cutoffs):
    crossed = (path > cutoffs[..., None, None]).any(axis=0)
    return np.where(crossed.any(axis=-1), crossed.argmax(axis=-1) + 1, 0)


def compare_weight(path, cutoffs, starts, deadline):
    alarm = first_or(path, cutoffs)
    return ((alarm >= starts) & (alarm < starts + deadline)).mean(axis=-1)


def shift(random, normal, changed, effect):
    n = normal.shape[1]
    if effect is None:
        return normal, np.full(n, HORIZON + 1), 0
    starts = random.integers(16, 26, size=n)
    length, amplitude, deadline = EFFECTS[effect]
    ticks = np.arange(1, HORIZON + 1)
    active = (ticks >= starts[:, None]) & (ticks < starts[:, None] + length)
    return normal + amplitude * changed[:, None, None] * active, starts, deadline


def calibrate_design(feature_fit, fit_losses, random, models, smoke, local):
    generated = E82["generated"]
    fit_path = channels(fit_losses, feature_fit)
    development = channels(generated(random, 3999 if smoke else 19999, models), feature_fit)
    centers, axes, old, development_maxima = [], [], [], []
    for step in SCHEDULES:
        old.append(E84["lane_fit"](schedule(fit_path, step)))
        maxima = schedule(development, step).max(axis=-1)
        development_maxima.append(maxima)
        centers.append(np.median(maxima, axis=-1))
        axes.append(np.array([quantile_anchors(maxima, levels(local, np.full(models, w))) for w in SHARES]))
    del development
    axes = np.array(axes)
    centers = np.array(centers)
    eligible = np.isfinite(axes).all(axis=2) & (axes > centers[:, None]).all(axis=2)
    power = np.empty((len(SCHEDULES), len(SHARES), models, len(EFFECTS)))
    for k, effect in enumerate(EFFECTS):
        normal = generated(random, 40 if smoke else 4000, models)
        measured, starts, deadline = shift(random, normal, np.ones(models, dtype=bool), effect)
        path = channels(measured, feature_fit)
        for j, step in enumerate(SCHEDULES):
            branch = schedule(path, step)
            for i, cutoffs in enumerate(axes[j]):
                power[j, i, :, k] = compare_weight(branch, cutoffs, starts, deadline)
    worst = np.where(eligible, power.min(axis=-1), -np.inf)
    if not np.isfinite(worst.max(axis=1)).all():
        raise ValueError("No pair of supported thresholds")
    choice = worst.argmax(axis=1)
    chosen = np.stack([axis[i, :, np.arange(models)].T for axis, i in zip(axes, choice, strict=True)])
    return {
        "old": old,
        "centers": centers,
        "anchors": chosen,
        "weights": SHARES[choice],
        "candidate_power": power,
        "candidate_anchors": axes,
        "candidate_eligible": eligible,
        "development_maxima": development_maxima,
    }


def normalized(path, centers, widths):
    values = (path - centers[..., None, None]) / widths[..., None, None]
    return values.max(axis=0)


def paths(path, design, i):
    m, u = design["old"][i]
    s = np.maximum(u - m, np.maximum(0.1 * np.abs(m), 1e-12))
    center = design["centers"][i]
    width = design["anchors"][i] - center
    return np.stack((path[0], normalized(path, m, s), normalized(path, center, width)))


def fit_cutoffs(path, design, local):
    rules = []
    for i, step in enumerate(SCHEDULES):
        written = schedule(path, step)
        scores = paths(written, design, i).max(axis=-1)
        common = quantile_anchors(scores, np.full(scores.shape[:2], local))
        split = quantile_anchors(written.max(axis=-1), levels(local, design["weights"][i]))
        rules.append((common, split))
    return rules


def evaluate(path, design, rule, i):
    common, split = rule
    scores = paths(path, design, i)
    first = E82["detection"](scores, common)
    both = first_or(path, split)
    result = np.concatenate((first[:2], both[None], first[2:]))
    center = design["centers"][i]
    scale = design["anchors"][i] - center
    effective = center + scale * common[2]
    scaled = (path - center[..., None, None]) / scale[..., None, None]
    flags = E84["channel_flags"](scaled, common[2, :, None], first[2])
    return result, flags, effective, scores[2]


def verify(path, feature_fit, development, rules):
    boundary = levels(0.0095, np.array([0.30]))[1, 0]
    assert E82["calibrate"](np.arange(19999), HORIZON, boundary) == 19942
    dense = channels(path[:, :2], feature_fit, vectorize=False)
    np.testing.assert_allclose(dense, channels(path[:, :2], feature_fit), atol=1e-11, rtol=1e-11)
    modified = path[:, :2].copy()
    modified[..., 22:] += 1e5
    new = channels(modified, feature_fit)
    for i, step in enumerate(SCHEDULES):
        original = schedule(dense, step)
        future = schedule(new, step)
        np.testing.assert_allclose(future[..., :22], original[..., :22], rtol=1e-11)
        common, cutoffs = rules[i]
        alarms, flags, effective, _ = evaluate(original, development, rules[i], i)
        assert np.all((alarms == 0) | (alarms % step == 0))
        direct = E82["detection"](original, cutoffs)
        earliest = np.where(direct > 0, direct, HORIZON + 1).min(axis=0)
        np.testing.assert_array_equal(alarms[2], np.where(earliest <= HORIZON, earliest, 0))
        np.testing.assert_array_equal(alarms[-1] > 0, flags > 0)
        channel = original.copy()
        channel[:] = -np.inf
        channel[1, :, :, 16] = 40
        buffered = schedule(channel, step)
        first = first_or(buffered, np.full(effective.shape, 20.0))
        np.testing.assert_array_equal(first, 17 if step == 1 else 18)
        np.testing.assert_allclose(
            (effective - development["centers"][i]) / (development["anchors"][i] - development["centers"][i]),
            np.broadcast_to(common[2], effective.shape),
        )


def record_frontier(score, changed, starts, deadline):
    ticks = np.arange(1, score.shape[-1] + 1)
    early = ticks < starts[:, None]
    timely = (ticks >= starts[:, None]) & (ticks < starts[:, None] + deadline)
    return (
        changed,
        score.max(axis=-1),
        np.where(early, score[changed], -np.inf).max(axis=-1),
        np.where(timely, score[changed], -np.inf).max(axis=-1),
    )


def test_frontier(records, models):
    address_limit = 0.05 / models
    cutoffs = np.full(models, -np.inf)
    origin = [None] * models
    for name, (changed, maxima, _, _) in records.items():
        if changed.all():
            continue
        size = maxima.shape[-1]
        tail = 0.05 / int((~changed).sum())
        admissible = np.flatnonzero(binom.cdf(np.arange(size + 1), size, address_limit) <= tail)
        if not len(admissible):
            raise ValueError("The test bank cannot certify even zero false alerts")
        permitted = admissible[-1]
        for model in np.flatnonzero(~changed):
            threshold = np.partition(maxima[model], size - permitted - 1)[size - permitted - 1]
            if threshold > cutoffs[model]:
                origin[model] = name
                cutoffs[model] = threshold
    timely = {effect: [] for effect in EFFECTS}
    healthy_upper = []
    for name, (changed, maxima, before, during) in records.items():
        size = maxima.shape[-1]
        if not changed.all():
            counts = (maxima[~changed] > cutoffs[~changed, None]).sum(axis=-1)
            healthy_upper.extend(E82["upper"](k, size, 0.05 / len(counts)) for k in counts)
        if changed.any():
            threshold = cutoffs[changed, None]
            optimistic = during > threshold
            hits = (optimistic & (before <= threshold)).sum(axis=-1)
            ceiling = optimistic.sum(axis=-1)
            power = timely[name.split("_")[0]]
            for address, k, best in zip(np.flatnonzero(changed), hits, ceiling, strict=True):
                power.append(
                    {
                        "case": name,
                        "model": int(address),
                        "count": int(k),
                        "lower": E82["lower"](k, size, 0.05 / len(hits)),
                        "optimistic": E82["lower"](best, size, 0.05 / len(hits)),
                    }
                )
    return {
        "cutoffs": cutoffs.tolist(),
        "limiting_null_cases": origin,
        "max_healthy_upper": max(healthy_upper),
        "worst_in_time": {label: min(rows, key=lambda row: row["lower"]) for label, rows in timely.items()},
        "worst_optimistic": {label: min(rows, key=lambda row: row["optimistic"]) for label, rows in timely.items()},
    }


def cohort(seed, models, smoke, arrays, *, diagnostic=False):
    random = np.random.default_rng(seed)
    generator = E82["generated"]
    q = 0.038 / models
    fit_loss = generator(random, 100 if smoke else 500, models)
    feature_fit = fit_window(fit_loss)
    design = calibrate_design(feature_fit, fit_loss, random, models, smoke, q)
    bank = generator(random, 3999 if smoke else 19999, models)
    scored = channels(bank, feature_fit)
    rules = fit_cutoffs(scored, design, q)
    if smoke:
        verify(bank, feature_fit, design, rules)
    key = f"sim_{seed}_{models}"
    result = {"seed": seed, "models": models, "q": q, "schedules": {}}
    diagnostic_records = {step: {} for step in SCHEDULES}
    for i, step in enumerate(SCHEDULES):
        common, split = rules[i]
        center = design["centers"][i]
        effective = center + (design["anchors"][i] - center) * common[2]
        result["schedules"][str(step)] = {
            "weights": design["weights"][i].tolist(),
            "centers": center.tolist(),
            "anchors": design["anchors"][i].tolist(),
            "development_power": design["candidate_power"][i].tolist(),
            "effective": effective.tolist(),
            "common": common.tolist(),
            "split": split.tolist(),
            "cases": {},
        }
        if not smoke:
            arrays[f"{key}_step{step}_dev_maxima"] = design["development_maxima"][i]
            arrays[f"{key}_step{step}_cal_maxima"] = schedule(scored, step).max(axis=-1)
            arrays[f"{key}_step{step}_eligible"] = design["candidate_eligible"][i]
    del bank, scored, fit_loss
    scenarios = [("healthy", np.zeros(models, dtype=bool), None)]
    for effect in EFFECTS:
        scenarios.append((f"{effect}_all", np.ones(models, dtype=bool), effect))
        scenarios.extend((f"{effect}_{j}", changed, effect) for j, changed in enumerate(np.eye(models, dtype=bool)))
    for name, changed, effect in scenarios:
        count = 60 if smoke else (16000 if effect else 32000)
        normal = generator(random, count, models)
        loss, starts, deadline = shift(random, normal, changed, effect)
        path = channels(loss, feature_fit)
        if smoke and effect and not changed.all():
            np.testing.assert_array_equal(path[:, ~changed], channels(normal, feature_fit)[:, ~changed])
        if not smoke:
            arrays[f"{key}_{name}_starts"] = starts
        for i, step in enumerate(SCHEDULES):
            current = schedule(path, step)
            alarms, flags, _, primary = evaluate(current, design, rules[i], i)
            if diagnostic:
                diagnostic_records[step][name] = record_frontier(primary, changed, starts, deadline)
            cells = {
                method: E82["analytic_summary"](alarm, changed, starts, deadline)
                for method, alarm in zip(METHODS, alarms, strict=True)
            }
            cells["selected_channels"] = E84["flags_in_time"](flags, alarms[-1], changed, starts, deadline)
            if not smoke:
                arrays[f"{key}_step{step}_{name}_alarms"] = alarms
                arrays[f"{key}_step{step}_{name}_channels"] = flags
            result["schedules"][str(step)]["cases"][name] = cells
    if diagnostic:
        for step in SCHEDULES:
            result["schedules"][str(step)]["diagnostic"] = test_frontier(diagnostic_records[step], models)
    return result


def endpoints(cases, method):
    timely = {
        effect: min(
            row["lower"]
            for name, scores in cases.items()
            if name.startswith(effect)
            for row in scores[method]["changed"]
        )
        for effect in EFFECTS
    }
    park = max(scores[method]["park_upper"] for scores in cases.values())
    local = max(x for scores in cases.values() for x in scores[method]["upper"])
    return {"timely": timely, "park_upper": park, "local_upper": local}


def chart(cohorts, path):
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.7), layout="constrained", sharey=True)
    labels = ("Окно", "E84", "Раздельно", "Совместно")
    for j, (method, label) in enumerate(zip(METHODS, labels, strict=True)):
        for n, cohort in enumerate(cohorts):
            for step, cell in cohort["schedules"].items():
                offset = (0 if cohort["models"] == 2 else 2) + int(step) - 1
                for effect, axis in zip(EFFECTS, axes, strict=True):
                    axis.scatter(
                        offset + 0.14 * (j - 1.5),
                        cell["endpoints"][method]["timely"][effect],
                        color=f"C{j}",
                        alpha=0.78,
                        label=label if n == 0 and step == "1" else None,
                    )
    for axis, title in zip(axes, ("Короткое", "Длительное", "Одиночный пик"), strict=True):
        axis.set_title(title)
        axis.axhline(0.60, color="0.4", linestyle="--")
        axis.set_xticks(range(4), ("2 / 1", "2 / 2", "4 / 1", "4 / 2"))
        axis.set_xlabel("Модели / шаг проверки")
        axis.set_ylim(-0.025, 1.025)
        axis.grid(alpha=0.2, axis="y")
    axes[0].set_ylabel("Худшая нижняя граница доли в срок")
    axes[2].legend(fontsize=8)
    fig.savefig(path, dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--frontier-diagnostic", action="store_true")
    args = parser.parse_args()
    if args.smoke and args.frontier_diagnostic:
        parser.error("The feasibility diagnostic requires full independent evaluation panels")
    arrays = {}
    cohorts = []
    for seed in SEEDS[:1] if args.smoke else SEEDS:
        for models in (2, 4):
            data = cohort(seed, models, args.smoke, arrays, diagnostic=args.frontier_diagnostic)
            for cell in data["schedules"].values():
                cell["endpoints"] = {name: endpoints(cell["cases"], name) for name in METHODS}
            cohorts.append(data)
            print(json.dumps({"seed": seed, "models": models, "smoke": args.smoke}), flush=True)
    if args.frontier_diagnostic:
        folder = HERE / "results"
        saved = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
        out = []
        for prior, recent in zip(saved["cohorts"], cohorts, strict=True):
            outcomes = {}
            for step, content in recent["schedules"].items():
                outcomes[step] = content.pop("diagnostic")
            assert prior == recent, "Replayed primary summary differs from the original"
            out.append({"seed": prior["seed"], "models": prior["models"], "schedules": outcomes})
        (folder / "frontier.json").write_text(json.dumps(out, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    elif not args.smoke:
        folder = HERE / "results"
        folder.mkdir(exist_ok=True)
        result = {
            "versions": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__},
            "shares": SHARES.tolist(),
            "cohorts": cohorts,
        }
        (folder / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        np.savez_compressed(folder / "paths.npz", **arrays)
        chart(cohorts, folder / "comparison.png")


if __name__ == "__main__":
    main()
