"""Qualify a fixed whole-path calibration bank for the frozen E86 score."""

import argparse
import json
import platform
import runpy
from pathlib import Path

import matplotlib
import numpy as np
import scipy
from scipy.stats import beta, binom

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
E86 = runpy.run_path(str(HERE.parent / "E86-channel-allocation" / "replay.py"))
E82 = E86["E82"]
SCHEDULES = E86["SCHEDULES"]
EFFECTS = E86["EFFECTS"]
METHODS = ("planned", "e86", "nominal")
HORIZON = E86["HORIZON"]
BATCH = 5000
SALT = 78701
DELTA = 0.05 / 24


def largest_count(n, p, tail):
    """Largest count whose lower binomial tail does not exceed tail."""
    low, high = -1, n
    while high - low > 1:
        middle = (low + high) // 2
        if binom.cdf(middle, n, p) <= tail:
            low = middle
        else:
            high = middle
    return low


def audit_design(n, m, models):
    q = 0.05 / models
    b = largest_count(n, q, 0.05 / models)
    if b < 0:
        raise ValueError("The planned audit cannot certify even zero false alerts")
    design_risk = float(beta.ppf(0.05, b + 1, n - b))
    ranks = largest_count(m, design_risk, DELTA) + 1, int((m + 1) * (0.038 / models)), (largest_count(m, q, DELTA) + 1)
    if min(ranks) < 1:
        raise ValueError("No supported order statistic for one or more policies")
    return {
        "q": q,
        "design_risk": design_risk,
        "audit_count": b,
        "ranks": dict(zip(METHODS, ranks, strict=True)),
        "bank_failure_bound": {
            "planned": float(binom.cdf(ranks[0] - 1, m, design_risk)),
            "nominal": float(binom.cdf(ranks[-1] - 1, m, q)),
        },
    }


def frozen_design(seed, models, saved, archive):
    original = np.random.default_rng(seed)
    first = E82["generated"](original, 500, models)
    feature = E86["fit_window"](first)
    design = E86["calibrate_design"](feature, first, original, models, False, 0.038 / models)
    for i, step in enumerate(SCHEDULES):
        row = saved["schedules"][str(step)]
        for old, field in (("centers", "centers"), ("anchors", "anchors"), ("weights", "weights")):
            np.testing.assert_array_equal(design[old][i], row[field])
        np.testing.assert_array_equal(design["candidate_power"][i], row["development_power"])
        np.testing.assert_array_equal(
            design["development_maxima"][i], archive[f"sim_{seed}_{models}_step{step}_dev_maxima"]
        )
    return feature, design


def scores(channels, design, index):
    path = E86["schedule"](channels, SCHEDULES[index])
    center = design["centers"][index]
    width = design["anchors"][index] - center
    return E86["normalized"](path, center, width)


def calibrate(random, models, m, feature, design, ranks):
    maxima = np.empty((len(SCHEDULES), models, m))
    for start in range(0, m, BATCH):
        stop = min(start + BATCH, m)
        loss = E82["generated"](random, stop - start, models)
        path = E86["channels"](loss, feature)
        for index in range(len(SCHEDULES)):
            maxima[index, :, start:stop] = scores(path, design, index).max(axis=-1)
    positions = m - np.array(list(ranks.values()))
    thresholds = np.sort(maxima, axis=-1)[..., positions].transpose(0, 2, 1)
    return maxima, thresholds


def release(path, cutoff):
    return E82["detection"](path[None], cutoff).astype(np.uint8)


def alter(loss, starts, effect, changed):
    length, intensity, _ = EFFECTS[effect]
    ticks = np.arange(1, HORIZON + 1)
    active = (ticks >= starts[:, None]) & (ticks < starts[:, None] + length)
    return loss + intensity * active * changed[:, None, None]


def evaluate(random, start_random, models, n, feature, design, cutoffs, *, smoke):
    kinds = ("healthy", *EFFECTS)
    releases = np.zeros((len(kinds), len(SCHEDULES), len(METHODS), models, n), dtype=np.uint8)
    starts = np.vstack((np.full((1, n), HORIZON + 1), start_random.integers(16, 26, size=(len(EFFECTS), n))))
    all_changed = np.ones(models, dtype=bool)
    for offset in range(0, n, BATCH):
        end = min(offset + BATCH, n)
        batch = slice(offset, end)
        base = E82["generated"](random, end - offset, models)
        for label, name in enumerate(kinds):
            changed = base if not label else alter(base, starts[label, batch], name, all_changed)
            path = E86["channels"](changed, feature)
            for index in range(len(SCHEDULES)):
                releases[label, index, ..., batch] = release(scores(path, design, index), cutoffs[index])
            if smoke and label and offset == 0:
                for single in np.eye(models, dtype=bool):
                    mixed = alter(base[:, :20], starts[label, :20], name, single)
                    direct = E86["channels"](mixed, feature)
                    for index in range(len(SCHEDULES)):
                        actual = release(scores(direct, design, index), cutoffs[index])
                        expected = np.where(
                            single[None, :, None], releases[label, index, ..., :20], releases[0, index, ..., :20]
                        )
                        np.testing.assert_array_equal(actual, expected)
    return starts, releases


def summarize(models, starts, releases):
    all_changed = np.ones(models, dtype=bool)
    healthy = ~all_changed
    masks = [("all", all_changed), *((str(i), e) for i, e in enumerate(np.eye(models, dtype=bool)))]
    schedules = {}
    for i, step in enumerate(SCHEDULES):
        cases = {"healthy": {}}
        for j, method in enumerate(METHODS):
            null = releases[0, i, j]
            cases["healthy"][method] = E82["analytic_summary"](null, healthy, starts[0], 0)
            for k, (case, (_, _, deadline)) in enumerate(EFFECTS.items(), start=1):
                alternative = releases[k, i, j]
                for label, changed in masks:
                    simulated = np.where(changed[:, None], alternative, null)
                    outcomes = cases.setdefault(f"{case}_{label}", {})
                    outcomes[method] = E82["analytic_summary"](simulated, changed, starts[k], deadline)
        endpoints = {method: E86["endpoints"](cases, method) for method in METHODS}
        for value in endpoints.values():
            value["passes"] = (
                min(value["timely"].values()) >= 0.60
                and value["park_upper"] <= 0.05
                and value["local_upper"] <= 0.05 / models
            )
        schedules[str(step)] = {"cases": cases, "endpoints": endpoints}
    return schedules


def verify(plan, maxima, cutoffs, releases):
    m = maxima.shape[-1]
    q = plan["q"]
    p = plan["design_risk"]
    rank = plan["ranks"]["planned"]
    assert binom.cdf(rank - 1, m, p) <= DELTA < binom.cdf(rank, m, p)
    for i, step in enumerate(SCHEDULES):
        assert (releases[:, i] % step == 0).all()
        for j, rank in enumerate(plan["ranks"].values()):
            extra = (maxima[i] > cutoffs[i, j, :, None]).sum(axis=-1)
            assert np.all(extra < rank)
    assert 0 < p < q


def chart(rows, output):
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 3.75), layout="constrained")
    labels = ("С запасом для аудита", "Маргинальный E86", "Wilks на номинале")
    for method, (name, label) in enumerate(zip(METHODS, labels, strict=True)):
        for i, row in enumerate(rows):
            for step, result in row["schedules"].items():
                endpoint = result["endpoints"][name]
                ident = (0 if row["models"] == 2 else 2) + int(step) - 1
                x = ident + 0.14 * (method - 1)
                axes[0].scatter(
                    x,
                    min(endpoint["timely"].values()),
                    color=f"C{method}",
                    label=label if i == 0 and step == "1" else None,
                )
                ratio = endpoint["local_upper"] / row["plan"]["q"]
                axes[1].scatter(x, ratio, color=f"C{method}")
    for axis, title, boundary in zip(
        axes, ("Худшая нижняя доля в срок", "Верхний риск / локальный бюджет"), (0.60, 1.0), strict=True
    ):
        axis.axhline(boundary, color="0.4", linestyle="--")
        axis.set_ylabel(title)
        axis.set_xticks(range(4), ("2 / 1", "2 / 2", "4 / 1", "4 / 2"))
        axis.set_xlabel("Число моделей / шаг проверки")
        axis.grid(alpha=0.2, axis="y")
    axes[0].legend(fontsize=8, loc="lower left")
    fig.savefig(output, dpi=165)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    source = E86["HERE"] / "results"
    frozen = json.loads((source / "summary.json").read_text(encoding="utf-8"))
    rows, arrays = [], {}
    m, n = (9999, 6000) if args.smoke else (99999, 100000)
    with np.load(source / "paths.npz", allow_pickle=False) as old:
        for row in frozen["cohorts"][:3] if args.smoke else frozen["cohorts"]:
            seed, models = row["seed"], row["models"]
            feature, design = frozen_design(seed, models, row, old)
            rng = np.random.SeedSequence([seed, models, SALT])
            calibration, testing, changes = [np.random.default_rng(child) for child in rng.spawn(3)]
            plan = audit_design(n, m, models)
            maxima, cutoffs = calibrate(calibration, models, m, feature, design, plan["ranks"])
            starts, releases = evaluate(testing, changes, models, n, feature, design, cutoffs, smoke=args.smoke)
            verify(plan, maxima, cutoffs, releases)
            actual = summarize(models, starts, releases)
            rows.append(
                {
                    "seed": seed,
                    "models": models,
                    "n": n,
                    "m": m,
                    "plan": plan,
                    "thresholds": cutoffs.tolist(),
                    "schedules": actual,
                }
            )
            if not args.smoke:
                key = f"seed_{seed}_{models}"
                arrays[f"{key}_calibration_maxima"] = maxima
                arrays[f"{key}_releases"] = releases
                arrays[f"{key}_starts"] = starts
                arrays[f"{key}_cap"] = feature[0]
                arrays[f"{key}_window_scale"] = np.stack(feature[1])
            print(json.dumps({"seed": seed, "models": models, "smoke": args.smoke}), flush=True)
    if not args.smoke:
        folder = HERE / "results"
        folder.mkdir(exist_ok=True)
        result = {
            "versions": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__},
            "delta": DELTA,
            "cohorts": rows,
        }
        (folder / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        np.savez_compressed(folder / "paths.npz", **arrays)
        chart(rows, folder / "comparison.png")


if __name__ == "__main__":
    main()
